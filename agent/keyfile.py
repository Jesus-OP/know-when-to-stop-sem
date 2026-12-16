"""Clave de API: se lee SOLO al crear el cliente, desde un archivo FUERA del repo. Nunca se imprime,
nunca se copia al proyecto y nunca se exporta al entorno.

Orden: ANTHROPIC_API_KEY (si existe en el entorno) → archivo en ANTHROPIC_KEY_FILE →
D:/Proyectos/anthropic_key.txt (por defecto, carpeta padre del repo).
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_KEY_FILE = ROOT.parent / "anthropic_key.txt"


def key_file() -> Path:
    return Path(os.environ.get("ANTHROPIC_KEY_FILE", DEFAULT_KEY_FILE))


def key_available() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY")) or key_file().is_file()


def make_client(**kw):
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        f = key_file().resolve()
        if ROOT in f.parents:
            raise RuntimeError("El archivo de clave no puede estar dentro del repositorio.")
        if not f.is_file():
            raise RuntimeError(f"No hay clave: ni ANTHROPIC_API_KEY ni el archivo {f}.")
        key = f.read_text(encoding="utf-8-sig").strip()
    if not key:
        raise RuntimeError("El archivo de clave está vacío.")
    return anthropic.Anthropic(api_key=key, **kw)
