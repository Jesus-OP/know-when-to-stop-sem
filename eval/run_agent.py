"""Ejecuta el agente LLM sobre episodios del cambio de dominio.

--split dev : 24 episodios shifted de especímenes de entrenamiento (semilla 1), segmentados por el
              ensemble de UN espécimen distinto (régimen cross-fit). Sirve para iterar el prompt.
              Nota: su calibrador P(ok) se ajusta con el cross-fit del fold cuyo held-out es el tercer
              espécimen, que incluye estos episodios → dev es optimista; NO se reporta como resultado.
--split test: llm_subset (48 episodios shifted del held-out), ensemble de la pareja sin el held-out,
              calibrador del fold. Es el conjunto pre-registrado.
--mock      : cliente simulado (lógica de calibrated_rule), sin API.

Uso: python eval/run_agent.py --config subset_v1 --split dev --model claude-sonnet-5-5 --lam 0.1 --reps 1
Salida: results/agent/<config>/<split>/<tag>/rep<k>.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.agent import AgentConfig, AnthropicClient, MockClient, make_literature, run_episode  # noqa: E402
from agent.context import episode_context  # noqa: E402
from eval.ds_common import TILE_COST_UNIT, load_episodes, make_loader, pair_for, session, tile_label  # noqa: E402
from eval.ds_policies import crossfit_data, features, fit_calibrated, prior, utility  # noqa: E402
from seg.common import ROOT, SPECIMENS, Ensemble  # noqa: E402


def dev_episodes(eps):
    rng = np.random.default_rng(1)
    shifted = [e for e in eps if e["stratum"] == "shifted"]
    idx = rng.choice(len(shifted), 24, replace=False)
    out = []
    for i in idx:
        e = shifted[int(i)]
        others = [s for s in SPECIMENS if s != e["specimen"]]
        model_spec = others[int(rng.integers(2))]
        third = [s for s in SPECIMENS if s not in (e["specimen"], model_spec)][0]
        out.append((e, [model_spec], third))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="subset_v1")
    ap.add_argument("--split", choices=["dev", "test", "round2"], default="dev")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--lam", type=float, default=0.1)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--no-vision", action="store_true")
    ap.add_argument("--no-literature", action="store_true")
    ap.add_argument("--no-metadata", action="store_true")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--workers", type=int, default=4, help="episodios en paralelo (hilos; la API es el cuello)")
    a = ap.parse_args()

    cfg = AgentConfig(model="mock" if a.mock else a.model, effort=a.effort, lam=a.lam, no_vision=a.no_vision,
                      no_literature=a.no_literature, no_metadata=a.no_metadata, fallbacks=not a.mock)
    eps = load_episodes()
    by_roi = {e["roi"]: e for e in eps}
    loader = make_loader(eps)
    if a.split in ("test", "round2"):  # round2: subconjunto nuevo pre-registrado (PREREG §8), mismo régimen
        flag = "llm_subset" if a.split == "test" else "round2_subset"
        jobs = [(e, pair_for(e["specimen"]), e["specimen"]) for e in eps if e[flag]]
    else:
        jobs = dev_episodes(eps)
    if a.limit:
        jobs = jobs[: a.limit]

    cals, ens = {}, {}

    def calibrator(fold):
        if fold not in cals:
            cals[fold] = fit_calibrated(crossfit_data(a.config, fold, by_roi))
        return cals[fold]

    def ensemble(train):
        k = tuple(train)
        if k not in ens:
            ens[k] = Ensemble(a.config, list(train)); ens[k].batched = True
        return ens[k]

    out = ROOT / "results/agent" / a.config / a.split / cfg.tag()
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({**vars(a), "agent_config": cfg.__dict__}, indent=1))
    literature = make_literature(not a.no_literature)
    client = None if a.mock else AnthropicClient()
    # Precalentar: calibradores y segmentación de todas las vistas en caché (secuencial, GPU), para que
    # los hilos solo esperen a la API. Es label-free; no cambia nada de lo que ve el agente.
    for e, train, fold in jobs:
        calibrator(fold)
        s = session(e, loader, a.config, train, ensemble=ensemble(train))
        for v in e["views"]:
            s.request_view(v); s.segment(v)
    lock = threading.Lock()

    def one(rep, e, train, fold, fh):
        cal = calibrator(fold)

        def p_ok(view, r, ep, f0, cal=cal):
            return float(cal["clf"].predict_proba(np.array([features(view, r, ep, f0)]))[0, 1])
        p_ok.cost_unit = TILE_COST_UNIT
        s = session(e, loader, a.config, train, ensemble=ensemble(train))
        cl = client
        if a.mock:
            cl = MockClient(lambda ep, v, cal=cal: prior(cal, ep, v)); cl.ep = e
        t0 = time.time()
        ctx = None if a.no_metadata else episode_context(e, list(train), a.config, cal)
        dec, log = run_episode(cl, s, e, cfg, p_ok, TILE_COST_UNIT, literature, ctx)
        ref = float(tile_label(e).mean())  # puntuación tras decidir
        rec = {"roi": e["roi"], "specimen": e["specimen"], "sem": e["sem"], "kv": e["kv"], "split": a.split,
               "train": train, "decision": dec, "reference_fraction": ref,
               "error_pp": abs(dec["fraction"] - ref) * 100 if dec["action"] == "accept" else None,
               **{f"utility@{lam}": utility(dec, ref, lam) for lam in (0.0, 0.05, 0.1, 0.25, 0.5)},
               "seconds": round(time.time() - t0, 1), "usage": log.usage, "served_models": log.served_models,
               "stop_reasons": log.stop_reasons, "error": log.error, "trace": s.trace, "messages": log.messages}
        err_s = "—" if rec["error_pp"] is None else f"{rec['error_pp']:.1f}"
        with lock:
            fh.write(json.dumps(rec, default=str) + "\n"); fh.flush()
            print(f"[rep{rep}] {e['roi']:55s} {dec['action']:7s} err={err_s} "
                  f"U@{a.lam}={rec[f'utility@{a.lam}']:+.2f} views={';'.join(dec['views'])}", flush=True)

    for rep in range(a.reps):
        path = out / f"rep{rep}.jsonl"
        done = set()
        if path.exists():
            done = {json.loads(l)["roi"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
        todo = [j for j in jobs if j[0]["roi"] not in done]
        with path.open("a", encoding="utf-8") as fh, ThreadPoolExecutor(max(1, a.workers)) as pool:
            futs = [pool.submit(one, rep, e, train, fold, fh) for e, train, fold in todo]
            for f in futs:
                f.result()  # propaga excepciones (p. ej. clave ausente o créditos agotados)


if __name__ == "__main__":
    main()
