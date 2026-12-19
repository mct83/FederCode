# -*- coding: utf-8 -*-
"""
clipboard_actions.py – Ausschneiden, Kopieren, Einfügen und das Kontextmenü (Rechtsklick).

Warum eigene Handler statt der Tk-Standards: Sie fangen Fehler ab und melden sie in der
Statusleiste (Zwischenablage ohne Text, belegt von einem anderen Programm …), respektieren
den Schreibschutz, normalisieren Zeilenenden (CRLF und CR aus der Windows-Zwischenablage → LF)
und machen „Auswahl ersetzen + Einfügen“ zu EINEM Rückgängig-Schritt.

Mixin für FederCodeApp (app.py). Schnittstelle (alle geben "break" zurück):
    on_paste(event=None) / on_copy(event=None) / on_cut(event=None) / on_select_all(event=None)
    show_context_menu(event)           Rechtsklick-Menü (Rechtschreib-Vorschläge, Ausschneiden,
                                       Kopieren, Einfügen, Alles markieren)
    bind_clipboard()                   Bindungen im Textfeld setzen (<<Paste>> usw.)
    normalize_clipboard_text(text)     reine Funktion (ohne Fenster) für Tests
Benutzt in app: text, editor.undo_block, read_only, statusbar, root.
"""

import tkinter as tk

from .i18n import tr
from .platform_keys import IS_MAC, key_seq


def normalize_clipboard_text(text: str) -> str:
    """Zeilenenden vereinheitlichen; Windows-Zwischenablage liefert \\r\\n (und manchmal ein
    angehängtes NUL-Zeichen)."""
    return text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")


class ClipboardActions:
    def bind_clipboard(self):
        t = self.text
        t.bind("<<Paste>>", self.on_paste)
        t.bind("<<Copy>>", self.on_copy)
        t.bind("<<Cut>>", self.on_cut)
        t.bind("<<SelectAll>>", self.on_select_all)
        for seq in ("<Control-a>", "<Control-A>"):   # Linux/X11: Tk-Standard wäre „Zeilenanfang“
            t.bind(key_seq(seq), self.on_select_all)
        for seq in (("<Button-2>", "<Control-Button-1>") if IS_MAC else ("<Button-3>",)):
            t.bind(seq, self.show_context_menu)

    def _clip_message(self, text: str):
        self.statusbar.show_message(text)

    def _selection(self):
        try:
            return self.text.get("sel.first", "sel.last")
        except tk.TclError:
            return ""

    def on_select_all(self, event=None):
        self.text.tag_add("sel", "1.0", "end-1c")
        return "break"

    def on_copy(self, event=None):
        sel = self._selection()
        if not sel:
            return "break"
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(sel)
        except tk.TclError as err:
            self._clip_message(tr("Kopieren nicht möglich: {err}", err=err))
        return "break"

    def on_cut(self, event=None):
        sel = self._selection()
        if not sel:
            return "break"
        self.on_copy()
        if self.read_only:
            return "break"
        try:
            with self.editor.undo_block():
                self.text.delete("sel.first", "sel.last")
        except tk.TclError:
            pass
        return "break"

    def on_paste(self, event=None):
        if self.read_only:
            self._clip_message(tr("Schreibgeschützt – Einfügen nicht möglich."))
            return "break"
        try:
            raw = self.root.clipboard_get()
        except tk.TclError:   # leer oder kein Text (Bild, Dateien …)
            self._clip_message(tr("Die Zwischenablage enthält keinen Text."))
            return "break"
        text = normalize_clipboard_text(raw)
        if not text:
            return "break"
        try:
            with self.editor.undo_block():
                if self.text.tag_ranges("sel"):    # Auswahl ersetzen, Einfügestelle = Anfang
                    self.text.mark_set("insert", "sel.first")
                    self.text.delete("sel.first", "sel.last")
                self.text.insert("insert", text)
            self.text.see("insert")
        except tk.TclError as err:
            self._clip_message(tr("Einfügen nicht möglich: {err}", err=err))
        self.on_cursor_moved()
        return "break"

    def show_context_menu(self, event):
        t = self.text
        t.focus_set()
        has_sel = bool(t.tag_ranges("sel"))
        menu = tk.Menu(t, tearoff=0)
        try:
            index = t.index(f"@{int(event.x)},{int(event.y)}")
        except (tk.TclError, TypeError, ValueError, AttributeError):
            index = "insert"
        self.add_spell_menu_items(menu, index)   # Rechtschreib-Vorschläge oben
        state = "normal" if has_sel else "disabled"
        edit = "disabled" if self.read_only else "normal"
        menu.add_command(label=tr("Ausschneiden"), state=edit if has_sel else "disabled",
                         command=self.on_cut)
        menu.add_command(label=tr("Kopieren"), state=state, command=self.on_copy)
        menu.add_command(label=tr("Einfügen"), state=edit, command=self.on_paste)
        menu.add_separator()
        menu.add_command(label=tr("Alles markieren"),
                         command=self.on_select_all)
        if hasattr(self, "add_v3_context_items"):
            self.add_v3_context_items(menu, index, has_sel)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"
