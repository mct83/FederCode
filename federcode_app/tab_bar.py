# -*- coding: utf-8 -*-
"""
tab_bar.py – Ein- und ausschaltbare Tab-Leiste und Dokument-Zustand (2.5.0).

Zweck:     Hält das leichtgewichtige Datenmodell TabDoc (Zustand eines offenen Tabs)
           und zeichnet die horizontale Tab-Leiste über dem Editor (Dark-/Light-Mode,
           aktiver Tab hervorgehoben, „×“-Schließen, Mittelklick, „+“-Button).
Schnittstelle:
    TabDoc(...)                                – Zustand eines Tabs (Pfad, Text, …)
    TabBar(master, on_select, on_close, on_new)
        .set_tabs(docs, active_index)          – Tabs neu zeichnen
        .apply_theme(colors)                   – Farben aktualisieren
        .retranslate()                         – Texte nach Sprachwechsel aktualisieren
Benutzt von: tab_actions.py, app.py.
"""

from dataclasses import dataclass, field
from pathlib import Path
import tkinter as tk

from .i18n import tr


@dataclass
class TabDoc:
    """Dokumentzustand eines einzelnen Tabs (wird beim Tab-Wechsel getauscht)."""
    path: str | None = None
    text: str = ""
    dirty: bool = False
    lang: str = "plain"
    manual_lang: str | None = None
    encoding: str = "utf-8"
    newline: str = "CRLF"
    cursor: str = "1.0"
    scroll_y: float = 0.0
    read_only: bool = False
    disk_stamp: tuple | None = None
    version: int = 0
    bookmarks: list[int] = field(default_factory=list)


class TabBar(tk.Frame):
    """Kompakte horizontale Tab-Leiste über dem Editor."""

    def __init__(self, master, on_select, on_close, on_new):
        super().__init__(master, bd=0, highlightthickness=0)
        self._on_select = on_select
        self._on_close = on_close
        self._on_new = on_new
        self._docs: list[TabDoc] = []
        self._active = 0
        self._colors: dict | None = None

        self._strip = tk.Frame(self, bd=0, highlightthickness=0)
        self._strip.pack(side="left", fill="x", expand=True)
        self._btn_new = tk.Button(
            self, text=" + ", bd=0, relief="flat", padx=6, pady=2,
            cursor="hand2", command=self._on_new, highlightthickness=0,
        )
        self._btn_new.pack(side="right", padx=(2, 4), pady=2)
        self._sep = tk.Frame(self, height=1, bd=0, highlightthickness=0)
        self._sep.pack(side="bottom", fill="x")

    def set_tabs(self, docs: list[TabDoc], active_index: int):
        """Tab-Buttons passend zu docs und active_index neu aufbauen."""
        self._docs = list(docs)
        self._active = active_index
        self._rebuild()

    def apply_theme(self, colors: dict):
        """Farben für Dark- und Light-Mode übernehmen."""
        self._colors = colors
        self.configure(bg=colors["panel_bg"])
        self._strip.configure(bg=colors["panel_bg"])
        self._sep.configure(bg=colors["border"])
        self._btn_new.configure(
            bg=colors["panel_bg"], fg=colors["panel_fg"],
            activebackground=colors["border"], activeforeground=colors["fg"],
        )
        self._rebuild()

    def retranslate(self):
        """Beschriftungen nach Live-Sprachwechsel neu zeichnen."""
        self._rebuild()

    def _label_for(self, doc: TabDoc) -> str:
        name = Path(doc.path).name if doc.path else tr("Unbenannt")
        return f"*{name}" if doc.dirty else name

    def _rebuild(self):
        for child in self._strip.winfo_children():
            child.destroy()
        c = self._colors
        bar_bg = c["panel_bg"] if c else "#252526"
        act_bg = c["bg"] if c else "#1e1e1e"
        act_fg = c["fg"] if c else "#d4d4d4"
        inact_fg = c["panel_fg"] if c else "#d4d4d4"
        accent = c["active_border"] if c else "#3aa0f0"
        border = c["border"] if c else "#4a4a4a"

        for idx, doc in enumerate(self._docs):
            is_act = idx == self._active
            bg = act_bg if is_act else bar_bg
            fg = act_fg if is_act else inact_fg
            outer = tk.Frame(self._strip, bg=accent if is_act else border,
                             bd=0, highlightthickness=0)
            outer.pack(side="left", padx=(2, 0), pady=(2, 0))
            inner = tk.Frame(outer, bg=bg, bd=0, highlightthickness=0)
            inner.pack(fill="both", expand=True, padx=1, pady=(2 if is_act else 1, 0))

            lbl = tk.Label(inner, text=self._label_for(doc), bg=bg, fg=fg,
                           padx=8, pady=2, cursor="hand2")
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda _e, i=idx: self._on_select(i))
            lbl.bind("<Button-2>", lambda _e, i=idx: self._on_close(i))
            inner.bind("<Button-2>", lambda _e, i=idx: self._on_close(i))

            close = tk.Label(inner, text="×", bg=bg, fg=fg, padx=5, pady=2, cursor="hand2")
            close.pack(side="left")
            close.bind("<Button-1>", lambda _e, i=idx: self._on_close(i))
            close.bind("<Button-2>", lambda _e, i=idx: self._on_close(i))
