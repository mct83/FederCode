# -*- coding: utf-8 -*-
"""
tab_actions.py – Tab-Verwaltung und Sitzungswiederherstellung (2.5.0).

Zweck:     Verwaltet mehrere offene Dokumente über TabDoc + TabBar, tauscht beim
           Tab-Wechsel sauber den gesamten Editor-Zustand, blendet die Tab-Leiste
           bei show_tabs=False komplett aus und sichert/lädt die offene Sitzung.
Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, editor, text, settings, vars, path, encoding, newline, dirty, read_only,
    lang, manual_lang, version, _disk_stamp, _set_content(), set_dirty(),
    set_read_only(), update_language(), schedule_all(), schedule_highlight(),
    update_title(), confirm_discard(), open_path()
Schnittstelle:
    _init_tabs()                 – einmal beim Start (app.__init__)
    new_tab(event=None)          – neuen leeren Tab öffnen (Strg+T)
    switch_tab(idx)              – zu Tab idx wechseln
    next_tab(event=None)         – zum nächsten Tab (Strg+Tab)
    prev_tab(event=None)         – zum vorherigen Tab (Strg+Umschalt+Tab)
    close_tab(idx=None, event=None) – Tab schließen (Strg+W / × / Mittelklick)
    find_tab_by_path(path)       – Tab-Index einer bereits offenen Datei oder None
    toggle_tabs()                – Tab-Leiste ein-/ausschalten (persistent)
    apply_tab_bar_visibility()   – Tab-Leiste packen oder komplett verstecken
    refresh_tab_bar()            – Beschriftung/Dirty-Marker der Tabs aktualisieren
    confirm_discard_all() -> bool – vor Beenden alle geänderten Tabs prüfen
    save_session_tabs()          – offene Dateipfade + aktiven Tab in settings sichern
    restore_session_tabs() -> bool – gespeicherte Sitzung beim Start laden
Benutzt von: app.py, file_actions.py, menus.py, language_actions.py.
"""

import os
from pathlib import Path

from .settings import save_settings
from .tab_bar import TabBar, TabDoc


def _norm_path(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


class TabActions:
    def _init_tabs(self):
        """Tab-Liste und Tab-Leiste anlegen (einmal aus app.__init__)."""
        self.tabs: list[TabDoc] = [self._make_empty_tab()]
        self.active_tab = 0
        self.tab_bar = TabBar(
            self.root,
            on_select=self.switch_tab,
            on_close=self.close_tab,
            on_new=self.new_tab,
        )

    def _make_empty_tab(self) -> TabDoc:
        return TabDoc(newline=self.settings["default_newline"])

    def _save_active_tab_state(self):
        """Aktuellen Editor-Zustand in self.tabs[self.active_tab] sichern."""
        if not self.tabs:
            return
        doc = self.tabs[self.active_tab]
        doc.path = self.path
        doc.text = self.text.get("1.0", "end-1c")
        doc.dirty = self.dirty
        doc.lang = self.lang
        doc.manual_lang = self.manual_lang
        doc.encoding = self.encoding
        doc.newline = self.newline
        doc.cursor = self.text.index("insert")
        doc.scroll_y = self.text.yview()[0]
        doc.read_only = self.read_only
        doc.disk_stamp = self._disk_stamp
        doc.version = self.version
        if hasattr(self, "bookmarks"):
            doc.bookmarks = self.bookmarks.lines()

    def _load_tab_state(self, idx: int):
        """Zustand von self.tabs[idx] in den Editor laden."""
        self.active_tab = idx
        doc = self.tabs[idx]
        if hasattr(self, "code_folding"):
            self.code_folding.unfold_all()
        self._set_content(doc.text)
        self.path = doc.path
        self.encoding = doc.encoding
        self.newline = doc.newline
        self.manual_lang = doc.manual_lang
        self._disk_stamp = doc.disk_stamp
        self.version = doc.version
        self._preview_from_buffer = False
        self.set_read_only(doc.read_only)
        self.set_dirty(doc.dirty)
        self.update_language()
        try:
            self.text.mark_set("insert", doc.cursor)
            self.text.yview_moveto(doc.scroll_y)
        except Exception:
            self.text.mark_set("insert", "1.0")
        if hasattr(self, "bookmarks"):
            self.bookmarks.set_lines(doc.bookmarks)
        self.schedule_all()
        self.schedule_highlight(0)
        self.update_title()
        self.refresh_tab_bar()

    def new_tab(self, event=None):
        """Neuen leeren Tab anlegen und aktivieren (Strg+T / „+“)."""
        if not self.settings.get("tabs_enabled", True):
            self.new_file()
            return "break"
        self._save_active_tab_state()
        self.tabs.append(self._make_empty_tab())
        self._load_tab_state(len(self.tabs) - 1)
        if hasattr(self, "maybe_apply_template_v33"):
            self.maybe_apply_template_v33()
        self.text.focus_set()
        return "break"

    def switch_tab(self, idx: int):
        """Zu einem anderen Tab wechseln."""
        if idx == self.active_tab or not (0 <= idx < len(self.tabs)):
            return
        self._save_active_tab_state()
        self._load_tab_state(idx)
        self.text.focus_set()

    def next_tab(self, event=None):
        if len(self.tabs) > 1:
            self.switch_tab((self.active_tab + 1) % len(self.tabs))
        return "break"

    def prev_tab(self, event=None):
        if len(self.tabs) > 1:
            self.switch_tab((self.active_tab - 1) % len(self.tabs))
        return "break"

    def close_tab(self, idx: int | None = None, event=None):
        """Tab schließen (mit Rückfrage bei ungespeicherten Änderungen)."""
        if not self.tabs:
            return "break"
        target = self.active_tab if idx is None else idx
        if not (0 <= target < len(self.tabs)):
            return "break"
        self._save_active_tab_state()
        if target != self.active_tab and self.tabs[target].dirty:
            self._load_tab_state(target)
        if self.tabs[target].dirty and not self.confirm_discard():
            return "break"
        self.tabs.pop(target)
        if not self.tabs:
            self.tabs.append(self._make_empty_tab())
            self._load_tab_state(0)
            return "break"
        if target < self.active_tab:
            self.active_tab -= 1
            self.refresh_tab_bar()
        elif target == self.active_tab:
            self._load_tab_state(min(target, len(self.tabs) - 1))
        else:
            self.refresh_tab_bar()
        return "break"

    def find_tab_by_path(self, path: str) -> int | None:
        """Index eines bereits offenen Tabs mit demselben Dateipfad (oder None)."""
        if not path or not getattr(self, "tabs", None):
            return None
        self._save_active_tab_state()
        wanted = _norm_path(path)
        for idx, doc in enumerate(self.tabs):
            if doc.path and _norm_path(doc.path) == wanted:
                return idx
        return None

    def toggle_tabs(self):
        """Tab-Leiste ein- oder ausschalten (Einstellung bleibt erhalten)."""
        self.settings["show_tabs"] = bool(self.vars["show_tabs"].get())
        save_settings(self.settings)
        self.apply_tab_bar_visibility()

    def set_tabs_enabled(self, enabled: bool) -> bool:
        """Schaltet den Tab-Modus komplett ein oder aus (schließt ggf. übrige Tabs)."""
        enabled = bool(enabled)
        if not enabled and len(getattr(self, "tabs", [])) > 1:
            self._save_active_tab_state()
            keep = self.active_tab
            for idx in range(len(self.tabs) - 1, -1, -1):
                if idx == keep:
                    continue
                if self.tabs[idx].dirty:
                    self._load_tab_state(idx)
                    if not self.confirm_discard():
                        if "tabs_enabled" in getattr(self, "vars", {}):
                            self.vars["tabs_enabled"].set(True)
                        return False
                self.tabs.pop(idx)
                if idx < keep:
                    keep -= 1
            self.active_tab = min(keep, len(self.tabs) - 1)
            self._load_tab_state(self.active_tab)
        self.settings["tabs_enabled"] = enabled
        if "tabs_enabled" in getattr(self, "vars", {}):
            self.vars["tabs_enabled"].set(enabled)
        save_settings(self.settings)
        self.apply_tab_bar_visibility()
        return True

    def toggle_tabs_mode(self):
        """Tab-Modus über das Ansicht-Menü umschalten."""
        self.set_tabs_enabled(bool(self.vars["tabs_enabled"].get()))

    def apply_tab_bar_visibility(self):
        """Tab-Leiste zeigen oder komplett ausblenden (0 px Platzbedarf)."""
        if not hasattr(self, "tab_bar"):
            return
        if self.settings.get("tabs_enabled", True) and self.settings.get("show_tabs", True):
            if not self.tab_bar.winfo_manager():
                self.tab_bar.pack(side="top", fill="x", before=self.editor)
            self.refresh_tab_bar()
        else:
            self.tab_bar.pack_forget()

    def refresh_tab_bar(self):
        """Titel und Dirty-Sternchen in der Tab-Leiste aktuell halten."""
        if not getattr(self, "tabs", None) or not hasattr(self, "tab_bar"):
            return
        doc = self.tabs[self.active_tab]
        doc.path = self.path
        doc.dirty = self.dirty
        self.tab_bar.set_tabs(self.tabs, self.active_tab)

    def confirm_discard_all(self) -> bool:
        """Vor dem Beenden alle geänderten Tabs nacheinander abfragen."""
        self._save_active_tab_state()
        for idx in range(len(self.tabs)):
            if self.tabs[idx].dirty:
                if idx != self.active_tab:
                    self._load_tab_state(idx)
                if not self.confirm_discard():
                    return False
                self._save_active_tab_state()
        return True

    def save_session_tabs(self):
        """Offene gespeicherte Dateipfade sichern (oder leeren, wenn restore_session Aus)."""
        if not self.settings.get("restore_session", False):
            self.settings["session_tabs"] = []
            self.settings["session_active_tab"] = 0
            return
        self._save_active_tab_state()
        paths = []
        active = 0
        for idx, doc in enumerate(self.tabs):
            if doc.path:
                if idx == self.active_tab:
                    active = len(paths)
                paths.append(doc.path)
        self.settings["session_tabs"] = paths
        self.settings["session_active_tab"] = active

    def restore_session_tabs(self) -> bool:
        """Gespeicherte Sitzung beim Start wiederherstellen (fehlende Dateien überspringen)."""
        if not self.settings.get("restore_session", False):
            return False
        stored = [p for p in self.settings.get("session_tabs", []) if isinstance(p, str) and Path(p).is_file()]
        if not stored:
            return False
        seen = set()
        unique = []
        for p in stored:
            key = _norm_path(p)
            if key not in seen:
                seen.add(key)
                unique.append(p)
        loaded_count = 0
        for i, p in enumerate(unique):
            if i > 0:
                self._save_active_tab_state()
                self.tabs.append(self._make_empty_tab())
                self._load_tab_state(len(self.tabs) - 1)
            if self.open_path(p, ask=False):
                loaded_count += 1
        if not loaded_count:
            return False
        target = int(self.settings.get("session_active_tab", 0))
        if 0 <= target < len(self.tabs):
            self.switch_tab(target)
        else:
            self.refresh_tab_bar()
        return True
