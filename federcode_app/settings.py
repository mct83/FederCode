# -*- coding: utf-8 -*-
"""
settings.py – Einstellungen laden, speichern, exportieren, importieren und Verlauf (3.5.0).

Zweck:     Ohne GUI testbar. Speichert als JSON in federcode_settings.json (neben der EXE /
           im Installationsordner, mit optionalem eigenem Speicherpfad und AppData-Fallback).
           API-Schlüssel und Webhook-Tokens werden unter Windows per DPAPI verschlüsselt.
Schnittstelle:
    DEFAULT_SETTINGS                   – alle bekannten Schlüssel mit Standardwerten
    settings_file() -> Path            – aktiver Speicherort (federcode_settings.json)
    load_settings() -> dict            – lädt & entschlüsselt (inkl. Legacy-Fallback)
    reset_settings(dict) -> dict       – Standardwerte; Verlauf und Fensterlage bleiben
    save_settings(dict) -> bool        – sicher speichern (DPAPI-verschlüsselte Keys + Austausch)
    export_settings(dict, path)        – Einstellungen als JSON-Datei exportieren (ohne API-Keys)
    import_settings(path, base) -> dict – JSON-Datei prüfen und gültige Werte übernehmen
    add_recent(liste, pfad, max_anzahl) -> neue Liste (neuester zuerst)
Benutzt von: app.py, file_actions.py, dialogs.py, settings_dialog.py, tab_actions.py.
"""

import copy
import json
import os
from pathlib import Path

from .config_store import candidate_read_files, resolve_settings_file
from .platform_keys import default_font, default_font_size
from .secret_store import decrypt_settings_secrets, encrypt_settings_secrets
from .settings_v33 import merge_v33_secrets
from .settings_v3 import (
    V3_ALLOWED_ENUMS, V3_DEFAULT_SETTINGS, V3_INT_RANGES,
    merge_imported_profiles, sanitize_for_export, validate_v3_value,
)
from .themes import THEMES
from .windows_theme import SYSTEM_THEME_ID

DEFAULT_SETTINGS = {
    "theme": "dark",
    "language": "de",             # Oberflächensprache: "de" (Standard) oder "en"
    "font_family": default_font(),      # Windows: Consolas, Mac: Menlo
    "font_size": default_font_size(),
    "wrap": True,
    "line_numbers": True,
    "highlight_active_line": True,
    "active_line_border": False,
    "syntax_highlight": True,
    "tab_width": 4,
    "tabs_to_spaces": True,
    "completions": True,         # Code-Vorschläge beim Tippen (Statusleisten-Schalter)
    "show_trailing_ws": False,
    "make_backup": True,          # beim Speichern „datei.bak“ anlegen
    "default_newline": "CRLF",    # für neue Dateien: CRLF, LF oder CR
    "window_geometry": "1000x650",
    "window_zoomed": False,
    "recent_files": [],
    # Dateivergleich (diff_window.py)
    "diff_layout": "side",        # "side" = nebeneinander, "stacked" = untereinander
    "diff_ignore_ws": False,      # Leerzeichen-Unterschiede ignorieren
    "diff_ignore_case": False,    # Groß-/Kleinschreibung ignorieren
    # Tabs & Sitzung (tab_actions.py)
    "show_tabs": True,            # Tab-Leiste oben anzeigen (aus = mehr Platz)
    "restore_session": False,     # offene Dateien beim Neustart wiederherstellen (Standard: Aus)
    "session_tabs": [],           # offene Dateipfade beim Beenden
    "session_active_tab": 0,      # Index des aktiven Tabs beim Beenden
    # Browser-Vorschau (preview_actions.py)
    "preview_live_unsaved": False,  # auch ungespeicherte Änderungen nach kurzer Pause zeigen
    "markdown_preview_enabled": True,  # Live-Markdown-Vorschau im Browser aktiv
    # Rechtschreibprüfung (spell_actions.py, nur Windows)
    "spellcheck": False,
    "spell_lang": "de-DE",        # "de-DE", "en-US" oder "de-DE+en-US"
    "spell_selftest_ok": "",      # "<Version>|<Sprachen>" nach bestandenem Selbsttest
    # Diktat (speech_actions.py, nur Windows)
    "speech_mode": "win_h",       # "win_h" = Windows-Spracheingabe, "sapi" = klassisch
    "speech_lang": "de-DE",       # Sprache für "sapi"
    **V3_DEFAULT_SETTINGS,
}

MAX_RECENT = 10

_ALLOWED_ENUMS = {
    "language": ("de", "en"),
    "default_newline": ("CRLF", "LF", "CR"),
    "diff_layout": ("side", "stacked"),
    "spell_lang": ("de-DE", "en-US", "de-DE+en-US"),
    "speech_mode": ("win_h", "sapi"),
    "speech_lang": ("de-DE", "en-US"),
    **V3_ALLOWED_ENUMS,
}

_INT_RANGES = {
    "font_size": (8, 36),
    "tab_width": (1, 16),
    "session_active_tab": (0, 999),
    **V3_INT_RANGES,
}


def settings_file() -> Path:
    return resolve_settings_file()


def _fresh_defaults() -> dict:
    return copy.deepcopy(DEFAULT_SETTINGS)


def _validate_value(key: str, value):
    """Prüft Typ und Wertebereich eines bekannten Schlüssels; gibt (ok, bereinigt) zurück."""
    special = validate_v3_value(key, value)
    if special is not None:
        return special
    default = DEFAULT_SETTINGS[key]
    if value is None or type(value) is not type(default):
        return False, None
    if key == "theme":
        return (value in THEMES or value == SYSTEM_THEME_ID), value
    if key in _ALLOWED_ENUMS:
        return (value in _ALLOWED_ENUMS[key]), value
    if key in _INT_RANGES:
        lo, hi = _INT_RANGES[key]
        return True, max(lo, min(hi, value))
    if isinstance(default, list):
        return all(isinstance(x, str) for x in value), list(value)
    return True, value


def load_settings() -> dict:
    """Standardwerte + gespeicherte Werte (nur bekannte Schlüssel, Keys entschlüsselt)."""
    data = _fresh_defaults()
    stored = None
    for candidate in candidate_read_files():
        try:
            with open(candidate, "r", encoding="utf-8") as f:
                parsed = json.load(f)
            if isinstance(parsed, dict):
                stored = parsed
                break
        except (OSError, ValueError):
            continue
    if isinstance(stored, dict):
        for key in DEFAULT_SETTINGS:
            if key in stored:
                ok, cleaned = _validate_value(key, stored[key])
                if ok:
                    data[key] = cleaned
    return decrypt_settings_secrets(data)


def save_settings(settings: dict) -> bool:
    """Speichert alle Einstellungen sicher (API-Keys unter Windows DPAPI-verschlüsselt)."""
    path = settings_file()
    tmp = path.with_suffix(".tmp")
    to_write = encrypt_settings_secrets(settings)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(to_write, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def export_settings(settings: dict, path) -> None:
    """Exportiert bekannte Einstellungen sauber formatiert als JSON-Datei (ohne API-Keys)."""
    payload = {}
    for key in DEFAULT_SETTINGS:
        if key in settings:
            ok, cleaned = _validate_value(key, settings[key])
            if ok:
                payload[key] = cleaned
    payload = sanitize_for_export(payload)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def import_settings(path, base: dict | None = None) -> dict:
    """Lädt eine JSON-Datei, prüft Schlüssel/Typen und mischt sie auf base (oder Defaults).
    Wirft ValueError bei ungültigem JSON oder wenn kein bekannter Schlüssel enthalten ist."""
    with open(path, "r", encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except ValueError as exc:
            raise ValueError(f"Ungültiges JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError("JSON-Wurzel muss ein Objekt sein.")
    merged = _fresh_defaults()
    if isinstance(base, dict):
        for key in DEFAULT_SETTINGS:
            if key in base:
                ok, cleaned = _validate_value(key, base[key])
                if ok:
                    merged[key] = cleaned
    applied = 0
    for key in DEFAULT_SETTINGS:
        if key in raw:
            ok, cleaned = _validate_value(key, raw[key])
            if ok:
                if key == "ai_profiles":
                    merged[key] = merge_imported_profiles(merged.get("ai_profiles"), cleaned)
                else:
                    merged[key] = cleaned
                applied += 1
    if applied == 0:
        raise ValueError("Keine gültigen FederCode-Einstellungen in der Datei gefunden.")
    if isinstance(base, dict):
        merged = merge_v33_secrets(base, merged)
    return decrypt_settings_secrets(merged)


# Beim „Zurücksetzen“ bleiben Verlauf und Fensterlage erhalten (keine Vorlieben).
KEEP_ON_RESET = ("recent_files", "window_geometry", "window_zoomed")


def reset_settings(current: dict) -> dict:
    """Alle Einstellungen auf Standard (inkl. Sprache Deutsch); „Zuletzt geöffnet“
    und Fensterlage bleiben."""
    fresh = _fresh_defaults()
    for key in KEEP_ON_RESET:
        if key in current:
            fresh[key] = current[key]
    return fresh


def add_recent(recent: list, path: str, max_count: int = MAX_RECENT) -> list:
    """Pfad vorne einfügen, Duplikate (auch andere Groß-/Kleinschreibung) entfernen."""
    norm = os.path.normcase(os.path.abspath(path))
    rest = [p for p in recent if os.path.normcase(os.path.abspath(p)) != norm]
    return [path] + rest[: max_count - 1]
