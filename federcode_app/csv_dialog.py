# -*- coding: utf-8 -*-
"""
csv_dialog.py – Dialog für den CSV-/Tabellen-Helfer (3.3.0).

Zweck:     Bietet eine schlanke Oberfläche für CSV-/TSV-Daten im Editor oder in der
           Markierung: als Markdown-Tabelle formatieren, nach Spalte sortieren und
           Summen/Durchschnitte/Min/Max anzeigen oder einfügen.
Schnittstelle:
    open_csv_helper(app) -> tk.Toplevel
Benutzt von: v33_wiring.py.
"""

import tkinter as tk
from tkinter import messagebox

from .csv_tools import (
    column_stats, format_stats_report, parse_table, sort_table, to_markdown_table,
)
from .i18n import tr
from .settings_tabs import style_btn, style_opt


def _get_target(app) -> tuple[str, str | None, str | None]:
    try:
        a, b = app.text.index("sel.first"), app.text.index("sel.last")
        return app.text.get(a, b), a, b
    except tk.TclError:
        return app.text.get("1.0", "end-1c"), None, None


def _replace_target(app, new_text: str, a: str | None, b: str | None):
    if app.read_only:
        return
    app.text.edit_separator()
    if a and b:
        app.text.delete(a, b)
        app.text.insert(a, new_text)
    else:
        app.text.delete("1.0", "end")
        app.text.insert("1.0", new_text)
    app.text.edit_separator()


def open_csv_helper(app) -> tk.Toplevel:
    """Öffnet den CSV-/Tabellen-Helfer-Dialog."""
    c = app.c
    src, _sel_a, _sel_b = _get_target(app)
    delim, rows = parse_table(src)
    col_names = [
        f"{i + 1}: {(rows[0][i].strip() or tr('Spalte {n}', n=i + 1))}"
        for i in range(len(rows[0]))
    ] if rows else [tr("Spalte {n}", n=1)]

    win = tk.Toplevel(app.root)
    win.title(tr("CSV-/Tabellen-Helfer"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("540x420")
    win.minsize(440, 340)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {
        "bg": c["panel_bg"], "fg": c["panel_fg"],
        "activebackground": c["panel_bg"], "activeforeground": c["fg"],
        "selectcolor": c["bg"],
    }
    delim_label = {"\t": "TAB", ";": ";", ",": ","}.get(delim, delim)
    info = tr("Erkanntes Trennzeichen: {d}  ·  Zeilen: {r}  ·  Spalten: {c}",
              d=delim_label, r=len(rows), c=len(rows[0]) if rows else 0)
    tk.Label(win, text=info, anchor="w", **lbl_kw).pack(fill="x", padx=12, pady=(10, 6))

    opt_f = tk.Frame(win, bg=c["panel_bg"])
    opt_f.pack(fill="x", padx=12, pady=4)
    tk.Label(opt_f, text=tr("Sortier-Spalte:"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=3)
    v_col = tk.StringVar(value=col_names[0])
    om = tk.OptionMenu(opt_f, v_col, *col_names)
    style_opt(om, c)
    om.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=3)
    opt_f.columnconfigure(1, weight=1)

    v_header = tk.BooleanVar(value=True)
    v_num = tk.BooleanVar(value=False)
    v_desc = tk.BooleanVar(value=False)
    chk_row = tk.Frame(win, bg=c["panel_bg"])
    chk_row.pack(fill="x", padx=12, pady=2)
    tk.Checkbutton(chk_row, text=tr("Erste Zeile ist Kopfzeile"), variable=v_header, **chk_kw).pack(side="left", padx=(0, 10))
    tk.Checkbutton(chk_row, text=tr("Numerisch"), variable=v_num, **chk_kw).pack(side="left", padx=(0, 10))
    tk.Checkbutton(chk_row, text=tr("Absteigend"), variable=v_desc, **chk_kw).pack(side="left")

    out = tk.Text(
        win, height=9, bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font,
    )
    out.pack(fill="both", expand=True, padx=12, pady=(8, 6))

    def _current_text():
        return _get_target(app)

    def _show_stats():
        cur, _, _ = _current_text()
        report = format_stats_report(column_stats(cur, has_header=v_header.get()))
        out.delete("1.0", "end")
        out.insert("1.0", report)

    def _do_markdown():
        cur, a, b = _current_text()
        md = to_markdown_table(cur)
        if not md:
            messagebox.showinfo(tr("CSV-/Tabellen-Helfer"), tr("Keine CSV-/TSV-Daten gefunden."), parent=win)
            return
        _replace_target(app, md, a, b)
        app.statusbar.show_message(tr("Als Markdown-Tabelle formatiert"))
        win.destroy()

    def _do_sort():
        cur, a, b = _current_text()
        idx = col_names.index(v_col.get()) if v_col.get() in col_names else 0
        sorted_txt = sort_table(
            cur, col_index=idx, numeric=v_num.get(),
            descending=v_desc.get(), has_header=v_header.get(),
        )
        if not sorted_txt:
            messagebox.showinfo(tr("CSV-/Tabellen-Helfer"), tr("Keine CSV-/TSV-Daten gefunden."), parent=win)
            return
        _replace_target(app, sorted_txt, a, b)
        app.statusbar.show_message(tr("Tabelle sortiert"))
        win.destroy()

    def _insert_stats():
        txt = out.get("1.0", "end-1c").strip()
        if not txt or app.read_only:
            return
        app.text.edit_separator()
        app.text.insert("insert", "\n" + txt + "\n")
        app.text.edit_separator()
        app.statusbar.show_message(tr("Spaltenstatistik eingefügt"))

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    for text, cmd in (
        (tr("Als Markdown-Tabelle"), _do_markdown),
        (tr("Spalte sortieren"), _do_sort),
        (tr("Statistik berechnen"), _show_stats),
        (tr("Statistik einfügen"), _insert_stats),
    ):
        b = tk.Button(bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    b_close = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b_close, c)
    b_close.pack(side="right")

    _show_stats()
    win.bind("<Escape>", lambda e: win.destroy())
    return win
