# -*- coding: utf-8 -*-
"""
settings_v36.py – Neue Einstellungsschlüssel & Fenstergrößen-Defaults für FederCode 3.6.0.

Zweck:     Lagert die neuen 3.6.0-Einstellungen (Dialog-Fenstergrößen für Einstellungen,
           Hilfe, Befehlspalette, KI-Chat, KI-Ergebnis sowie automatisches Merken
           geänderter Größen) aus, damit settings.py kompakt unter 300 Zeilen bleibt.
Schnittstelle:
    DIALOG_SIZE_SPECS             – Metadaten je Dialog (w_key, h_key, def_w, def_h, min_w, min_h)
    V36_DEFAULT_SETTINGS          – Standardwerte für settings.py
    V36_INT_RANGES                – Gültige Pixel-Bereiche zum Clamping
    get_dialog_size(s, key) -> (w, h)
Benutzt von: settings_v33.py, settings_tab_windows.py, window_utils.py.
"""

MAX_DLG_W = 3840
MAX_DLG_H = 2160

# dialog_key: (w_key, h_key, default_w, default_h, min_w, min_h)
DIALOG_SIZE_SPECS: dict[str, tuple[str, str, int, int, int, int]] = {
    "settings": ("dlg_settings_w", "dlg_settings_h", 1100, 760, 780, 580),
    "help": ("dlg_help_w", "dlg_help_h", 1440, 960, 720, 500),
    "palette": ("dlg_palette_w", "dlg_palette_h", 960, 680, 640, 420),
    "ai_chat": ("dlg_ai_chat_w", "dlg_ai_chat_h", 1000, 740, 680, 480),
    "ai_result": ("dlg_ai_result_w", "dlg_ai_result_h", 920, 680, 640, 440),
}

V36_DEFAULT_SETTINGS = {
    "remember_dialog_sizes": True,
    "dlg_settings_w": 1100,
    "dlg_settings_h": 760,
    "dlg_help_w": 1440,
    "dlg_help_h": 960,
    "dlg_palette_w": 960,
    "dlg_palette_h": 680,
    "dlg_ai_chat_w": 1000,
    "dlg_ai_chat_h": 740,
    "dlg_ai_result_w": 920,
    "dlg_ai_result_h": 680,
}

V36_INT_RANGES = {
    w_key: (min_w, MAX_DLG_W)
    for w_key, _hk, _dw, _dh, min_w, _mh in DIALOG_SIZE_SPECS.values()
} | {
    h_key: (min_h, MAX_DLG_H)
    for _wk, h_key, _dw, _dh, _mw, min_h in DIALOG_SIZE_SPECS.values()
}


def get_dialog_size(settings: dict, dialog_key: str) -> tuple[int, int]:
    """Liefert die konfigurierte (und geclampte) Startgröße (w, h) für einen Dialog."""
    spec = DIALOG_SIZE_SPECS.get(dialog_key)
    if spec is None:
        return (960, 680)
    w_key, h_key, def_w, def_h, min_w, min_h = spec
    try:
        w = int(settings.get(w_key, def_w))
    except (TypeError, ValueError):
        w = def_w
    try:
        h = int(settings.get(h_key, def_h))
    except (TypeError, ValueError):
        h = def_h
    return (max(min_w, min(MAX_DLG_W, w)), max(min_h, min(MAX_DLG_H, h)))
