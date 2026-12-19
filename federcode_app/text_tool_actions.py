# -*- coding: utf-8 -*-
"""
text_tool_actions.py – Editor-Anbindung der Text-Werkzeuge im Extras-Menü (2.6.0).

Zweck:     Wendet die Transformationen aus text_tools.py auf die aktuelle Auswahl
           (oder ohne Auswahl auf das gesamte Dokument) an – mit Schreibschutz-Prüfung,
           1-Schritt-Undo (undo_block) und klaren Statusmeldungen.
Schnittstelle:
    TextToolActions (Mixin für FederCodeApp):
        text_upper() / text_lower() / text_title()
        text_remove_blank_lines() / text_sort_asc() / text_sort_desc()
        text_remove_duplicates()
        text_base64_encode() / text_base64_decode()
        text_url_encode() / text_url_decode()
Benutzt von: app.py, menus.py.
"""

from tkinter import messagebox

from . import text_tools
from .i18n import tr


class TextToolActions:
    def _apply_text_transform(self, fn, done_label: str) -> bool:
        """Transformiert Auswahl oder Ganztext mit Undo-Block und Read-Only-Prüfung."""
        if self.read_only:
            self.statusbar.show_message(tr("Schreibgeschützt – Text nicht geändert"))
            return False
        sel = self.text.tag_ranges("sel")
        if sel:
            start, end = self.text.index("sel.first"), self.text.index("sel.last")
        else:
            start, end = "1.0", "end-1c"
        original = self.text.get(start, end)
        try:
            result = fn(original)
        except ValueError as exc:
            messagebox.showwarning(
                tr("Text-Werkzeuge"),
                tr("Umwandlung fehlgeschlagen:\n{err}", err=str(exc)),
                parent=self.root,
            )
            return False
        if result == original:
            self.statusbar.show_message(tr("Keine Änderung nötig"))
            return True
        with self.editor.undo_block():
            self.text.delete(start, end)
            self.text.insert(start, result)
        if sel:
            new_end = self.text.index(f"{start}+{len(result)}c")
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", start, new_end)
            self.text.mark_set("insert", new_end)
        self.statusbar.show_message(done_label)
        return True

    def text_upper(self):
        return self._apply_text_transform(text_tools.to_upper, tr("In GROSSBUCHSTABEN umgewandelt"))

    def text_lower(self):
        return self._apply_text_transform(text_tools.to_lower, tr("In kleinbuchstaben umgewandelt"))

    def text_title(self):
        return self._apply_text_transform(text_tools.to_title, tr("In Titel-Schreibweise umgewandelt"))

    def text_remove_blank_lines(self):
        return self._apply_text_transform(text_tools.remove_blank_lines, tr("Leerzeilen entfernt"))

    def text_sort_asc(self):
        return self._apply_text_transform(text_tools.sort_lines_asc, tr("Zeilen sortiert (A → Z)"))

    def text_sort_desc(self):
        return self._apply_text_transform(text_tools.sort_lines_desc, tr("Zeilen sortiert (Z → A)"))

    def text_remove_duplicates(self):
        return self._apply_text_transform(text_tools.remove_duplicate_lines, tr("Doppelte Zeilen entfernt"))

    def text_base64_encode(self):
        return self._apply_text_transform(text_tools.base64_encode, tr("Als Base64 kodiert"))

    def text_base64_decode(self):
        return self._apply_text_transform(text_tools.base64_decode, tr("Aus Base64 dekodiert"))

    def text_url_encode(self):
        return self._apply_text_transform(text_tools.url_encode, tr("URL-kodiert"))

    def text_url_decode(self):
        return self._apply_text_transform(text_tools.url_decode, tr("URL-dekodiert"))
