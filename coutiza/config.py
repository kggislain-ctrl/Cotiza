"""Réglages globaux de Coutiza."""
from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "Coutiza"
VERSION = "0.1.0"
CURRENCY = "FCFA"
DEFAULT_LANG = "fr"
SUPPORTED_LANGS = ("fr", "en")
DEFAULT_COUNTRY_CODE = "237"  # Cameroun


def data_dir() -> Path:
    """Dossier d'écriture : celui fourni par Flet sur mobile, sinon ~/.coutiza."""
    base = os.getenv("FLET_APP_STORAGE_DATA") or str(Path.home() / ".coutiza")
    path = Path(base)
    path.mkdir(parents=True, exist_ok=True)
    return path


def db_path() -> Path:
    return data_dir() / "coutiza.db"
