# -*- coding: utf-8 -*-
"""
regex_tester.py – Regex-Tester & Live-Matcher für das aktuelle Dokument (3.3.0).

Zweck:     Testet reguläre Ausdrücke direkt am offenen Editor-Text, hebt alle Treffer
           live per Tag hervor, listet Treffer mit Zeile/Spalte auf, zeigt eine
           Ersetzungsvorschau (re.sub) und wendet Ersetzungen in einem sauberen
           Undo-Block an. Beim Schließen werden alle Hervorhebungen entfernt.
Schnittstelle:
    REGEX_TAG
    compile_regex(pattern, ignorecase=False, multiline=False, dotall=False) -> re.Pattern
    find_regex_matches(text, pattern, ...) -> list[tuple[int, int, int, int, str]]
    preview_regex_replace(text, pattern, repl, ...) -> tuple[str, int]
    open_regex_tester(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, tests/test_v33_features.py.
"""

import re
import tkinter as tk
from tkinter import messagebox

from .window_utils import focus_after_map, style_toplevel
from .i18n import tr
from .settings_tabs import style_btn

REGEX_TAG = "fc_regex_match"


def compile_regex(
    pattern: str,
    ignorecase: bool = False,
    multiline: bool = False,
    dotall: bool = False,
) -> re.Pattern:
    flags = 0
    if ignorecase:
        flags |= re.IGNORECASE
    if multiline:
        flags |= re.MULTILINE
    if dotall:
        flags |= re.DOTALL
    return re.compile(pattern, flags)


def _offset_to_line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset - last_nl - 1
    return line, col


def find_regex_matches(
    text: str,
    pattern: str,
    ignorecase: bool = False,
    multiline: bool = False,
    dotall: bool = False,
    limit: int = 2000,
) -> list[tuple[int, int, int, int, str]]:
    """Liefert (line, col, start, end, match_text) für alle Treffer."""
    if not pattern:
        return []
    rx = compile_regex(pattern, ignorecase, multiline, dotall)
    out = []
    for m in rx.finditer(text):
        line, col = _offset_to_line_col(text, m.start())
        out.append((line, col, m.start(), m.end(), m.group(0)))
        if len(out) >= limit:
            break
    return out


def preview_regex_replace(
    text: str,
    pattern: str,
    repl: str,
    ignorecase: bool = False,
    multiline: bool = False,
    dotall: bool = False,
) -> tuple[str, int]:
    """Führt re.subn aus und liefert (neuer_text, anzahl_ersetzungen)."""
    if not pattern:
        return text, 0
    rx = compile_regex(pattern, ignorecase, multiline, dotall)
    return rx.subn(repl, text)


def open_regex_tester(app) -> tk.Toplevel:
    """Öffnet den interaktiven Regex-Tester & Live-Matcher."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Regex-Tester & Live-Matcher"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("600x470")
    win.minsize(480, 380)

    app.text.tag_configure(
        REGEX_TAG,
        background=c.get("match_bg", c["select_bg"]),
        foreground=c.get("match_fg", c["select_fg"]),
    )

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {
        "bg": c["panel_bg"], "fg": c["panel_fg"],
        "activebackground": c["panel_bg"], "activeforeground": c["fg"],
        "selectcolor": c["bg"],
    }
    ent_kw = {
        "bg": c["bg"], "fg": c["fg"], "insertbackground": c["cursor"],
        "relief": "flat", "highlightthickness": 1, "highlightbackground": c["border"],
        "font": app.editor_font,
    }

    top = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    top.pack(fill="x")
    tk.Label(top, text=tr("Regex-Muster:"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=3)
    v_pat = tk.StringVar()
    e_pat = tk.Entry(top, textvariable=v_pat, **ent_kw)
    e_pat.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=3)

    tk.Label(top, text=tr("Ersetzen durch:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=3)
    v_rep = tk.StringVar()
    tk.Entry(top, textvariable=v_rep, **ent_kw).grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=3)
    top.columnconfigure(1, weight=1)

    v_ic = tk.BooleanVar(value=False)
    v_ml = tk.BooleanVar(value=True)
    v_ds = tk.BooleanVar(value=False)
    flags_row = tk.Frame(win, bg=c["panel_bg"], padx=12)
    flags_row.pack(fill="x")
    for txt, var in (("IGNORECASE", v_ic), ("MULTILINE", v_ml), ("DOTALL", v_ds)):
        tk.Checkbutton(flags_row, text=txt, variable=var, **chk_kw).pack(side="left", padx=(0, 10))

    v_status = tk.StringVar(value=tr("Muster eingeben, um Treffer live hervorzuheben."))
    tk.Label(win, textvariable=v_status, anchor="w", **lbl_kw).pack(fill="x", padx=12, pady=(4, 4))

    lb = tk.Listbox(
        win, height=8, bg=c["bg"], fg=c["fg"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], relief="flat", highlightthickness=1,
        highlightbackground=c["border"], font=app.editor_font,
    )
    lb.pack(fill="both", expand=True, padx=12, pady=(0, 6))

    prev_box = tk.Text(
        win, height=5, bg=c["bg"], fg=c["fg"], relief="flat",
        highlightthickness=1, highlightbackground=c["border"], font=app.editor_font,
    )
    prev_box.pack(fill="x", padx=12, pady=(0, 6))

    matches_ref: list[tuple[int, int, int, int, str]] = []

    def _clear_tags():
        try:
            app.text.tag_remove(REGEX_TAG, "1.0", "end")
        except tk.TclError:
            pass

    def _update(*_):
        _clear_tags()
        lb.delete(0, "end")
        matches_ref.clear()
        pat = v_pat.get()
        if not pat:
            v_status.set(tr("Muster eingeben, um Treffer live hervorzuheben."))
            return
        doc = app.text.get("1.0", "end-1c")
        try:
            found = find_regex_matches(doc, pat, v_ic.get(), v_ml.get(), v_ds.get())
        except re.error as exc:
            v_status.set(tr("Regex-Fehler: {err}", err=str(exc)))
            return
        matches_ref.extend(found)
        for ln, col, st, en, txt in found:
            end_ln, end_col = _offset_to_line_col(doc, en)
            if en > st:
                app.text.tag_add(REGEX_TAG, f"{ln}.{col}", f"{end_ln}.{end_col}")
            snippet = txt.replace("\n", "\\n")[:60]
            lb.insert("end", f"Z.{ln}:{col + 1}  {snippet}")
        v_status.set(tr("{n} Treffer gefunden", n=len(found)))

    def _jump(_event=None):
        sel = lb.curselection()
        if not sel or sel[0] >= len(matches_ref):
            return
        ln, col, _, _, _ = matches_ref[sel[0]]
        app.text.mark_set("insert", f"{ln}.{col}")
        app.text.see(f"{ln}.{col}")

    def _preview():
        pat = v_pat.get()
        if not pat:
            return
        doc = app.text.get("1.0", "end-1c")
        try:
            replaced, count = preview_regex_replace(
                doc, pat, v_rep.get(), v_ic.get(), v_ml.get(), v_ds.get()
            )
        except re.error as exc:
            messagebox.showerror(tr("Regex-Tester & Live-Matcher"), str(exc), parent=win)
            return
        prev_box.delete("1.0", "end")
        prev_box.insert("1.0", replaced[:4000])
        v_status.set(tr("Vorschau: {n} Ersetzungen", n=count))

    def _apply():
        pat = v_pat.get()
        if not pat or app.read_only:
            return
        try:
            a, b = app.text.index("sel.first"), app.text.index("sel.last")
            src = app.text.get(a, b)
        except tk.TclError:
            a, b = None, None
            src = app.text.get("1.0", "end-1c")
        try:
            replaced, count = preview_regex_replace(
                src, pat, v_rep.get(), v_ic.get(), v_ml.get(), v_ds.get()
            )
        except re.error as exc:
            messagebox.showerror(tr("Regex-Tester & Live-Matcher"), str(exc), parent=win)
            return
        if count == 0:
            v_status.set(tr("Keine Treffer zum Ersetzen."))
            return
        app.text.edit_separator()
        if a and b:
            app.text.delete(a, b)
            app.text.insert(a, replaced)
        else:
            app.text.delete("1.0", "end")
            app.text.insert("1.0", replaced)
        app.text.edit_separator()
        _update()
        v_status.set(tr("{n} Ersetzungen angewendet.", n=count))

    def _close():
        _clear_tags()
        win.destroy()

    for var in (v_pat, v_ic, v_ml, v_ds):
        var.trace_add("write", _update)
    lb.bind("<<ListboxSelect>>", _jump)
    lb.bind("<Double-Button-1>", _jump)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    for txt, fn in ((tr("Ersetzung prüfen"), _preview), (tr("Ersetzen anwenden"), _apply)):
        b = tk.Button(bar, text=txt, command=fn)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    b_cl = tk.Button(bar, text=tr("Schließen"), command=_close)
    style_btn(b_cl, c)
    b_cl.pack(side="right")

    win.protocol("WM_DELETE_WINDOW", _close)
    win.bind("<Escape>", lambda e: _close())
    style_toplevel(win, app=app, focus_widget=e_pat)
    return win
