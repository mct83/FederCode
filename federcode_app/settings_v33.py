# -*- coding: utf-8 -*-
"""
settings_v33.py – Einstellungen, Validierung & Export-Bereinigung für FederCode 3.3.0.

Zweck:     Lagert die neuen 3.3.0-Einstellungsschlüssel (Vorlagen bei neuer Datei,
           Code-Folding, Webhook-/Home-Assistant-Brücke, Externe Werkzeuge) aus,
           damit settings.py und settings_v3.py kompakt unter 300 Zeilen bleiben.
Schnittstelle:
    V33_DEFAULT_SETTINGS, V33_ALLOWED_ENUMS, V33_INT_RANGES
    validate_v33_value(key, value) -> (ok, cleaned) | None
    sanitize_v33_for_export(payload) -> dict
    merge_v33_secrets(base, imported) -> dict
Benutzt von: settings_v3.py, settings.py, settings_tab_v33.py.
"""

from .settings_v34 import V34_ALLOWED_ENUMS, V34_DEFAULT_SETTINGS
from .settings_v35 import (
    V35_ALLOWED_ENUMS, V35_DEFAULT_SETTINGS, merge_v35_secrets, sanitize_v35_for_export,
)
from .settings_v36 import V36_DEFAULT_SETTINGS, V36_INT_RANGES

TEMPLATE_CHOICES = ("none", "yaml", "html", "csv", "json", "markdown")
OUTPUT_MODES = ("window", "clipboard", "replace", "insert")
SECRET_KEYS = ("webhook_token", "webhook_listener_token")

V33_DEFAULT_SETTINGS = {
    # Vorlagen-Generator (templates.py)
    "auto_template_on_new": False,
    "default_new_template": "none",
    # Code-Folding (code_folding.py)
    "code_folding_enabled": True,
    # Webhook- & Home-Assistant-Brücke (webhook_bridge.py)
    "webhook_url": "",
    "webhook_token": "",
    "webhook_on_save": False,
    "webhook_listener_enabled": False,
    "webhook_listener_port": 18765,
    "webhook_listener_token": "",
    # Externe Werkzeuge (external_tools.py)
    "external_tools": [],
    **V34_DEFAULT_SETTINGS,
    **V35_DEFAULT_SETTINGS,
    **V36_DEFAULT_SETTINGS,
}

V33_ALLOWED_ENUMS = {
    "default_new_template": TEMPLATE_CHOICES,
    **V34_ALLOWED_ENUMS,
    **V35_ALLOWED_ENUMS,
}

V33_INT_RANGES = {
    "webhook_listener_port": (1024, 65535),
    **V36_INT_RANGES,
}


def validate_external_tools(raw) -> list[dict] | None:
    """Prüft und bereinigt die Liste konfigurierter externer Werkzeuge."""
    if not isinstance(raw, list):
        return None
    cleaned = []
    for item in raw[:64]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).strip()
        cmd = str(item.get("command", "")).strip()
        if not name or not cmd:
            continue
        mode = str(item.get("output_mode", "window")).strip()
        if mode not in OUTPUT_MODES:
            mode = "window"
        cleaned.append({
            "name": name[:80],
            "command": cmd[:300],
            "args": str(item.get("args", "")).strip()[:500],
            "cwd": str(item.get("cwd", "")).strip()[:300],
            "shortcut": str(item.get("shortcut", "")).strip()[:40],
            "output_mode": mode,
        })
    return cleaned


def validate_v33_value(key: str, value):
    """Sondervalidierung für verschachtelte 3.3.0-Werte; None = Standardprüfung."""
    if key == "external_tools":
        cleaned = validate_external_tools(value)
        if cleaned is None:
            return False, None
        return True, cleaned
    return None


def sanitize_v33_for_export(payload: dict) -> dict:
    """Entfernt Webhook-Tokens vor dem JSON-Export."""
    out = dict(payload)
    for k in SECRET_KEYS:
        if k in out:
            out[k] = ""
    return sanitize_v35_for_export(out)


def merge_v33_secrets(base: dict, imported: dict) -> dict:
    """Behält vorhandene lokale Webhook-Tokens, wenn die Import-Datei sie leer lässt."""
    out = dict(imported)
    for k in SECRET_KEYS:
        if not out.get(k) and base.get(k):
            out[k] = base[k]
    return merge_v35_secrets(base, out)
