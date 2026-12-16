"""Estimación del coste en tokens/USD de la campaña del agente (antes de tener clave).

Construye un episodio típico con el SYSTEM, las herramientas y el primer mensaje REALES, y supone una
trayectoria (turnos, imágenes, llamadas a literature, salida por turno). Caché automática: cada turno
lee el prefijo anterior y escribe lo nuevo (escritura 5 min = 1.25×). Imagen de 1152×384 ≈ w·h/750 tokens.
Con clave: --exact cuenta el prefijo real con el endpoint de token counting para calibrar chars/token.

Uso: python eval/estimate_cost.py [--exact]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent.agent import SYSTEM, AgentConfig, episode_prompt, make_literature  # noqa: E402
from agent.context import episode_context  # noqa: E402
from eval.ds_common import TILE_COST_UNIT, load_episodes, pair_for  # noqa: E402
from eval.summarize_agent import PRICES  # noqa: E402

IMG_TOK = 1152 * 384 / 750
SCEN = {  # turnos de API, imágenes, llamadas a literature (fracción de episodios), tokens de salida por turno
    "bajo": dict(turns=4, images=1, lit=0.2, out_per_turn=200),
    "típico": dict(turns=7, images=2, lit=0.5, out_per_turn=400),
    "alto": dict(turns=10, images=3, lit=1.0, out_per_turn=900),
}
CAMPAIGN = [  # (etiqueta, modelo, episodios × repeticiones)
    ("dev Sonnet full ×1", "claude-sonnet-5-5", 24),
    ("test subset_v1 Opus full ×3", "claude-opus-5-5", 48 * 3),
    ("test subset_v1 Opus no_vision ×3", "claude-opus-5-5", 48 * 3),
    ("test subset_v1 Opus no_literature ×3", "claude-opus-5-5", 48 * 3),
    ("test subset_v1 Opus no_metadata ×3", "claude-opus-5-5", 48 * 3),
    ("[opcional] test full_v1 Opus full ×3", "claude-opus-5-5", 48 * 3),
    ("[opcional] test subset_v1 Sonnet full ×3", "claude-sonnet-5-5", 48 * 3),
]


def episode_tokens(prefix_tok, sc, chars_per_tok):
    tool_res = 120 / chars_per_tok * 4          # resultados JSON cortos
    lit_tok = 6000 / chars_per_tok              # literature devuelve ≤ 6000 caracteres
    grow = [sc["out_per_turn"] + tool_res] * sc["turns"]
    extra = sc["images"] * IMG_TOK + sc["lit"] * lit_tok
    reads = writes = out = 0.0
    p = prefix_tok
    for t in range(sc["turns"]):
        reads += p if t > 0 else prefix_tok * 0.8   # 1.er turno: system+tools ya en caché (~80 % del prefijo)
        new = grow[t] + extra / sc["turns"]
        writes += (prefix_tok * 0.2 if t == 0 else 0) + new
        out += sc["out_per_turn"]
        p += new
    return reads, writes, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exact", action="store_true")
    ap.add_argument("--chars-per-token", type=float, default=3.0)
    a = ap.parse_args()
    eps = [e for e in load_episodes() if e["llm_subset"]]
    e = eps[0]
    cfg = AgentConfig()
    first = episode_prompt(e, cfg, TILE_COST_UNIT, episode_context(e, pair_for(e["specimen"]), "subset_v1"))
    text = SYSTEM + json.dumps(cfg.tools()) + first
    cpt = a.chars_per_token
    prefix = len(text) / cpt + 286
    if a.exact:
        from agent.keyfile import make_client
        c = make_client()
        n = c.messages.count_tokens(model="claude-opus-5-5", system=SYSTEM, tools=cfg.tools(),
                                    messages=[{"role": "user", "content": first}]).input_tokens
        cpt = len(text) / max(1, n - 286)
        prefix = n
        print(f"token counting real: prefijo = {n} tokens → {cpt:.2f} caracteres/token")
    lit = len(make_literature(True)("x"))
    print(f"prefijo (system+tools+episodio) ≈ {prefix:.0f} tokens; literature ≈ {lit / cpt:.0f} tokens; imagen ≈ {IMG_TOK:.0f}")
    print("\n| tramo | modelo | episodios | " + " | ".join(f"USD {k}" for k in SCEN) + " |")
    print("|---|---|---:|" + "---:|" * len(SCEN))
    tot = {k: 0.0 for k in SCEN}; tot_req = {k: 0.0 for k in SCEN}
    for lab, model, n in CAMPAIGN:
        pin, pw, pr, pout = PRICES[model]
        row = []
        for k, sc in SCEN.items():
            r, w, o = episode_tokens(prefix, sc, cpt)
            usd = n * (r * pr + w * pw + o * pout) / 1e6
            row.append(usd); tot[k] += usd
            if not lab.startswith("["):
                tot_req[k] += usd
        print(f"| {lab} | {model} | {n} | " + " | ".join(f"{u:.2f}" for u in row) + " |")
    print("| **total obligatorio** | | | " + " | ".join(f"**{tot_req[k]:.2f}**" for k in SCEN) + " |")
    print("| total con opcionales | | | " + " | ".join(f"{tot[k]:.2f}" for k in SCEN) + " |")


if __name__ == "__main__":
    main()
