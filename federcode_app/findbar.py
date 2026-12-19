# -*- coding: utf-8 -*-
"""
findbar.py – Suchleiste (Strg+F) mit Ersetzen (Strg+H).

So funktioniert Ersetzen (Fehler aus 1.4.1 behoben):
  * Weitersuchen (F3 / Enter) MARKIERT den Treffer (Auswahl).
  * „Ersetzen“ ersetzt GENAU die markierte Stelle, wenn sie zum Suchtext passt,
    und markiert danach den nächsten Treffer. Ist nichts Passendes markiert,
    wird zuerst nur der nächste Treffer markiert (man sieht, was ersetzt wird).
  * „Alle ersetzen“ ist EIN Rückgängig-Schritt (Strg+Z holt alles zurück).
Optionen: Aa (Groß/Klein), Wort (nur ganze Wörter), Regex, Auswahl (nur im
markierten Bereich ersetzen). Die Suchlogik selbst steht in search.py.

Schnittstelle:
    FindBar(master, app)   – app braucht: text, editor (astral_units), c, root,
                             read_only, on_cursor_moved()
        .show(replace=False) / .hide() / .find(backwards=False)
        .replace_current() / .replace_all() / .apply_theme(farben)
"""

import bisect
import tkinter as tk

from . import search
from .i18n import N_, tr
from .textindex import LineIndex

MAX_MARKED = 20_000  # mehr Treffer werden gezählt, aber nicht alle eingefärbt


class FindBar(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.text = app.text
        self.visible = False
        self._job = None
        self.var_find = tk.StringVar()
        self.var_repl = tk.StringVar()
        self.var_case = tk.BooleanVar(value=False)
        self.var_word = tk.BooleanVar(value=False)
        self.var_regex = tk.BooleanVar(value=False)
        self.var_insel = tk.BooleanVar(value=False)

        self._texts = []   # (Widget, deutscher Text) für retranslate()
        self._label(N_("Suchen:")).pack(side="left", padx=(8, 4))
        self.e_find = tk.Entry(self, textvariable=self.var_find, width=18)
        self.e_find.pack(side="left")
        self._label(N_("Ersetzen:")).pack(side="left", padx=(10, 4))
        self.e_repl = tk.Entry(self, textvariable=self.var_repl, width=14)
        self.e_repl.pack(side="left")
        for text, var in ((N_("Aa"), self.var_case), (N_("Wort"), self.var_word),
                          (N_("Regex"), self.var_regex), (N_("Auswahl"), self.var_insel)):
            w = tk.Checkbutton(self, text=tr(text), variable=var, command=self.schedule_mark)
            w.pack(side="left", padx=(6, 0))
            self._texts.append((w, text))
        self.info = tk.Label(self, text="", width=11, anchor="w")
        self.info.pack(side="left", padx=6)
        for text, cmd in ((N_("▲"), lambda: self.find(True)), (N_("▼ Weiter (F3)"), self.find),
                          (N_("Ersetzen"), self.replace_current),
                          (N_("Alle ersetzen"), self.replace_all), (N_("✕"), self.hide)):
            w = tk.Button(self, text=tr(text), command=cmd, padx=6)
            w.pack(side="left", padx=2)
            self._texts.append((w, text))

        self.e_find.bind("<Return>", lambda e: self.find())
        self.e_find.bind("<Shift-Return>", lambda e: self.find(True))
        self.e_find.bind("<KeyRelease>", lambda e: self.schedule_mark())
        self.e_repl.bind("<Return>", lambda e: self.replace_current())
        for w in (self.e_find, self.e_repl):
            w.bind("<Escape>", lambda e: self.hide())

    def _label(self, text):
        w = tk.Label(self, text=tr(text))
        self._texts.append((w, text))
        return w

    def retranslate(self):
        """Nach Sprachwechsel alle Beschriftungen neu setzen."""
        for widget, text in self._texts:
            widget.configure(text=tr(text))
        self.info.configure(text="")

    # ------------------------------------------------------------ Anzeige
    def show(self, replace=False):
        if not self.visible:
            self.pack(side="top", fill="x", before=self.app.editor)
            self.visible = True
        if self.text.tag_ranges("sel"):
            sel = self.text.get("sel.first", "sel.last")
            if sel and "\n" not in sel and len(sel) < 200:
                self.var_find.set(sel)
        target = self.e_repl if replace else self.e_find
        target.focus_set()
        target.select_range(0, "end")
        self.schedule_mark(0)

    def hide(self):
        if self.visible:
            self.pack_forget()
            self.visible = False
        self.text.tag_remove("found", "1.0", "end")
        self.text.focus_set()

    def apply_theme(self, c):
        self.configure(bg=c["panel_bg"])
        for w in self.winfo_children():
            cls = w.winfo_class()
            opts = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
            if cls == "Checkbutton":
                opts.update(selectcolor=c["panel_bg"], activebackground=c["panel_bg"])
            elif cls == "Button":
                opts.update(activebackground=c["border"], activeforeground=c["panel_fg"])
            elif cls == "Entry":
                opts = {"bg": c["bg"], "fg": c["fg"], "insertbackground": c["cursor"]}
            w.configure(**opts)
        self._fg = c["panel_fg"]

    def _message(self, text, error=False):
        self.info.configure(text=text, fg="#e05252" if error else getattr(self, "_fg", "black"))

    # -------------------------------------------------------------- Logik
    def _search_options(self):
        return search.SearchOptions(case=self.var_case.get(), whole_word=self.var_word.get(),
                                    regex=self.var_regex.get())

    def _pattern(self):
        try:
            return search.build_pattern(self.var_find.get(), self._search_options())
        except search.SearchError as e:
            self._message(str(e) if self.var_find.get() else "", error=True)
            return None

    def _content(self):
        content = self.text.get("1.0", "end-1c")
        return content, LineIndex(content, 1, self.app.editor.astral_units)

    def _pos(self, idx, tk_index):
        line, col = (int(x) for x in self.text.index(tk_index).split("."))
        return idx.to_pos(line, col)

    def schedule_mark(self, delay=150):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(delay, self.mark_all)

    def mark_all(self):
        """Alle Treffer hinterlegen + Anzahl anzeigen."""
        self._job = None
        self.text.tag_remove("found", "1.0", "end")
        if not self.visible or not self.var_find.get():
            self._message("")
            return
        pattern = self._pattern()
        if pattern is None:
            return
        content, idx = self._content()
        hits = search.find_all(content, pattern)
        shown = hits
        if len(hits) > MAX_MARKED:  # zu viele: nur die rund um den sichtbaren Bereich
            top = self._pos(idx, "@0,0")
            i = bisect.bisect_left(hits, (top, 0))
            lo = max(0, i - MAX_MARKED // 2)
            shown = hits[lo:lo + MAX_MARKED]
        ranges = []
        for s, e in shown:
            ranges.extend((idx.to_index(s), idx.to_index(e)))
        for i in range(0, len(ranges), 3000):
            self.text.tag_add("found", *ranges[i:i + 3000])
        self.text.tag_raise("found")
        self.text.tag_raise("sel")
        self._message(tr("{n} Treffer", n=len(hits)) if hits else tr("Kein Treffer"))

    def find(self, backwards=False):
        pattern = self._pattern()
        if pattern is None:
            return None
        content, idx = self._content()
        start = "sel.first" if backwards and self.text.tag_ranges("sel") else "insert"
        hit = search.find_next(content, pattern, self._pos(idx, start), backwards)
        if not hit:
            self._message(tr("Kein Treffer"))
            return None
        a, b = idx.to_index(hit[0]), idx.to_index(hit[1])
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", a, b)
        self.text.mark_set("insert", b)
        self.text.see(a)
        self.app.on_cursor_moved()
        return hit

    def replace_current(self):
        if self.app.read_only:
            return
        pattern = self._pattern()
        if pattern is None:
            return
        content, idx = self._content()
        m = None
        if self.text.tag_ranges("sel"):
            s, e = self._pos(idx, "sel.first"), self._pos(idx, "sel.last")
            m = search.match_at(content, pattern, s, e)
        if m is None:  # erst den Treffer zeigen, beim nächsten Klick ersetzen
            if self.find():
                self._message(tr("Treffer markiert"))
            return
        try:
            new = search.expand(m, self.var_repl.get(), self._search_options())
        except search.SearchError as err:
            self._message(str(err), error=True)
            return
        a, b = idx.to_index(m.start()), idx.to_index(m.end())
        with self.app.editor.undo_block():
            self.text.delete(a, b)
            self.text.mark_set("insert", a)
            self.text.insert("insert", new)  # Cursor steht danach HINTER dem neuen Text
        self.text.tag_remove("sel", "1.0", "end")
        self.find()
        self.schedule_mark(0)

    def replace_all(self):
        if self.app.read_only:
            return
        pattern = self._pattern()
        if pattern is None:
            return
        content, idx = self._content()
        start, end = 0, len(content)
        if self.var_insel.get() and self.text.tag_ranges("sel"):
            start, end = self._pos(idx, "sel.first"), self._pos(idx, "sel.last")
        try:
            new_text, count, hits = search.replace_all(
                content, pattern, self.var_repl.get(), self._search_options(), start, end)
        except search.SearchError as err:
            self._message(str(err), error=True)
            return
        if not count:
            self._message(tr("Kein Treffer"))
            return
        self._apply_replacements(new_text, hits, idx)
        self._message(tr("{n} ersetzt", n=count))
        self.schedule_mark(0)

    def _apply_replacements(self, new_text, hits, idx):
        """Alle Änderungen als EIN Rückgängig-Schritt einspielen."""
        t = self.text
        with self.app.editor.undo_block():
            if len(hits) <= 3000:
                for s, e, new in reversed(hits):  # von hinten: Positionen bleiben gültig
                    a, b = idx.to_index(s), idx.to_index(e)
                    t.delete(a, b)
                    t.insert(a, new)
            else:  # sehr viele Treffer: ganzen Text auf einmal tauschen (schneller)
                view, ins = t.yview()[0], t.index("insert")
                t.delete("1.0", "end")
                t.insert("1.0", new_text)
                t.mark_set("insert", ins)
                t.yview_moveto(view)
