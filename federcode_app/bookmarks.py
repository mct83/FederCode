# -*- coding: utf-8 -*-
"""
bookmarks.py – Lesezeichen im Text (Strg+F2, F2, Umschalt+F2) (2.6.0).

Zweck:     Verwaltet Zeilen-Lesezeichen über Tk-Marks (wandern beim Einfügen/Löschen
           von Zeilen automatisch mit), hebt markierte Zeilen im Editor hervor und
           liefert die Zeilennummern für die Marker in der Zeilennummern-Spalte.
Schnittstelle:
    BookmarkManager(text_widget, on_change=None)
        .lines() -> list[int] / .toggle_line(line=None) -> bool
        .next_line(cur) -> int | None / .prev_line(cur) -> int | None
        .jump_next() -> bool / .jump_prev() -> bool
        .clear() / .set_lines(lines) / .refresh_tags()
    BookmarkActions (Mixin für FederCodeApp):
        _init_bookmarks(), toggle_bookmark(), next_bookmark(),
        prev_bookmark(), clear_bookmarks(), bookmark_lines()
Benutzt von: app.py, editor_widget.py, tab_actions.py, menus.py.
"""

import tkinter as tk

from .i18n import tr

BOOKMARK_TAG = "bookmark"


class BookmarkManager:
    """Verwaltet Lesezeichen für ein tk.Text-Widget über benannte Tk-Marks."""

    def __init__(self, text: tk.Text, on_change=None):
        self.text = text
        self.on_change = on_change or (lambda: None)
        self._marks: set[str] = set()
        self._seq = 0

    def _max_line(self) -> int:
        return max(1, int(self.text.index("end-1c").split(".")[0]))

    def _resolve_marks(self) -> dict[int, str]:
        """Liefert {zeile: mark_name} und bereinigt doppelte/ungültige Marks."""
        by_line: dict[int, str] = {}
        stale: list[str] = []
        existing = set(self.text.mark_names())
        for name in sorted(self._marks):
            if name not in existing:
                stale.append(name)
                continue
            try:
                line = int(self.text.index(name).split(".")[0])
            except tk.TclError:
                stale.append(name)
                continue
            if line in by_line:
                stale.append(name)
            else:
                by_line[line] = name
        for name in stale:
            self._marks.discard(name)
            if name in existing:
                self.text.mark_unset(name)
        return by_line

    def lines(self) -> list[int]:
        """Alle aktiven Lesezeichen-Zeilen (1-basiert, aufsteigend sortiert)."""
        return sorted(self._resolve_marks())

    def toggle_line(self, line: int | None = None) -> bool:
        """Schaltet das Lesezeichen in Zeile line (Standard: Cursor-Zeile) um.
        Gibt True zurück, wenn gesetzt, sonst False."""
        if line is None:
            line = int(self.text.index("insert").split(".")[0])
        line = max(1, min(line, self._max_line()))
        by_line = self._resolve_marks()
        if line in by_line:
            name = by_line[line]
            self._marks.discard(name)
            self.text.mark_unset(name)
            added = False
        else:
            self._seq += 1
            name = f"bm_{self._seq}"
            self.text.mark_set(name, f"{line}.0")
            self.text.mark_gravity(name, "left")
            self._marks.add(name)
            added = True
        self.refresh_tags()
        self.on_change()
        return added

    def next_line(self, current_line: int) -> int | None:
        """Nächste Lesezeichen-Zeile nach current_line (mit Wrap-around zum ersten)."""
        all_lines = self.lines()
        if not all_lines:
            return None
        for ln in all_lines:
            if ln > current_line:
                return ln
        return all_lines[0]

    def prev_line(self, current_line: int) -> int | None:
        """Vorherige Lesezeichen-Zeile vor current_line (mit Wrap-around zum letzten)."""
        all_lines = self.lines()
        if not all_lines:
            return None
        for ln in reversed(all_lines):
            if ln < current_line:
                return ln
        return all_lines[-1]

    def _jump_to(self, target: int | None) -> bool:
        if target is None:
            return False
        self.text.mark_set("insert", f"{target}.0")
        self.text.see(f"{target}.0")
        self.text.focus_set()
        return True

    def jump_next(self) -> bool:
        cur = int(self.text.index("insert").split(".")[0])
        return self._jump_to(self.next_line(cur))

    def jump_prev(self) -> bool:
        cur = int(self.text.index("insert").split(".")[0])
        return self._jump_to(self.prev_line(cur))

    def clear(self):
        """Alle Lesezeichen im aktuellen Dokument entfernen."""
        existing = set(self.text.mark_names())
        for name in list(self._marks):
            if name in existing:
                self.text.mark_unset(name)
        self._marks.clear()
        self.text.tag_remove(BOOKMARK_TAG, "1.0", "end")
        self.on_change()

    def set_lines(self, lines) -> None:
        """Lesezeichen-Liste für das aktuelle Dokument neu setzen (z. B. beim Tab-Wechsel)."""
        existing = set(self.text.mark_names())
        for name in list(self._marks):
            if name in existing:
                self.text.mark_unset(name)
        self._marks.clear()
        max_ln = self._max_line()
        for ln in sorted({int(x) for x in lines if 1 <= int(x) <= max_ln}):
            self._seq += 1
            name = f"bm_{self._seq}"
            self.text.mark_set(name, f"{ln}.0")
            self.text.mark_gravity(name, "left")
            self._marks.add(name)
        self.refresh_tags()
        self.on_change()

    def refresh_tags(self):
        """Aktualisiert die Zeilen-Markierung aller Lesezeichen im Editor."""
        self.text.tag_remove(BOOKMARK_TAG, "1.0", "end")
        for ln in self.lines():
            self.text.tag_add(BOOKMARK_TAG, f"{ln}.0", f"{ln}.0+1l")


class BookmarkActions:
    """Mixin für FederCodeApp: Tastenkürzel, Menübefehle und Statusmeldungen."""

    def _init_bookmarks(self):
        self.bookmarks = BookmarkManager(self.text, on_change=self.editor.schedule_gutter)
        self.editor.set_bookmark_provider(self.bookmark_lines)

    def bookmark_lines(self) -> set[int]:
        return set(self.bookmarks.lines()) if hasattr(self, "bookmarks") else set()

    def toggle_bookmark(self, event=None):
        added = self.bookmarks.toggle_line()
        line = int(self.text.index("insert").split(".")[0])
        msg = (tr("Lesezeichen gesetzt (Zeile {line})", line=line) if added
               else tr("Lesezeichen entfernt (Zeile {line})", line=line))
        self.statusbar.show_message(msg)
        return "break"

    def next_bookmark(self, event=None):
        if self.bookmarks.jump_next():
            self.on_cursor_moved()
        else:
            self.statusbar.show_message(tr("Keine Lesezeichen gesetzt"))
        return "break"

    def prev_bookmark(self, event=None):
        if self.bookmarks.jump_prev():
            self.on_cursor_moved()
        else:
            self.statusbar.show_message(tr("Keine Lesezeichen gesetzt"))
        return "break"

    def clear_bookmarks(self, event=None):
        self.bookmarks.clear()
        self.statusbar.show_message(tr("Alle Lesezeichen entfernt"))
        return "break"
