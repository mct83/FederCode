# -*- coding: utf-8 -*-
"""
text_stats.py – Wort- & Textstatistik (Logik + kompakter Dialog) (2.6.0).

Zweck:     Berechnet Wörter, Zeichen (mit/ohne Leerzeichen), Zeilen, nicht-leere Zeilen,
           Absätze und geschätzte Lesezeit (~200 Wörter/Min.) für Gesamttext und Auswahl
           und zeigt sie auf Klick auf die Statusleiste im aktuellen Theme an.
Schnittstelle:
    compute_text_stats(text) -> dict
    format_reading_time(seconds) -> str
    show_text_stats(app) -> tk.Toplevel
Benutzt von: app.py, statusbar.py, menus.py, tests/test_text_tools.py.
"""

import tkinter as tk

from .window_utils import focus_after_map, style_toplevel
from .i18n import tr

WORDS_PER_MINUTE = 200


def compute_text_stats(text: str) -> dict:
    """Berechnet alle Kennzahlen für einen Text (ohne GUI, 100 % stdlib)."""
    if not text:
        return {
            "words": 0, "chars_with_spaces": 0, "chars_without_spaces": 0,
            "lines": 0, "non_empty_lines": 0, "paragraphs": 0, "reading_seconds": 0,
        }
    words = len(text.split())
    chars_with = len(text)
    chars_without = sum(1 for ch in text if not ch.isspace())
    lines = text.count("\n") + 1
    split_lines = text.splitlines()
    non_empty = sum(1 for ln in split_lines if ln.strip())
    paragraphs = 0
    in_para = False
    for ln in split_lines:
        if ln.strip():
            if not in_para:
                paragraphs += 1
                in_para = True
        else:
            in_para = False
    reading_seconds = round(words / WORDS_PER_MINUTE * 60) if words else 0
    return {
        "words": words,
        "chars_with_spaces": chars_with,
        "chars_without_spaces": chars_without,
        "lines": lines,
        "non_empty_lines": non_empty,
        "paragraphs": paragraphs,
        "reading_seconds": reading_seconds,
    }


def format_reading_time(seconds: int) -> str:
    """Formatiert die geschätzte Lesezeit kompakt (DE/EN)."""
    if seconds <= 0:
        return tr("0 Sek.")
    if seconds < 60:
        return tr("{s} Sek.", s=seconds)
    mins, secs = divmod(seconds, 60)
    if secs == 0:
        return tr("{m} Min.", m=mins)
    return tr("{m} Min. {s} Sek.", m=mins, s=secs)


def show_text_stats(app) -> tk.Toplevel:
    """Öffnet den Textstatistik-Dialog im aktuellen Theme (Dokument + optionale Auswahl)."""
    c = app.c
    full_text = app.text.get("1.0", "end-1c")
    full = compute_text_stats(full_text)
    has_sel = bool(app.text.tag_ranges("sel"))
    sel = compute_text_stats(app.text.get("sel.first", "sel.last")) if has_sel else None

    win = tk.Toplevel(app.root)
    win.title(tr("Wort- & Textstatistik"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(False, False)

    frame = tk.Frame(win, bg=c["panel_bg"], padx=16, pady=12)
    frame.pack(fill="both", expand=True)

    hdr = {"bg": c["panel_bg"], "fg": c["active_border"], "font": ("Segoe UI", 9, "bold")}
    lbl = {"bg": c["panel_bg"], "fg": c["panel_fg"], "font": ("Segoe UI", 9)}
    val = {"bg": c["panel_bg"], "fg": c["fg"], "font": ("Segoe UI", 9, "bold")}

    tk.Label(frame, text=tr("Kennzahl"), anchor="w", **hdr).grid(row=0, column=0, sticky="w", padx=(0, 18), pady=(0, 6))
    tk.Label(frame, text=tr("Dokument"), anchor="e", **hdr).grid(row=0, column=1, sticky="e", padx=(0, 12), pady=(0, 6))
    if sel is not None:
        tk.Label(frame, text=tr("Auswahl"), anchor="e", **hdr).grid(row=0, column=2, sticky="e", pady=(0, 6))

    rows = (
        (tr("Wörter"), "words"),
        (tr("Zeichen (mit Leerzeichen)"), "chars_with_spaces"),
        (tr("Zeichen (ohne Leerzeichen)"), "chars_without_spaces"),
        (tr("Zeilen"), "lines"),
        (tr("Nicht-leere Zeilen"), "non_empty_lines"),
        (tr("Absätze"), "paragraphs"),
    )
    for idx, (title, key) in enumerate(rows, 1):
        tk.Label(frame, text=title, anchor="w", **lbl).grid(row=idx, column=0, sticky="w", padx=(0, 18), pady=2)
        tk.Label(frame, text=str(full[key]), anchor="e", **val).grid(row=idx, column=1, sticky="e", padx=(0, 12), pady=2)
        if sel is not None:
            tk.Label(frame, text=str(sel[key]), anchor="e", **val).grid(row=idx, column=2, sticky="e", pady=2)

    r_row = len(rows) + 1
    tk.Label(frame, text=tr("Lesezeit (~200 Wörter/Min.)"), anchor="w", **lbl).grid(
        row=r_row, column=0, sticky="w", padx=(0, 18), pady=(6, 2))
    tk.Label(frame, text=format_reading_time(full["reading_seconds"]), anchor="e", **val).grid(
        row=r_row, column=1, sticky="e", padx=(0, 12), pady=(6, 2))
    if sel is not None:
        tk.Label(frame, text=format_reading_time(sel["reading_seconds"]), anchor="e", **val).grid(
            row=r_row, column=2, sticky="e", pady=(6, 2))

    btn = tk.Button(
        frame, text=tr("Schließen"), width=12, command=win.destroy,
        bg=c["bg"], fg=c["fg"], activebackground=c["border"], activeforeground=c["fg"],
        highlightthickness=0,
    )
    btn.grid(row=r_row + 1, column=0, columnspan=3 if sel is not None else 2, pady=(12, 0))
    win.bind("<Escape>", lambda e: win.destroy())
    win.bind("<Return>", lambda e: win.destroy())
    win.grab_set()
    style_toplevel(win, app=app, focus_widget=btn)
    return win
