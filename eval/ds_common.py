"""Utilidades del escenario de cambio de dominio: manifiesto, cargador para Replay y sesiones."""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent.env import ReplaySession  # noqa: E402
from seg.common import ROOT, SPECIMENS  # noqa: E402

DS = ROOT / "results/domain_shift"
TILE_COST_UNIT = 10e-6 * 1e6 * 512 * 512   # una vista de 10 µs en una tesela 512²
STARTER_VIEWS = ("bse_low", "bse_high", "se_low", "se_high")


def load_episodes(with_starter_tiles=True):
    eps = json.loads((DS / "manifest.json").read_text())["episodes"]
    if with_starter_tiles:  # opción 4 sobre la evaluación estándar: in-domain con solo las 4 vistas del starter
        extra = []
        for e in eps:
            if e["stratum"] == "in_domain":
                extra.append({**e, "roi": e["roi"] + "__s4", "stratum": "starter_tiles", "llm_subset": False,
                              "views": {v: e["views"][v] for v in STARTER_VIEWS}})
        eps = eps + extra
    return eps


@lru_cache(maxsize=64)
def _full_image(fid):
    return np.load(ROOT / f"data/full/images/{fid}.npy", mmap_mode="r")


def make_loader(episodes):
    """Cargador privado para Replay: (roi, view) → tesela uint8. No conoce etiquetas."""
    by = {e["roi"]: e for e in episodes}

    def loader(roi, view):
        e = by[roi]
        y, x, h, w = e["crop_yxhw"]
        return np.asarray(_full_image(e["views"][view]["file_id"])[y:y + h, x:x + w])
    return loader


def tile_label(e):
    """SOLO evaluador / cross-fit de especímenes de entrenamiento."""
    y, x, h, w = e["crop_yxhw"]
    return np.load(ROOT / f"data/full/labels/{e['region']}.npy", mmap_mode="r")[y:y + h, x:x + w].astype(bool)


def metadata(e):
    """Lo que un operador sabe del episodio (sin etiquetas)."""
    return {"specimen_state": e["specimen"], "etching": e["etching"], "kind": e["kind"], "sem": e["sem"],
            "kv": e["kv"], "views": {v: {"dwell_us": d["dwell_s"] * 1e6} for v, d in e["views"].items()}}


def pair_for(held_out):
    return sorted(s for s in SPECIMENS if s != held_out)


def session(e, loader, cfg, train_specimens, ensemble=None, budget=float("inf")):
    return ReplaySession(e, loader, cfg, train_specimens, ensemble=ensemble, budget=budget)
