"""Split de cambio de dominio (extensión, pre-registrada). NO contiene etiquetas.

Episodio = (región, condición de instrumento = SEM × kV, tesela 512 del recorte central 1024).
- El recorte central 1024 es el mismo que el del starter (mismo frame registrado → misma posición).
- 4 teselas por recorte: t0 arriba-izq, t1 arriba-der, t2 abajo-izq, t3 abajo-der.
- Vistas disponibles = las adquisiciones registradas de esa condición: {bse,se,inlens}_{low,high}
  (ABS excluido: solo 2 imágenes). Coste = dwell real de cada imagen (µs) × 512².
- Solo condiciones con bse_low (vista inicial obligatoria, como en el starter): 136 de 143.
- Estratos: in_domain = Helios NanoLab @ 10 kV (las condiciones del starter); shifted = el resto.
- llm_subset: por cada (región, tesela), UNA condición shifted elegida al azar con semilla 0
  → 48 episodios para el agente LLM (y para comparar todas las políticas en el mismo conjunto).

Uso: python eval/ds_manifest.py  →  results/domain_shift/manifest.json
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TILE = 512
CROP = 1024
SEM_KEY = {"Helios NanoLab": "HeliosNL", "Helios G4 PFIB CXe": "HeliosPFIB", "VEGA3 XMH": "VEGA3",
           "Zeiss Gemini": "Zeiss"}
IN_DOMAIN = ("Helios NanoLab", 10000)


def build():
    idx = pd.read_csv(ROOT / "data/full/index.csv")
    idx = idx[idx.Detector != "ABS"]
    episodes = []
    for (region, sem, kv), g in idx.groupby(["region", "SEM", "Voltage"]):
        views = {f"{det.lower()}_{cat}": {"file_id": int(fid), "dwell_s": float(dw)}
                 for det, cat, fid, dw in zip(g["Detector"], g["Dwell Time cat"], g["file_id"], g["Dwell Time"])}
        if "bse_low" not in views:
            continue
        h, w = int(g.height.iloc[0]), int(g.width.iloc[0])
        top, left = (h - CROP) // 2, (w - CROP) // 2
        for k, (dy, dx) in enumerate([(0, 0), (0, TILE), (TILE, 0), (TILE, TILE)]):
            episodes.append({
                "roi": f"{region}__{SEM_KEY[sem]}__{kv // 1000}kV__t{k}",
                "region": region, "specimen": g.Sample.iloc[0], "kind": g.Kind.iloc[0],
                "etching": g.Etching.iloc[0], "sem": sem, "kv": int(kv), "tile": k,
                "stratum": "in_domain" if (sem, kv) == IN_DOMAIN else "shifted",
                "crop_yxhw": [top + dy, left + dx, TILE, TILE],
                "views": views,
            })
    rng = np.random.default_rng(0)
    df = pd.DataFrame(episodes)
    llm = set()
    for (region, tile), g in df[df.stratum == "shifted"].groupby(["region", "tile"]):
        conds = sorted(set(zip(g["sem"], g["kv"])))
        sem, kv = conds[int(rng.integers(len(conds)))]
        llm.add(g[(g["sem"] == sem) & (g["kv"] == kv)]["roi"].item())
    for e in episodes:
        e["llm_subset"] = e["roi"] in llm
    # Ronda 2 (pre-registrada el 2026-12-16, PREREG §8): por cada (región, tesela), UNA condición shifted
    # distinta de la del llm_subset, al azar con semilla 2. Se añade después; no altera llm_subset.
    rng2 = np.random.default_rng(2)
    r2 = set()
    for (region, tile), g in df[(df.stratum == "shifted") & (~df["roi"].isin(llm))].groupby(["region", "tile"]):
        conds = sorted(set(zip(g["sem"], g["kv"])))
        sem, kv = conds[int(rng2.integers(len(conds)))]
        r2.add(g[(g["sem"] == sem) & (g["kv"] == kv)]["roi"].item())
    for e in episodes:
        e["round2_subset"] = e["roi"] in r2
    return episodes


if __name__ == "__main__":
    eps = build()
    out = ROOT / "results/domain_shift"
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(json.dumps({"tile": TILE, "crop": CROP, "episodes": eps}, indent=1))
    df = pd.DataFrame(eps)
    print(len(df), "episodios;", df.groupby("stratum").size().to_dict(), "; llm_subset", int(df.llm_subset.sum()))
    print(df[df["llm_subset"]].groupby(["sem", "kv"]).size())
    print("round2_subset", int(df.round2_subset.sum()), "; solapamiento con llm_subset",
          int((df.round2_subset & df.llm_subset).sum()))
    print(df[df["round2_subset"]].groupby(["sem", "kv"]).size())
    print(df.groupby(["specimen", "stratum"]).size().unstack())
