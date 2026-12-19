# -*- coding: utf-8 -*-
"""
external_tools_dialog.py – Verwaltungsdialog für Externe Werkzeuge (3.3.0).

Zweck:     Erlaubt das Anlegen, Bearbeiten, Löschen und direkte Testen externer
           Programme/Skripte (Name, Befehl, Argumente mit Platzhaltern, Arbeitsordner,
           Kürzel, Ausgabemodus) und speichert sie in app.settings["external_tools"].
Schnittstelle:
    open_external_tools_dialog(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, settings_tab_v33.py.
"""

import tkinter as tk
from tkinter import messagebox

from .external_tools import OUTPUT_MODE_LABELS, execute_external_tool
from .i18n import tr
from .settings import save_settings
from .settings_tabs import style_btn, style_opt
from .settings_v33 import OUTPUT_MODES, validate_external_tools
from .tool_help_dialogs import open_external_tools_help
from .window_utils import style_toplevel


def open_external_tools_dialog(app) -> tk.Toplevel:
    """Öffnet den Dialog zum Verwalten externer Werkzeuge."""
    c = app.c
    tools: list[dict] = [dict(t) for t in app.settings.get("external_tools", [])]

    win = tk.Toplevel(app.root)
    win.title(tr("Externe Werkzeuge verwalten"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(640, 440)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    ent_kw = {
        "bg": c["bg"], "fg": c["fg"], "insertbackground": c["cursor"],
        "relief": "flat", "highlightthickness": 1, "highlightbackground": c["border"],
    }

    main = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=10)
    main.pack(fill="both", expand=True)

    lb = tk.Listbox(
        main, width=24, bg=c["bg"], fg=c["fg"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], relief="flat", highlightthickness=1,
        highlightbackground=c["border"], exportselection=False,
    )
    lb.pack(side="left", fill="y", padx=(0, 10))

    form = tk.Frame(main, bg=c["panel_bg"])
    form.pack(side="left", fill="both", expand=True)

    v_name = tk.StringVar()
    v_cmd = tk.StringVar()
    v_args = tk.StringVar()
    v_cwd = tk.StringVar()
    v_sc = tk.StringVar()
    mode_labels = {k: tr(OUTPUT_MODE_LABELS[k]) for k in OUTPUT_MODES}
    mode_rev = {v: k for k, v in mode_labels.items()}
    v_mode = tk.StringVar(value=mode_labels["window"])

    rows = [
        (tr("Name:"), v_name),
        (tr("Befehl / Programm:"), v_cmd),
        (tr("Argumente:"), v_args),
        (tr("Arbeitsverzeichnis:"), v_cwd),
        (tr("Tastenkürzel (optional):"), v_sc),
    ]
    for r, (label, var) in enumerate(rows):
        tk.Label(form, text=label, **lbl_kw).grid(row=r, column=0, sticky="w", pady=4)
        tk.Entry(form, textvariable=var, **ent_kw).grid(row=r, column=1, sticky="ew", padx=(8, 0), pady=4)

    tk.Label(form, text=tr("Ausgabemodus:"), **lbl_kw).grid(row=5, column=0, sticky="w", pady=4)
    om = tk.OptionMenu(form, v_mode, *mode_labels.values())
    style_opt(om, c)
    om.grid(row=5, column=1, sticky="ew", padx=(8, 0), pady=4)

    hint = tr(
        "Platzhalter: {file}, {dir}, {filename}, {stem}, {line}, {selection}\n"
        "Tipp: Ohne shell=True (30 s Timeout). Klicke auf „Hilfe & Beispiele“ für fertige Befehle."
    )
    tk.Label(form, text=hint, anchor="w", wraplength=480, justify="left", **lbl_kw).grid(
        row=6, column=0, columnspan=2, sticky="w", pady=(8, 4))
    form.columnconfigure(1, weight=1)

    selected = [-1]

    def _refresh_list():
        lb.delete(0, "end")
        for t in tools:
            lb.insert("end", t["name"])

    def _load_form(idx: int):
        selected[0] = idx
        if not (0 <= idx < len(tools)):
            for v in (v_name, v_cmd, v_args, v_cwd, v_sc):
                v.set("")
            v_mode.set(mode_labels["window"])
            return
        t = tools[idx]
        v_name.set(t.get("name", ""))
        v_cmd.set(t.get("command", ""))
        v_args.set(t.get("args", ""))
        v_cwd.set(t.get("cwd", ""))
        v_sc.set(t.get("shortcut", ""))
        v_mode.set(mode_labels.get(t.get("output_mode", "window"), mode_labels["window"]))

    def _on_select(_event=None):
        sel = lb.curselection()
        if sel:
            _load_form(sel[0])

    def _read_form() -> dict | None:
        name = v_name.get().strip()
        cmd = v_cmd.get().strip()
        if not name or not cmd:
            messagebox.showwarning(tr("Externe Werkzeuge"), tr("Bitte Name und Befehl angeben."), parent=win)
            return None
        return {
            "name": name,
            "command": cmd,
            "args": v_args.get().strip(),
            "cwd": v_cwd.get().strip(),
            "shortcut": v_sc.get().strip(),
            "output_mode": mode_rev.get(v_mode.get(), "window"),
        }

    def _persist():
        app.settings["external_tools"] = validate_external_tools(tools) or []
        save_settings(app.settings)
        app.refresh_external_tools()

    def _save_item():
        item = _read_form()
        if item is None:
            return
        if 0 <= selected[0] < len(tools):
            tools[selected[0]] = item
        else:
            tools.append(item)
            selected[0] = len(tools) - 1
        _persist()
        _refresh_list()
        lb.selection_set(selected[0])

    def _new_item():
        lb.selection_clear(0, "end")
        _load_form(-1)

    def _delete_item():
        if not (0 <= selected[0] < len(tools)):
            return
        tools.pop(selected[0])
        _persist()
        _refresh_list()
        _load_form(0 if tools else -1)

    def _run_now():
        item = _read_form()
        if item is not None:
            execute_external_tool(app, item)

    lb.bind("<<ListboxSelect>>", _on_select)
    _refresh_list()
    if tools:
        lb.selection_set(0)
        _load_form(0)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    for txt, fn in (
        (tr("Neu"), _new_item),
        (tr("Speichern"), _save_item),
        (tr("Löschen"), _delete_item),
        (tr("Jetzt ausführen"), _run_now),
        (tr("Hilfe & Beispiele"), lambda: open_external_tools_help(win, c, app=app)),
    ):
        b = tk.Button(bar, text=txt, command=fn)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    b_cl = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b_cl, c)
    b_cl.pack(side="right")

    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, width=780, height=520, focus_widget=lb)
    return win
