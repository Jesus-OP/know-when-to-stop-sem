"""Inventario del dataset HCCI completo, leído directamente del zip (sin extraer).

Uso (desde la raíz):  python -I eval/inventory_full.py data/hcci_full/HCCI_Dataset.zip
Salida: results/inventory/{full_inventory.csv, summary.md}
"""

import io
import re
import struct
import sys
import zipfile
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
z = zipfile.ZipFile(sys.argv[1])
names = set(z.namelist())

wb = openpyxl.load_workbook(io.BytesIO(z.read("Metadata_All_Samples.xlsx")), read_only=True, data_only=True)
rows = list(wb.worksheets[0].values)
df = pd.DataFrame(rows[1:], columns=rows[0]).dropna(subset=["File Name"])
df["File Name"] = df["File Name"].astype(int)


def png_hw(member):
    """Alto×ancho desde la cabecera IHDR (sin decodificar la imagen)."""
    with z.open(member) as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return h, w


img, msk, hh, ww = [], [], [], []
for fid in df["File Name"]:
    im, mk = f"Images/{fid}.png", f"Masks/{fid}_Mask.png"
    img.append(im in names)
    msk.append(mk in names)
    h, w = png_hw(im) if im in names else (None, None)
    hh.append(h)
    ww.append(w)
df["has_image"], df["has_mask"], df["height"], df["width"] = img, msk, hh, ww

starter_ids = set(pd.read_csv(ROOT / "starter/data/selection.csv").file_id)
df["in_starter_subset"] = df["File Name"].isin(starter_ids)

listed = set(df["File Name"])
IMG_RE, MSK_RE = re.compile(r"Images/(\d+)\.png"), re.compile(r"Masks/(\d+)_Mask\.png")
orphan_imgs = sorted(int(m[1]) for n in names if (m := IMG_RE.fullmatch(n)) and int(m[1]) not in listed)
orphan_masks = sorted(int(m[1]) for n in names if (m := MSK_RE.fullmatch(n)) and int(m[1]) not in listed)
junk = sorted(n for n in names if n.startswith(("Images/", "Masks/")) and not (IMG_RE.fullmatch(n) or MSK_RE.fullmatch(n)) and not n.endswith("/"))

out = ROOT / "results/inventory"
out.mkdir(parents=True, exist_ok=True)
df.to_csv(out / "full_inventory.csv", index=False)

pairs = df[df.has_image & df.has_mask]
lines = ["# Inventario HCCI completo", "",
         f"- Filas de metadatos: {len(df)}; con imagen: {df.has_image.sum()}; con máscara: {df.has_mask.sum()}; "
         f"**pares imagen+máscara: {len(pairs)}**",
         f"- Imágenes en el zip sin fila de metadatos: {orphan_imgs}",
         f"- Máscaras en el zip sin fila de metadatos: {orphan_masks}",
         f"- Otros ficheros en Images/ o Masks/ (basura de macOS, etc.): {junk}",
         f"- Filas sin imagen: {df[~df.has_image]['File Name'].tolist()}",
         f"- Filas con imagen pero sin máscara: {df[df.has_image & ~df.has_mask]['File Name'].tolist()}",
         ""]


def table(cols, data=pairs):
    t = data.groupby(cols, dropna=False).size().unstack(fill_value=0) if len(cols) > 1 else \
        data.groupby(cols, dropna=False).size().to_frame("n")
    return t.to_markdown()


for title, cols in [
    ("Pares por espécimen (Sample) y microscopio", ["Sample", "SEM"]),
    ("Pares por espécimen y detector", ["Sample", "Detector"]),
    ("Pares por espécimen y voltaje (V)", ["Sample", "Voltage"]),
    ("Pares por microscopio y voltaje", ["SEM", "Voltage"]),
    ("Pares por microscopio y detector", ["SEM", "Detector"]),
    ("Pares por espécimen y ataque", ["Sample", "Etching"]),
    ("Pares por espécimen y Kind", ["Sample", "Kind"]),
    ("Pares por espécimen y dwell cat", ["Sample", "Dwell Time cat"]),
    ("Pares por espécimen y magnificación", ["Sample", "Magnification"]),
    ("Tamaño de imagen (alto×ancho) por microscopio", ["SEM", "height", "width"]),
]:
    lines += [f"## {title}", "", table(cols), ""]
lines += ["## Dwell numérico (s) por microscopio", "",
          pairs.groupby(["SEM", "Dwell Time cat"])["Dwell Time"].unique().to_frame().to_markdown(), ""]
(out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
