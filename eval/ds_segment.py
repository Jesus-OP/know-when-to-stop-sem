"""Segmenta (label-free) todos los episodios del cambio de dominio, vía Replay, y cachea.

- test: ensemble de la pareja sin el held-out → episodios del held-out.
- crossfit: ensemble de UN espécimen → episodios de los otros dos (para calibrar reglas).
Salida: results/domain_shift/<cfg>/seg_{test,crossfit}.csv (sin etiquetas).
Uso: python eval/ds_segment.py --config subset_v1
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval.ds_common import DS, load_episodes, make_loader, session  # noqa: E402
from seg.common import SPECIMENS, Ensemble, train_set_tag  # noqa: E402


def run(eps, loader, cfg, train, ens, role):
    rows = []
    for i, e in enumerate(eps):
        s = session(e, loader, cfg, train, ensemble=ens)
        for v in e["views"]:
            s.request_view(v)
            r = s.segment(v)
            rows.append({"role": role, "model_train_set": train_set_tag(train), "roi": e["roi"],
                         "specimen": e["specimen"], "stratum": e["stratum"], "view": v,
                         **{k: r[k] for k in ("fraction", "fraction_std", "fraction_soft", "uncertain_px")}})
        if i % 50 == 0:
            print(f"  {role} {train_set_tag(train)} {i}/{len(eps)}", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="subset_v1")
    ap.add_argument("--roles", nargs="*", default=["crossfit", "test"])
    a = ap.parse_args()
    eps = load_episodes()
    loader = make_loader(eps)
    out = DS / a.config
    out.mkdir(parents=True, exist_ok=True)
    if "crossfit" in a.roles:
        rows = []
        for u in SPECIMENS:
            ens = Ensemble(a.config, [u]); ens.batched = True
            rows += run([e for e in eps if e["specimen"] != u and e["stratum"] != "starter_tiles"],
                        loader, a.config, [u], ens, "crossfit")
        pd.DataFrame(rows).to_csv(out / "seg_crossfit.csv", index=False)
    if "test" in a.roles:
        rows = []
        for held in SPECIMENS:
            pair = sorted(s for s in SPECIMENS if s != held)
            ens = Ensemble(a.config, pair); ens.batched = True
            rows += run([e for e in eps if e["specimen"] == held], loader, a.config, pair, ens, "test")
        pd.DataFrame(rows).to_csv(out / "seg_test.csv", index=False)


if __name__ == "__main__":
    main()
