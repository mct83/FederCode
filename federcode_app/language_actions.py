# -*- coding: utf-8 -*-
"""
language_actions.py – Sprache wechseln, Einstellungen zurücksetzen, Hilfe/Änderungsprotokoll öffnen.

Mixin für FederCodeApp (app.py). Sprachwechsel wirkt SOFORT: Menüleiste, Statusleiste,
Suchleiste und Fenstertitel werden neu beschriftet; später geöffnete Dialoge sind
ohnehin in der neuen Sprache. Offene Hilfe-/Änderungsfenster werden beim Wechsel
geschlossen (beim nächsten Öffnen erscheinen sie in der neuen Sprache); ein bereits
offenes Vergleichsfenster behält seine Sprache bis zum nächsten Öffnen.

Schnittstelle (auf der App):
    apply_language()              – UI nach geänderter settings["language"] neu beschriften
    reset_all_settings(parent)    – Rückfrage, dann Standardwerte; True, wenn zurückgesetzt
    show_help(event=None)         – Hilfe-Fenster (F1)
    show_changelog()              – Änderungsprotokoll-Fenster
Benutzt in app: settings, vars, root, statusbar, findbar, menus.
"""

import tkinter as tk
from tkinter import messagebox

from . import help_window, menus
from .i18n import get_language, set_language, tr
from .settings import reset_settings, save_settings


class LanguageActions:
    def apply_language(self):
        """Alle sichtbaren Beschriftungen in settings["language"] neu setzen."""
        self._ui_lang = set_language(self.settings["language"])
        for win in list(getattr(self, "_aux_windows", [])):
            try:
                win.destroy()
            except tk.TclError:
                pass
        self._aux_windows = []
        old = self.root.cget("menu")
        menus.build_menus(self)                      # neue Menüleiste in der neuen Sprache
        if old:
            try:
                self.root.nametowidget(old).destroy()
            except (tk.TclError, KeyError):
                pass
        self.vars["read_only"].set(self.read_only)
        self.vars["preview_live"].set(self.settings["preview_live_unsaved"])
        self.vars["show_tabs"].set(self.settings["show_tabs"])
        self.vars["markdown_preview"].set(self.settings["markdown_preview_enabled"])
        self.tab_bar.retranslate()
        self.statusbar.retranslate()
        self.findbar.retranslate()
        self.update_title()
        self.update_status()

    def language_changed(self) -> bool:
        return self.settings["language"] != getattr(self, "_ui_lang", get_language())

    def reset_all_settings(self, parent=None) -> bool:
        """Nach Rückfrage alle Einstellungen auf Standard (außer „Zuletzt geöffnet“ und
        Fensterlage). Die Sprache geht dabei zurück auf Deutsch."""
        ok = messagebox.askyesno(
            tr("Einstellungen zurücksetzen"),
            tr("Alle Einstellungen auf die Standardwerte zurücksetzen?\n\n"
               "Das betrifft Design, Schrift, Sprache (wird wieder Deutsch), Anzeige-Schalter, "
               "Vergleich, Vorschau, Rechtschreibprüfung und Diktat. "
               "„Zuletzt geöffnet“ und die Fensterlage bleiben erhalten."),
            icon="warning", parent=parent or self.root)
        if not ok:
            return False
        fresh = reset_settings(self.settings)
        self.settings.clear()
        self.settings.update(fresh)
        save_settings(self.settings)
        self.apply_all_settings(save=False)
        return True

    def show_help(self, event=None):
        help_window.open_help(self)

    def show_changelog(self):
        help_window.open_changelog(self)
