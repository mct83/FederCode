# -*- coding: utf-8 -*-
"""
help_window.py – Hilfe-Fenster (F1) und Änderungsprotokoll-Fenster.

Beide Fenster sind derselbe Aufbau: links die Liste der Abschnitte (bzw. Versionen), rechts der
scrollbare Text, oben ein Suchfeld (Enter = nächster Treffer, Umschalt+Enter = vorheriger,
Esc = Fenster schließen). Die Texte kommen aus help_de.py / help_en.py (nach eingestellter
Sprache) und changelog_data.py; der Abschnitt „Tastenkürzel“ wird aus dialogs.SHORTCUTS erzeugt.
Auf dem Mac werden „Strg+“/„Umschalt+“ (bzw. Ctrl/Shift) im Text zu ⌘/⇧.

Schnittstelle:
    open_help(app)         – Hilfe zeigen (ein schon offenes Fenster wird nach vorn geholt)
    open_changelog(app)    – Änderungsprotokoll zeigen
    help_sections(lang, mac) -> [(id, titel, text)]   (ohne GUI testbar)
    find_matches(text, query) -> [(start, ende)]      Suche ohne GUI (ohne Groß/klein)
Erwartet in app: root, c (Farben), _aux_windows (Liste offener Fenster).
"""

import tkinter as tk
from tkinter import font as tkfont

from . import VERSION
from .changelog_data import changelog_text
from .dialogs import shortcut_rows
from .help_de import HELP as HELP_DE
from .help_en import HELP as HELP_EN
from .i18n import get_language, tr
from .platform_keys import IS_MAC, mac_symbols
from .window_utils import style_toplevel


def help_sections(lang: str, mac: bool = IS_MAC):
    """[(id, Titel, Text)] in der Sprache lang; „shortcuts“ aus der Kürzelliste gebaut."""
    sections = []
    for sec_id, title, body in (HELP_EN if lang == "en" else HELP_DE):
        if sec_id == "shortcuts":
            body = "\n".join(f"{k}\t{v}" for k, v in shortcut_rows(mac))
        elif mac:
            body = mac_symbols(body)
        sections.append((sec_id, title, body))
    return sections


def find_matches(text: str, query: str):
    """Alle Fundstellen (ohne Beachtung von Groß/Klein) als (start, ende)-Zeichenpositionen."""
    if not query:
        return []
    low, q, out, pos = text.lower(), query.lower(), [], 0
    while True:
        i = low.find(q, pos)
        if i < 0:
            return out
        out.append((i, i + len(q)))
        pos = i + len(q)


class InfoWindow(tk.Toplevel):
    """Fenster mit Abschnittsliste, Text und Suche. kind: "help" oder "changelog"."""

    def __init__(self, app, kind, title, sections):
        super().__init__(app.root)
        self.withdraw()
        self.app, self.kind, self.sections = app, kind, sections
        self.matches, self.current = [], -1
        c = app.c
        self.title(title)
        self.resizable(True, True)
        sw = max(640, int(self.winfo_screenwidth()))
        sh = max(480, int(self.winfo_screenheight()))
        w = min(1120, int(sw * 0.90))
        h = min(820, int(sh * 0.90))
        self.minsize(min(720, w), min(500, h))
        self.configure(bg=c["bg"])
        self._build(c)
        self._fill()
        self.protocol("WM_DELETE_WINDOW", self.close)
        for seq in ("<Escape>",):
            self.bind(seq, lambda e: self.close())
        self.bind("<Control-f>", lambda e: self._focus_search())
        self.bind("<Command-f>", lambda e: self._focus_search())
        self.bind("<F3>", lambda e: self.next_match())
        self.bind("<Shift-F3>", lambda e: self.next_match(True))
        self.listbox.selection_set(0)
        style_toplevel(self, app=app, width=w, height=h, focus_widget=self.entry)

    # ------------------------------------------------------------ Aufbau
    def _build(self, c):
        bar = tk.Frame(self, bg=c["panel_bg"], padx=8, pady=6)
        bar.pack(side="top", fill="x")
        tk.Label(bar, text=tr("Suchen:"), bg=c["panel_bg"], fg=c["panel_fg"]).pack(side="left")
        self.var_q = tk.StringVar()
        self.entry = tk.Entry(bar, textvariable=self.var_q, width=30, bg=c["bg"], fg=c["fg"],
                              insertbackground=c["cursor"])
        self.entry.pack(side="left", padx=6)
        self.var_q.trace_add("write", lambda *a: self._search())
        self.entry.bind("<Return>", lambda e: self.next_match())
        self.entry.bind("<Shift-Return>", lambda e: self.next_match(True))
        for sym, back in (("▲", True), ("▼", False)):
            tk.Button(bar, text=sym, padx=6, command=lambda b=back: self.next_match(b)).pack(
                side="left", padx=1)
        self.lbl_count = tk.Label(bar, text="", bg=c["panel_bg"], fg=c["panel_fg"], anchor="w")
        self.lbl_count.pack(side="left", padx=8)
        body = tk.PanedWindow(self, orient="horizontal", sashwidth=5, bd=0, bg=c["border"])
        body.pack(fill="both", expand=True)
        self.listbox = tk.Listbox(body, exportselection=False, activestyle="none", width=26,
                                  bg=c["panel_bg"], fg=c["panel_fg"], bd=0, highlightthickness=0,
                                  selectbackground=c["select_bg"], selectforeground=c["select_fg"])
        right = tk.Frame(body, bg=c["bg"])
        body.add(self.listbox, minsize=140)
        body.add(right, minsize=300)
        base = tkfont.nametofont("TkDefaultFont").copy()
        base.configure(size=11 if IS_MAC else 10)
        self.f_head = base.copy()
        self.f_head.configure(size=base.cget("size") + 3, weight="bold")
        self.text = tk.Text(right, wrap="word", font=base, bg=c["bg"], fg=c["fg"], bd=0,
                            padx=16, pady=10, highlightthickness=0, spacing3=3, cursor="arrow",
                            selectbackground=c["select_bg"], selectforeground=c["select_fg"],
                            tabs=("7.8c",), insertwidth=0)
        bar_y = tk.Scrollbar(right, command=self.text.yview)
        self.text.configure(yscrollcommand=bar_y.set)
        bar_y.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self.text.tag_configure("h", font=self.f_head, foreground=c["syn_heading"],
                                spacing1=14, spacing3=6)
        self.text.tag_configure("hit", background=c["found_bg"])
        self.text.tag_configure("cur", background=c["select_bg"], foreground=c["select_fg"])
        self.text.tag_raise("cur")
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

    def _fill(self):
        self.marks = []
        for _id, title, body in self.sections:
            self.listbox.insert("end", title)
            self.marks.append(self.text.index("end-1c"))
            self.text.insert("end", title + "\n", "h")
            self.text.insert("end", body + "\n\n")
        self.text.configure(state="disabled")

    # ------------------------------------------------------------ Verhalten
    def _on_select(self, event=None):
        sel = self.listbox.curselection()
        if sel:
            self.text.yview(self.marks[sel[0]])

    def _focus_search(self):
        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def _search(self):
        t = self.text
        t.tag_remove("hit", "1.0", "end")
        t.tag_remove("cur", "1.0", "end")
        self.matches, self.current = [], -1
        query = self.var_q.get()
        if not query:
            self.lbl_count.configure(text="")
            return
        start = "1.0"
        while True:
            pos = t.search(query, start, "end", nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(query)}c"
            t.tag_add("hit", pos, end)
            self.matches.append((pos, end))
            start = end
        if self.matches:
            self.next_match()
        else:
            self.lbl_count.configure(text=tr("Kein Treffer"))

    def next_match(self, backwards=False):
        if not self.matches:
            return
        step = -1 if backwards else 1
        self.current = (self.current + step) % len(self.matches)
        a, b = self.matches[self.current]
        self.text.tag_remove("cur", "1.0", "end")
        self.text.tag_add("cur", a, b)
        self.text.see(a)
        self.lbl_count.configure(text=f"{self.current + 1} / {len(self.matches)}")
        self._sync_list(a)

    def _sync_list(self, index):
        """Abschnitt in der Liste markieren, in dem der Treffer liegt."""
        row = 0
        for i, mark in enumerate(self.marks):
            if self.text.compare(mark, "<=", index):
                row = i
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(row)

    def close(self):
        if self in self.app._aux_windows:
            self.app._aux_windows.remove(self)
        self.destroy()


def _open(app, kind, title, sections):
    for win in app._aux_windows:
        if getattr(win, "kind", None) == kind:
            win.deiconify()
            win.lift()
            win.focus_force()
            return win
    win = InfoWindow(app, kind, title, sections)
    app._aux_windows.append(win)
    return win


def open_help(app):
    lang = get_language()
    sections = help_sections(lang)
    return _open(app, "help", tr("FederCode – Hilfe"), sections)


def open_changelog(app):
    sections = [(v, v, text) for v, text in changelog_text(get_language())]
    title = tr("FederCode – Änderungsprotokoll (Version {version})", version=VERSION)
    return _open(app, "changelog", title, sections)
