# -*- coding: utf-8 -*-
"""
edit_actions.py – Bearbeiten-Funktionen: Rückgängig, Einrückung, Kommentar
umschalten (Strg+/), Zeile duplizieren (Strg+D), Gehe zu Zeile (Strg+G),
Sprung zur passenden Klammer (Strg+M), Klammern prüfen, JSON formatieren, Zoom.

Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, text, editor, settings, lang, apply_font(), on_cursor_moved(), statusbar
Die reine Textlogik (ohne GUI) liegt in edit_tools.py und brackets.py.
Schnittstelle: alle öffentlichen Methoden werden von menus.py / app.py
(Tastenkürzel) aufgerufen und geben bei Tastenereignissen "break" zurück.
"""

import tkinter as tk
from tkinter import messagebox, simpledialog

from . import brackets, edit_tools
from .i18n import tr
from .languages import LANGUAGES
from .textindex import LineIndex

# Nach diesen Zeilenenden wird die nächste Zeile eine Stufe weiter eingerückt.
# Fließtext-Formate: gar nicht (sonst rückt „Hinweis:“ ungewollt ein).
INDENT_AFTER = {"python": (":", "{", "[", "("), "yaml": (":",), "plain": (), "markdown": (),
                "log": (), "csv": (), "ini": (), "toml": (), "reg": (), "batch": ()}


class EditActions:
    def undo(self, event=None):
        try:
            self.text.edit_undo()
        except tk.TclError:
            pass
        return "break"

    def redo(self, event=None):
        try:
            self.text.edit_redo()
        except tk.TclError:
            pass
        return "break"

    def _indent_unit(self) -> str:
        width = int(self.settings["tab_width"])
        return " " * width if self.settings["tabs_to_spaces"] else "\t"

    def _selected_lines(self):
        """(erste, letzte) Zeilennummer der Auswahl bzw. der Cursorzeile."""
        if self.text.tag_ranges("sel"):
            first = int(self.text.index("sel.first").split(".")[0])
            last_idx = self.text.index("sel.last")
            last = int(last_idx.split(".")[0])
            if last_idx.endswith(".0") and last > first:
                last -= 1  # Auswahl endet am Zeilenanfang -> diese Zeile nicht
            return first, last
        line = int(self.text.index("insert").split(".")[0])
        return line, line

    def _replace_lines(self, first, last, new_lines, keep_selection=True):
        """Zeilen first..last durch new_lines ersetzen – als EIN Rückgängig-Schritt."""
        with self.editor.undo_block():
            self.text.delete(f"{first}.0", f"{last}.0 lineend")
            self.text.insert(f"{first}.0", "\n".join(new_lines))
        if keep_selection:
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", f"{first}.0", f"{first + len(new_lines) - 1}.0 lineend")

    def _lines(self, first, last):
        return self.text.get(f"{first}.0", f"{last}.0 lineend").split("\n")

    # ----------------------------------------------------------- Tasten
    def on_return(self, event=None):
        """Auto-Einrückung: Einrückung der Zeile übernehmen (nach „:“ / „{“ mehr)."""
        if self.read_only:
            return "break"
        if self.comp_popup_open():   # Vorschlags-Fenster: Enter übernimmt (2.4.0)
            self._completion_accept_index(self.comp_popup.selected_index())
            return "break"
        line = self.text.get("insert linestart", "insert")
        openers = INDENT_AFTER.get(self.lang, ("{", "[", "("))
        with self.editor.undo_block():
            if self.text.tag_ranges("sel"):
                self.text.delete("sel.first", "sel.last")
                line = self.text.get("insert linestart", "insert")
            self.text.insert("insert", "\n" + edit_tools.next_indent(
                line, self._indent_unit(), openers))
        self.text.see("insert")
        return "break"

    def on_tab(self, event=None):
        if self.read_only:
            return "break"
        if self.comp_popup_open():   # Vorschlags-Fenster: Tab übernimmt (2.4.0)
            self._completion_accept_index(self.comp_popup.selected_index())
            return "break"
        if self.text.tag_ranges("sel"):
            first, last = self._selected_lines()
            if first != last or self.text.get("sel.first", "sel.last").count("\n"):
                self._replace_lines(first, last, edit_tools.indent_lines(
                    self._lines(first, last), self._indent_unit()))
                return "break"
        self.text.insert("insert", self._indent_unit())
        return "break"

    def on_shift_tab(self, event=None):
        if self.read_only:
            return "break"
        first, last = self._selected_lines()
        self._replace_lines(first, last, edit_tools.dedent_lines(
            self._lines(first, last), int(self.settings["tab_width"])),
            keep_selection=bool(self.text.tag_ranges("sel")))
        return "break"

    def toggle_comment(self, event=None):
        if self.read_only:
            return "break"
        lang = LANGUAGES.get(self.lang, {})
        line_c, block_c = lang.get("line_comment"), lang.get("block_comment")
        if not line_c and not block_c:
            self.statusbar.set_format(tr("Für diese Dateiart gibt es keine Kommentarzeichen."))
            return "break"
        first, last = self._selected_lines()
        new = edit_tools.toggle_comment(self._lines(first, last), line_c, None if line_c else block_c)
        self._replace_lines(first, last, new, keep_selection=first != last)
        return "break"

    def duplicate_line(self, event=None):
        if self.read_only:
            return "break"
        first, last = self._selected_lines()
        block = self.text.get(f"{first}.0", f"{last}.0 lineend")
        with self.editor.undo_block():
            self.text.insert(f"{last}.0 lineend", "\n" + block)
        return "break"

    # ---------------------------------------------------------- Springen
    def goto_line(self, event=None):
        total = int(self.text.index("end-1c").split(".")[0])
        value = simpledialog.askstring(
            tr("Gehe zu Zeile"),
            tr("Zeile (1–{total}), optional mit Spalte, z. B. 120:5", total=total),
            parent=self.root)
        target = edit_tools.parse_goto(value) if value else None
        if value and not target:
            messagebox.showwarning(tr("Gehe zu Zeile"),
                                   tr("Bitte eine Zahl eingeben, z. B. 120 oder 120:5."))
        if target:
            line = min(max(target[0], 1), total)
            self.text.mark_set("insert", f"{line}.{max(target[1] - 1, 0)}")
            self.text.see("insert")
            self.text.focus_set()
            self.on_cursor_moved()
        return "break"

    def jump_to_match(self, event=None):
        """Strg+M: zur passenden Klammer bzw. zum passenden HTML/XML-Tag springen."""
        chunk, idx, cur = self._text_window()
        spans = brackets.ignored_spans(chunk, self.lang)
        pos = brackets.bracket_near(chunk, cur)
        target = None
        if pos is not None:
            target = brackets.find_partner(chunk, pos, spans)  # Cursor AUF die Klammer
        else:
            pair = brackets.find_tag_partner(chunk, cur, spans)
            target = pair[1][0] + 1 if pair else None
        if target is None:
            self.statusbar.set_format(tr("Kein passendes Gegenstück gefunden."))
        else:
            self.text.mark_set("insert", idx.to_index(target))
            self.text.see("insert")
            self.on_cursor_moved()
        return "break"

    def check_brackets(self):
        content = self.text.get("1.0", "end-1c")
        spans = brackets.ignored_spans(content, self.lang)
        bad = brackets.find_unmatched(content, spans)
        if not bad:
            messagebox.showinfo(tr("Klammern prüfen"),
                                tr("Alle Klammern (), [], {} passen zusammen."))
            return
        idx = LineIndex(content, 1, self.editor.astral_units)
        first = idx.to_index(bad[0])
        self.text.tag_remove("bad_bracket", "1.0", "end")
        for p in bad[:5000]:
            self.text.tag_add("bad_bracket", idx.to_index(p), idx.to_index(p + 1))
        self.text.mark_set("insert", first)
        self.text.see(first)
        self.on_cursor_moved()
        messagebox.showwarning(
            tr("Klammern prüfen"),
            tr("{n} Klammer(n) ohne Gegenstück. Die erste steht in Zeile {line} (rot markiert).",
               n=len(bad), line=first.split(".")[0]))

    # ------------------------------------------------------------- Extras
    def zoom(self, step: int):
        if step == 0:
            size = 11
        else:
            size = int(self.settings["font_size"]) + step
        self.settings["font_size"] = max(6, min(48, size))
        self.apply_font()
        return "break"
