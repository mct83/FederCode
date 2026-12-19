# -*- coding: utf-8 -*-
"""
settings_v34.py – Neue Einstellungsschlüssel & Validierung für FederCode 3.4.0.

Zweck:     Lagert die neuen 3.4.0-Einstellungen (Tab-Modus, Code-Folding-Pfeile,
           Windows-Titelleisten-Sync, Online-Suchmaschine, KI-Fenster Immer-im-Vordergrund)
           aus, damit settings.py und settings_v33.py kompakt bleiben.
Schnittstelle:
    V34_DEFAULT_SETTINGS, V34_ALLOWED_ENUMS
Benutzt von: settings_v33.py, settings_v3.py, settings.py.
"""

from .web_search import SEARCH_ENGINE_ORDER

V34_DEFAULT_SETTINGS = {
    "tabs_enabled": True,
    "code_folding_arrows": True,
    "sync_windows_titlebar": True,
    "web_search_engine": "google",
    "web_search_custom_url": "https://www.google.com/search?q={query}",
    "ai_window_topmost": False,
}

V34_ALLOWED_ENUMS = {
    "web_search_engine": SEARCH_ENGINE_ORDER,
}
