"""Contexto del episodio para el agente, derivado SOLO de especímenes de entrenamiento.

- segmenter_training_conditions: qué condiciones de instrumento vio el segmentador (de su config).
- similar_training_regions: fracciones de referencia por tesela de regiones con el mismo ataque y tipo
  en los especímenes de ENTRENAMIENTO del segmentador (etiquetas de entrenamiento: permitido).
  Se asserta que el espécimen del episodio no está entre ellos.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval.ds_common import load_episodes, tile_label  # noqa: E402

TRAIN_CONDITIONS = {
    "subset_v1": "only Helios NanoLab at 10 kV (bse/se, low/high dwell) of the training specimens",
    "full_v1": ("all microscopes (Helios NanoLab, Helios G4 PFIB CXe, VEGA3 XMH, Zeiss Gemini), 5/10/20 kV and "
                "all detectors, but only for the training specimens (never this specimen)"),
}


@lru_cache(maxsize=1)
def _ref_table():
    out = {}
    for e in load_episodes(False):
        if e["stratum"] == "in_domain":  # misma máscara para todas las condiciones de la región
            out.setdefault((e["specimen"], e["etching"], e["kind"]), []).append(round(float(tile_label(e).mean()), 2))
    return out


def episode_context(ep, train_specimens, config, cal=None):
    assert ep["specimen"] not in train_specimens, "fuga: el espécimen del episodio está en el entrenamiento"
    t = _ref_table()
    sim = {s: sorted(t[(s, ep["etching"], ep["kind"])]) for s in train_specimens}
    allv = [v for vs in sim.values() for v in vs]
    seen = (ep["sem"] == "Helios NanoLab" and ep["kv"] == 10000) if config == "subset_v1" else True
    out = {"segmenter_training_conditions": TRAIN_CONDITIONS[config], "condition_seen_by_segmenter": seen,
            "similar_training_regions": {
                "what": (f"reference carbide fraction of the four 512 tiles of {ep['etching']}-etched {ep['kind']} "
                         "regions in each training specimen (different heat-treatment states; tiles vary a lot)"),
                "by_specimen_state": sim, "median": round(float(np.median(allv)), 2)}}
    if cal is not None:  # tasas cross-fit del calibrador del fold (sin held-out), igual que calibrated_rule
        out["crossfit_view_accuracy"] = {
            v: {"p_within_5pp": round(cal["priors"].get((ep["sem"], ep["kv"], v), float("nan")), 2),
                "n": int(cal["counts"].get((ep["sem"], ep["kv"], v), 0))} for v in ep["views"]}
    return out
