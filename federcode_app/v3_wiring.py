# -*- coding: utf-8 -*-
"""
v3_wiring.py – Mixin V3Actions für FederCodeApp (alle 3.0.0-Funktionen sauber gebündelt).

Zweck:     Bindet KI-Assistent, Web-Links, Lexikon, Plug-ins, Befehlspalette,
           eigene Textbausteine, Datei-Überwachung, Auto-Backup und Emoji-Auswahl
           an FederCodeApp an, ohne app.py über 300 Zeilen wachsen zu lassen.
Schnittstelle:
    Mixin V3Actions mit _init_v3(), _apply_v3_theme(), _apply_v3_settings(),
    _shutdown_v3(), plus alle Aktionsmethoden.
Benutzt von: app.py, menus_v3.py, command_palette.py, clipboard_actions.py.
"""

import tkinter as tk
from tkinter import messagebox

from . import (
    ai_actions, command_palette, dictation_polish, emoji_picker,
    lexicon, menus_v3, print_actions, user_snippets,
)
from .auto_backup import AutoBackupManager
from .file_watch import FileWatcher
from .i18n import tr
from .links import LINK_TAG, highlight_links, open_url_in_browser, url_at_index
from .plugin_manager import create_example_plugin, discover_plugins, run_plugin_entry
from .v33_wiring import V33Actions


class V3Actions(V33Actions):
    """Mixin für alle neuen 3.0.0-Funktionen in FederCodeApp."""

    def _init_v3(self):
        self._plugins = []
        self.file_watcher = FileWatcher(self)
        self.auto_backup = AutoBackupManager(self)
        self.reload_plugins(silent=True)
        self._init_v33()

    def _start_v3_services(self):
        self.file_watcher.sync_with_settings()
        self.auto_backup.sync_with_settings()
        self._start_v33_services()

    def _apply_v3_theme(self):
        c = self.c
        self.text.tag_configure(LINK_TAG, foreground=c["syn_link"], underline=True)
        self.text.tag_raise(LINK_TAG)
        self._apply_v33_theme()

    def _apply_v3_settings(self):
        if hasattr(self, "file_watcher"):
            self.file_watcher.sync_with_settings()
        if hasattr(self, "auto_backup"):
            self.auto_backup.sync_with_settings()
        self.reload_plugins(silent=True)
        self.refresh_links()
        self._apply_v33_settings()

    def _shutdown_v3(self):
        if hasattr(self, "file_watcher"):
            self.file_watcher.stop()
        if hasattr(self, "auto_backup"):
            self.auto_backup.cleanup_on_exit()
        self._shutdown_v33()

    # -------------------------------------------------------------- Web-Links
    def refresh_links(self):
        highlight_links(self.text, bool(self.settings.get("detect_links", True)))

    def open_web_url(self, url: str) -> bool:
        ok = open_url_in_browser(
            url,
            self.settings.get("preferred_browser", "system"),
            self.settings.get("custom_browser_path", ""),
        )
        if not ok:
            self.statusbar.show_message(tr("Link konnte nicht geöffnet werden: {url}", url=url))
        return ok

    def on_link_click(self, event):
        if not self.settings.get("detect_links", True):
            return None
        try:
            idx = self.text.index(f"@{int(event.x)},{int(event.y)}")
        except (tk.TclError, TypeError, ValueError, AttributeError):
            return None
        url = url_at_index(self.text, idx)
        if url:
            self.open_web_url(url)
            return "break"
        return None

    # -------------------------------------------------------------- KI & Lexikon
    def run_ai_preset(self, action_key: str):
        ai_actions.run_ai_action(self, action_key)

    def open_ai_prompt(self):
        ai_actions.ask_custom_ai_prompt(self)

    def open_dictation_polish(self, opener=None):
        return dictation_polish.open_dictation_polish(self, opener=opener)

    def lookup_lexicon(self):
        lexicon.lookup_in_editor(self)

    # -------------------------------------------------------------- Plug-ins
    def reload_plugins(self, silent: bool = False):
        if self.settings.get("plugins_enabled", True):
            self._plugins = discover_plugins()
        else:
            self._plugins = []
        menus_v3.rebuild_plugins_menu(self)
        if not silent:
            self.statusbar.show_message(tr("{n} Plug-in(s) geladen.", n=len(self._plugins)))

    def execute_plugin(self, entry):
        return run_plugin_entry(self, entry)

    def create_example_user_plugin(self):
        path = create_example_plugin()
        self.reload_plugins(silent=True)
        messagebox.showinfo(tr("Plug-ins"), tr("Beispiel-Plug-in angelegt:\n{path}", path=str(path)),
                            parent=self.root)

    # -------------------------------------------------------------- Palette, Snippets, Emoji
    def open_command_palette(self):
        return command_palette.open_command_palette(self)

    def open_snippets_dialog(self):
        return user_snippets.open_snippets_dialog(self)

    def expand_user_snippet(self):
        return user_snippets.expand_at_cursor(self)

    def open_emoji_picker(self):
        return emoji_picker.open_emoji_picker(self)

    def add_v3_context_items(self, menu: tk.Menu, index: str, has_sel: bool):
        menus_v3.add_v3_context_items(self, menu, index, has_sel)

    # -------------------------------------------------------------- Drucken & PDF (3.2.0)
    def print_document(self, opener=None):
        return print_actions.print_document(self, opener=opener)

    def export_pdf(self, target_path=None):
        return print_actions.export_pdf_dialog(self, target_path=target_path)
