# -*- coding: utf-8 -*-
"""
v34_wiring.py – Mixin V34Actions für FederCode 3.4.0.

Zweck:     Bindet die neuen 3.4.0-Funktionen (KI-Chat, Onlinesuche, klickbare
           Code-Folding-Pfeile, Tab-Modus-Synchronisation, Windows-Titelleiste)
           sauber über V33Actions an FederCodeApp an, ohne app.py wachsen zu lassen.
Schnittstelle:
    Mixin V34Actions mit _init_v34(), _apply_v34_theme(), _apply_v34_settings(),
    open_ai_chat(), search_selection_online(), apply_windows_titlebar_all().
Benutzt von: v33_wiring.py, menus_v3.py, menus_v33.py.
"""

from . import ai_chat, web_search
from .themes import is_dark_theme
from .windows_theme import apply_windows_titlebar


class V34Actions:
    """Mixin für alle neuen 3.4.0-Funktionen (über V33Actions in FederCodeApp)."""

    def _init_v34(self):
        if hasattr(self, "code_folding"):
            self.editor.set_fold_provider(
                self.code_folding.gutter_markers,
                self.code_folding.on_gutter_arrow_click,
            )
        self.apply_windows_titlebar_all()

    def _apply_v34_theme(self):
        self.apply_windows_titlebar_all()
        if hasattr(self, "editor"):
            self.editor.schedule_gutter()

    def _apply_v34_settings(self):
        enabled = bool(self.settings.get("tabs_enabled", True))
        if "tabs_enabled" in getattr(self, "vars", {}):
            self.vars["tabs_enabled"].set(enabled)
        if not enabled and len(getattr(self, "tabs", [])) > 1:
            self.set_tabs_enabled(False)
        else:
            self.apply_tab_bar_visibility()
        self.apply_windows_titlebar_all()
        if hasattr(self, "editor"):
            self.editor.schedule_gutter()

    def apply_windows_titlebar_all(self):
        """Passt die native Windows-Titelleiste von Hauptfenster & offenen Hilfsfenstern an."""
        sync = bool(self.settings.get("sync_windows_titlebar", True))
        dark = is_dark_theme(self.settings.get("theme", "dark"))
        apply_windows_titlebar(self.root, dark, enabled=sync)
        for win in list(getattr(self, "_aux_windows", [])):
            try:
                if win.winfo_exists():
                    apply_windows_titlebar(win, dark, enabled=sync)
            except Exception:
                pass

    def open_ai_chat(self, initial_messages=None, opener=None):
        """Öffnet das große, zentrierte KI-Chat-Fenster (Strg+Alt+C)."""
        return ai_chat.open_ai_chat(self, initial_messages=initial_messages, opener=opener)

    def search_selection_online(self, opener=None):
        """Sucht den markierten Text (oder das Wort unter dem Cursor) online."""
        return web_search.search_online(self, opener=opener)
