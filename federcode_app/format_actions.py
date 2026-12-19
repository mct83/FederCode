# -*- coding: utf-8 -*-
"""
format_actions.py – Editor-Anbindung für JSON- und XML-Werkzeuge (2.5.0).

Zweck:     Verbindet format_tools.py mit dem Editor: respektiert Schreibschutz,
           setzt Undo-Grenzen (ein Strg+Z macht alles rückgängig) und springt bei
           Syntaxfehlern direkt auf Zeile und Spalte der Fehlerstelle.
Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, editor, text, read_only, statusbar, on_cursor_moved()
Schnittstelle:
    format_json(event=None), minify_json(), validate_json()
    format_xml(event=None),  minify_xml(),  validate_xml()
Benutzt von: app.py, menus.py.
"""

from tkinter import messagebox

from . import format_tools
from .i18n import tr


class FormatActions:
    def _apply_formatted_text(self, new_text: str):
        """Text vollständig ersetzen (mit Undo-Block, ein Strg+Z genügt)."""
        self.text.edit_separator()
        with self.editor.undo_block():
            self.text.delete("1.0", "end")
            self.text.insert("1.0", new_text)

    def _show_format_error(self, title: str, res: format_tools.FormatResult):
        """Cursor auf Fehlerzeile/-spalte setzen und verständliche Meldung zeigen."""
        if res.line is not None:
            col0 = max(0, (res.col or 1) - 1)
            idx = f"{res.line}.{col0}"
            self.text.mark_set("insert", idx)
            self.text.see("insert")
            self.on_cursor_moved()
            msg = tr("Zeile {line}, Spalte {col}: {msg}",
                     line=res.line, col=res.col or 1, msg=res.message)
        else:
            msg = res.message
        messagebox.showerror(title, msg, parent=self.root)

    # --------------------------------------------------------------- JSON
    def format_json(self, event=None):
        if self.read_only:
            return "break"
        res = format_tools.format_json(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges JSON"), res)
            return "break"
        self._apply_formatted_text(res.text)
        self.statusbar.set_format(tr("JSON formatiert"))
        return "break"

    def minify_json(self):
        if self.read_only:
            return
        res = format_tools.minify_json(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges JSON"), res)
            return
        self._apply_formatted_text(res.text)
        self.statusbar.set_format(tr("JSON minifiziert"))

    def validate_json(self):
        res = format_tools.validate_json(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges JSON"), res)
            return
        self.statusbar.set_format(tr("JSON ist gültig."))
        messagebox.showinfo(tr("JSON prüfen"), tr("JSON ist gültig."), parent=self.root)

    # --------------------------------------------------------------- XML
    def format_xml(self, event=None):
        if self.read_only:
            return "break"
        res = format_tools.format_xml(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges XML"), res)
            return "break"
        self._apply_formatted_text(res.text)
        self.statusbar.set_format(tr("XML formatiert"))
        return "break"

    def minify_xml(self):
        if self.read_only:
            return
        res = format_tools.minify_xml(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges XML"), res)
            return
        self._apply_formatted_text(res.text)
        self.statusbar.set_format(tr("XML minifiziert"))

    def validate_xml(self):
        res = format_tools.validate_xml(self.text.get("1.0", "end-1c"))
        if not res.ok:
            self._show_format_error(tr("Ungültiges XML"), res)
            return
        self.statusbar.set_format(tr("XML ist gültig."))
        messagebox.showinfo(tr("XML prüfen"), tr("XML ist gültig."), parent=self.root)
