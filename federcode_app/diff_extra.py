# -*- coding: utf-8 -*-
"""
diff_extra.py – Diff-Erweiterung: Offene Tabs & Zwischenablage vergleichen (3.3.0).

Zweck:     Baut direkt auf DiffSource (diff_open.py) und DiffWindow (diff_window.py)
           auf und ergänzt zwei fehlende Vergleichswege:
           1) Zwei offene Tabs vergleichen (inkl. Live-Aktualisieren per F5)
           2) Aktuelles Dokument gegen Zwischenablage vergleichen
Schnittstelle:
    TabDiffSource(DiffSource), ClipboardDiffSource(DiffSource)
    source_from_tab(app, tab_index) -> TabDiffSource
    source_from_clipboard(app, text=None) -> ClipboardDiffSource
    compare_tabs(app, left_idx=None, right_idx=None) -> DiffWindow | tk.Toplevel | None
    compare_with_clipboard(app, clipboard_text=None) -> DiffWindow | None
Benutzt von: v33_wiring.py, tests/test_v33_features.py.
"""

from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from .diff_open import DiffSource, source_from_editor
from .i18n import tr
from .settings_tabs import style_btn, style_opt


def _tab_label(app, idx: int) -> str:
    doc = app.tabs[idx]
    name = Path(doc.path).name if doc.path else tr("Neu")
    return f"Tab {idx + 1}: {name}"


@dataclass
class TabDiffSource(DiffSource):
    tab_index: int = 0

    def reload(self, app):
        if not (0 <= self.tab_index < len(app.tabs)):
            return
        if self.tab_index == app.active_tab:
            self.text = app.text.get("1.0", "end-1c")
            self.newline = app.newline
            self.encoding = app.encoding
            self.path = app.path
        else:
            doc = app.tabs[self.tab_index]
            self.text = doc.text
            self.newline = doc.newline
            self.encoding = doc.encoding
            self.path = doc.path


@dataclass
class ClipboardDiffSource(DiffSource):
    def reload(self, app):
        try:
            self.text = app.root.clipboard_get()
        except tk.TclError:
            pass


def source_from_tab(app, tab_index: int) -> TabDiffSource:
    app._save_active_tab_state()
    doc = app.tabs[tab_index]
    return TabDiffSource(
        label=_tab_label(app, tab_index),
        path=doc.path,
        text=doc.text,
        newline=doc.newline,
        encoding=doc.encoding,
        from_editor=(tab_index == app.active_tab),
        tab_index=tab_index,
    )


def source_from_clipboard(app, text: str | None = None) -> ClipboardDiffSource:
    if text is None:
        text = app.root.clipboard_get()
    return ClipboardDiffSource(
        label=tr("Zwischenablage"),
        path=None,
        text=text,
        newline=app.newline,
        encoding="utf-8",
        from_editor=False,
    )


def compare_with_clipboard(app, clipboard_text: str | None = None):
    """Vergleicht das aktuelle Dokument direkt mit dem Inhalt der Zwischenablage."""
    if clipboard_text is None:
        try:
            clipboard_text = app.root.clipboard_get()
        except tk.TclError:
            messagebox.showinfo(
                tr("Mit Zwischenablage vergleichen"),
                tr("Die Zwischenablage enthält keinen Text."),
                parent=app.root,
            )
            return None
    from .diff_window import DiffWindow
    left = source_from_editor(app)
    right = source_from_clipboard(app, clipboard_text)
    return DiffWindow(app, left, right)


def compare_tabs(app, left_idx: int | None = None, right_idx: int | None = None):
    """Vergleicht zwei offene Tabs (bei direkter Übergabe ohne Dialog)."""
    app._save_active_tab_state()
    if len(app.tabs) < 2:
        messagebox.showinfo(
            tr("Offene Tabs vergleichen"),
            tr("Für den Tab-Vergleich müssen mindestens zwei Tabs geöffnet sein."),
            parent=app.root,
        )
        return None
    from .diff_window import DiffWindow
    if left_idx is not None and right_idx is not None:
        return DiffWindow(app, source_from_tab(app, left_idx), source_from_tab(app, right_idx))

    c = app.c
    labels = [_tab_label(app, i) for i in range(len(app.tabs))]
    default_left = app.active_tab
    default_right = 1 if default_left == 0 else 0

    win = tk.Toplevel(app.root)
    win.title(tr("Offene Tabs vergleichen"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(False, False)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    v_left = tk.StringVar(value=labels[default_left])
    v_right = tk.StringVar(value=labels[default_right])

    body = tk.Frame(win, bg=c["panel_bg"], padx=14, pady=12)
    body.pack(fill="both", expand=True)
    tk.Label(body, text=tr("Linker Tab (A):"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=4)
    om_l = tk.OptionMenu(body, v_left, *labels)
    style_opt(om_l, c)
    om_l.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=4)

    tk.Label(body, text=tr("Rechter Tab (B):"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=4)
    om_r = tk.OptionMenu(body, v_right, *labels)
    style_opt(om_r, c)
    om_r.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=4)
    body.columnconfigure(1, weight=1)

    def _open():
        li = labels.index(v_left.get())
        ri = labels.index(v_right.get())
        win.destroy()
        DiffWindow(app, source_from_tab(app, li), source_from_tab(app, ri))

    bar = tk.Frame(win, bg=c["panel_bg"], padx=14, pady=8)
    bar.pack(fill="x")
    b_ok = tk.Button(bar, text=tr("Vergleichen"), width=12, command=_open)
    b_can = tk.Button(bar, text=tr("Abbrechen"), width=12, command=win.destroy)
    style_btn(b_ok, c)
    style_btn(b_can, c)
    b_can.pack(side="right", padx=(6, 0))
    b_ok.pack(side="right")

    win.bind("<Return>", lambda e: _open())
    win.bind("<Escape>", lambda e: win.destroy())
    return win
