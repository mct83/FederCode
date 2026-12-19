# -*- coding: utf-8 -*-
"""
settings_v35.py – Neue Einstellungsschlüssel & Secret-Regeln für FederCode 3.5.0.

Zweck:     Lagert die neuen 3.5.0-Einstellungen (KI-Antwortsprache DE/EN,
           optionaler MCP-API-Schlüssel) aus, damit settings.py und
           settings_v33.py kompakt unter 300 Zeilen bleiben.
Schnittstelle:
    AI_RESPONSE_LANG_ORDER
    V35_DEFAULT_SETTINGS, V35_ALLOWED_ENUMS, V35_SECRET_KEYS
    sanitize_v35_for_export(payload) -> dict
    merge_v35_secrets(base, imported) -> dict
Benutzt von: settings_v33.py, settings.py, settings_tab_v35.py.
"""

AI_RESPONSE_LANG_ORDER = ("de", "en")

V35_DEFAULT_SETTINGS = {
    "ai_response_language": "de",
    "mcp_api_key": "",
}

V35_ALLOWED_ENUMS = {
    "ai_response_language": AI_RESPONSE_LANG_ORDER,
}

V35_SECRET_KEYS = ("mcp_api_key",)


def sanitize_v35_for_export(payload: dict) -> dict:
    """Entfernt MCP-API-Keys vor dem normalen JSON-Export."""
    out = dict(payload)
    for key in V35_SECRET_KEYS:
        if key in out:
            out[key] = ""
    return out


def merge_v35_secrets(base: dict, imported: dict) -> dict:
    """Behält vorhandene lokale MCP-API-Keys, wenn die Import-Datei sie leer lässt."""
    out = dict(imported)
    for key in V35_SECRET_KEYS:
        if not out.get(key) and base.get(key):
            out[key] = base[key]
    return out
