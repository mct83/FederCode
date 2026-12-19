# -*- coding: utf-8 -*-
"""
settings_v3.py – Zusatz-Einstellungen, Validierung & Export-Bereinigung für 3.0.0.

Zweck:     Lagert die neuen 3.0.0-Einstellungsschlüssel (KI & MCP, Web-Links,
           Browser, Lexikon, Plug-ins, Datei-Überwachung, Auto-Backup, Emojis)
           aus, damit settings.py kompakt unter 300 Zeilen bleibt.
Schnittstelle:
    V3_DEFAULT_SETTINGS, V3_ALLOWED_ENUMS, V3_INT_RANGES
    validate_v3_value(key, value) -> (ok, cleaned) | None
    sanitize_for_export(payload) -> dict
    merge_imported_profiles(base_profiles, imported_profiles) -> dict
Benutzt von: settings.py.
"""

from .ai_providers import PROVIDER_ORDER, strip_api_keys, validate_ai_profiles
from .settings_v33 import (
    V33_ALLOWED_ENUMS, V33_DEFAULT_SETTINGS, V33_INT_RANGES,
    sanitize_v33_for_export, validate_v33_value,
)

BROWSER_ORDER = ("system", "edge", "chrome", "firefox", "brave", "custom")
POLISH_MODE_ORDER = ("clean", "note", "checklist", "email", "minutes")

V3_DEFAULT_SETTINGS = {
    # KI & MCP (ai_providers.py / ai_actions.py)
    "ai_active_provider": "strata",
    "ai_profiles": {},
    # Web-Links & bevorzugter Browser (links.py)
    "detect_links": True,
    "preferred_browser": "system",
    "custom_browser_path": "",
    # Lexikon-Anbindung (lexicon.py)
    "lexicon_enabled": True,
    "lexicon_source": "wikipedia",
    "lexicon_lang": "auto",
    # Plug-in-System (plugin_manager.py)
    "plugins_enabled": True,
    # Datei-Überwachung & Auto-Backup (file_watch.py / auto_backup.py)
    "file_watch_enabled": True,
    "auto_backup_enabled": True,
    "auto_backup_interval": 30,
    # Emoji-Auswahl (emoji_picker.py)
    "recent_emojis": [],
    # Diktat → KI-Feinschliff (dictation_polish.py, 3.1.0)
    "dictation_ai_polish": False,
    "dictation_polish_mode": "clean",
    **V33_DEFAULT_SETTINGS,
}

V3_ALLOWED_ENUMS = {
    "ai_active_provider": PROVIDER_ORDER,
    "preferred_browser": BROWSER_ORDER,
    "lexicon_source": ("wikipedia", "wiktionary"),
    "lexicon_lang": ("auto", "de", "en"),
    "dictation_polish_mode": POLISH_MODE_ORDER,
    **V33_ALLOWED_ENUMS,
}

V3_INT_RANGES = {
    "auto_backup_interval": (10, 600),
    **V33_INT_RANGES,
}


def validate_v3_value(key: str, value):
    """Sondervalidierung für verschachtelte 3.0.0-Werte; None = Standardprüfung nutzen."""
    if key == "ai_profiles":
        if not isinstance(value, dict):
            return False, None
        return True, validate_ai_profiles(value)
    if key == "recent_emojis":
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            return False, None
        return True, list(value)[:24]
    return validate_v33_value(key, value)


def sanitize_for_export(payload: dict) -> dict:
    """Entfernt sensible Felder (KI-API-Keys) vor dem JSON-Export."""
    out = dict(payload)
    if "ai_profiles" in out:
        out["ai_profiles"] = strip_api_keys(out["ai_profiles"])
    return sanitize_v33_for_export(out)


def merge_imported_profiles(base_profiles, imported_profiles) -> dict:
    """Übernimmt importierte KI-Profile und behält vorhandene lokale API-Keys,
    wenn die Import-Datei keinen API-Key enthält."""
    base = validate_ai_profiles(base_profiles)
    imp = validate_ai_profiles(imported_profiles)
    merged = dict(base)
    for pid, entry in imp.items():
        combined = dict(entry)
        if not combined.get("api_key") and pid in base and base[pid].get("api_key"):
            combined["api_key"] = base[pid]["api_key"]
        merged[pid] = combined
    return merged
