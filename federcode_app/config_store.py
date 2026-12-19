# -*- coding: utf-8 -*-
"""
config_store.py – Speicherort-Auflösung für federcode_settings.json (3.5.0).

Zweck:     Verwaltet die persistente Konfigurationsdatei:
           - Standardmäßig direkt neben der EXE (Standalone & MSI-Installationsordner)
             bzw. im Programmordner beim Quellcode-Start.
           - Fallback auf %APPDATA%\\FederCode\\federcode_settings.json, falls der
             Programmordner schreibgeschützt ist.
           - Optionaler benutzerdefinierter Speicherpfad über config_location.json
             im Standard-AppData-Pfad.
           - Test-Isolation über FEDERCODE_CONFIG_PATH / FEDERCODE_CONFIG_DIR.
Schnittstelle:
    CONFIG_FILENAME, LEGACY_CONFIG_FILENAME, POINTER_FILENAME
    appdata_config_dir() -> Path
    pointer_file() -> Path
    default_app_config_dir() -> Path
    get_custom_config_dir() -> str
    set_custom_config_dir(new_dir) -> Path
    reset_custom_config_dir() -> Path
    resolve_settings_file() -> Path
    candidate_read_files() -> list[Path]
Benutzt von: settings.py, settings_tab_v35.py, tests/test_v35_features.py.
"""

import json
import os
import sys
from pathlib import Path

from . import APP_NAME
from .platform_keys import config_dir

CONFIG_FILENAME = "federcode_settings.json"
LEGACY_CONFIG_FILENAME = "settings.json"
POINTER_FILENAME = "config_location.json"


def appdata_config_dir() -> Path:
    """Standard-Benutzerkonfigurationsordner (%APPDATA%\\FederCode bzw. ~/.config/FederCode)."""
    return config_dir() / APP_NAME


def pointer_file() -> Path:
    """Kleines Zeiger-File für einen optionalen benutzerdefinierten Konfigurationsordner."""
    return appdata_config_dir() / POINTER_FILENAME


def default_app_config_dir() -> Path:
    """Ordner neben der .exe (frozen) bzw. Projektordner (Quellcode-Start)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def is_dir_writable(folder: Path) -> bool:
    """Prüft sicher ohne Datenverlust, ob im Zielordner geschrieben werden darf."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / f".fc_write_probe_{os.getpid()}"
        with open(probe, "w", encoding="utf-8") as f:
            f.write("")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def get_custom_config_dir() -> str:
    """Liest den optional gesetzten benutzerdefinierten Speicherordner (leer = Standard)."""
    try:
        with open(pointer_file(), "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            raw = str(data.get("config_dir") or "").strip()
            return raw
    except (OSError, ValueError):
        pass
    return ""


def set_custom_config_dir(new_dir: str) -> Path:
    """Speichert (oder löscht bei leerem String) den benutzerdefinierten Konfigurationsordner."""
    cleaned = str(new_dir or "").strip()
    pfile = pointer_file()
    if not cleaned:
        try:
            pfile.unlink(missing_ok=True)
        except OSError:
            pass
        return resolve_settings_file()
    pfile.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfile.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"config_dir": cleaned}, f, indent=2, ensure_ascii=False)
    os.replace(tmp, pfile)
    return resolve_settings_file()


def reset_custom_config_dir() -> Path:
    """Setzt den Konfigurations-Speicherort auf den Standard zurück."""
    return set_custom_config_dir("")


def resolve_settings_file() -> Path:
    """Ermittelt den aktiven Pfad zur federcode_settings.json."""
    env_path = os.environ.get("FEDERCODE_CONFIG_PATH", "").strip()
    if env_path:
        return Path(env_path)
    env_dir = os.environ.get("FEDERCODE_CONFIG_DIR", "").strip()
    if env_dir:
        return Path(env_dir) / CONFIG_FILENAME
    custom = get_custom_config_dir()
    if custom:
        return Path(custom) / CONFIG_FILENAME
    app_dir = default_app_config_dir()
    if is_dir_writable(app_dir):
        return app_dir / CONFIG_FILENAME
    return appdata_config_dir() / CONFIG_FILENAME


def candidate_read_files() -> list[Path]:
    """Liefert die Suchreihenfolge beim Laden (primärer Pfad, AppData, Legacy settings.json)."""
    primary = resolve_settings_file()
    if os.environ.get("FEDERCODE_CONFIG_PATH", "").strip() or os.environ.get("FEDERCODE_CONFIG_DIR", "").strip():
        return [primary]
    candidates = [
        primary,
        appdata_config_dir() / CONFIG_FILENAME,
        appdata_config_dir() / LEGACY_CONFIG_FILENAME,
        default_app_config_dir() / CONFIG_FILENAME,
    ]
    seen: list[Path] = []
    for path in candidates:
        if path not in seen:
            seen.append(path)
    return seen
