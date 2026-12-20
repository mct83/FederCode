# -*- coding: utf-8 -*-
"""
settings_dialog.py – Einstellungsfenster mit Reitern, Übernehmen & Export/Import (2.6.0).

Zweck:     Öffnet das mehrseitige Einstellungsfenster (5 Reiter aus settings_tabs.py)
           mit OK, Übernehmen (live ohne Schließen), Abbrechen, JSON-Export/-Import
           und Zurücksetzen auf Standardwerte.
Schnittstelle:
    open_settings(app, initial_tab=0) -> tk.Toplevel
Benutzt von: dialogs.py, app.py, tests/test_settings_dialog.py.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .i18n import tr
from .settings import export_settings, import_settings
from .settings_tabs import build_settings_tabs, configure_ttk_style, style_btn
from .window_utils import style_toplevel


def open_settings(app, initial_tab: int = 0) -> tk.Toplevel:
    """Öffnet das mehrseitige Einstellungsfenster (OK, Übernehmen, Export/Import, Reset)."""
    s, c = app.settings, app.c
    win = tk.Toplevel(app.root)
    win.withdraw()
    win.title(tr("Einstellungen"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(780, 580)

    prefix = configure_ttk_style(win, c)
    nb = ttk.Notebook(win, style=f"{prefix}.TNotebook")
    nb.pack(fill="both", expand=True, padx=12, pady=(12, 6))
    collect_updates = build_settings_tabs(app, nb, prefix, c)
    if 0 <= initial_tab < nb.index("end"):
        nb.select(initial_tab)

    def _apply(close: bool):
        active_idx = nb.index("current")
        s.update(collect_updates())
        app.apply_all_settings()
        win._skip_size_save = True
        win.destroy()
        if not close:
            open_settings(app, initial_tab=active_idx)

    def _do_export():
        path = filedialog.asksaveasfilename(
            parent=win, title=tr("Einstellungen exportieren"),
            defaultextension=".json", initialfile="federcode-settings.json",
            filetypes=[(tr("JSON-Dateien"), "*.json"), (tr("Alle Dateien"), "*.*")],
        )
        if not path:
            return
        try:
            export_settings({**s, **collect_updates()}, path)
            messagebox.showinfo(tr("Einstellungen"), tr("Einstellungen wurden exportiert."), parent=win)
        except OSError as exc:
            messagebox.showerror(
                tr("Einstellungen"), tr("Export fehlgeschlagen:\n{err}", err=str(exc)), parent=win)

    def _do_import():
        path = filedialog.askopenfilename(
            parent=win, title=tr("Einstellungen importieren"),
            filetypes=[(tr("JSON-Dateien"), "*.json"), (tr("Alle Dateien"), "*.*")],
        )
        if not path:
            return
        try:
            imported = import_settings(path, base=s)
        except (OSError, ValueError) as exc:
            messagebox.showerror(
                tr("Einstellungen"), tr("Import fehlgeschlagen:\n{err}", err=str(exc)), parent=win)
            return
        active_idx = nb.index("current")
        s.update(imported)
        app.apply_all_settings()
        win.destroy()
        new_win = open_settings(app, initial_tab=active_idx)
        messagebox.showinfo(tr("Einstellungen"), tr("Einstellungen wurden importiert."), parent=new_win)

    def _do_reset():
        if app.reset_all_settings(parent=win):
            win.destroy()

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=10)
    bar.pack(fill="x")
    for text, cmd in ((tr("Exportieren …"), _do_export),
                      (tr("Importieren …"), _do_import),
                      (tr("Auf Standard zurücksetzen …"), _do_reset)):
        b = tk.Button(bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    for text, cmd in ((tr("OK"), lambda: _apply(True)),
                      (tr("Übernehmen"), lambda: _apply(False)),
                      (tr("Abbrechen"), win.destroy)):
        b = tk.Button(bar, text=text, width=11, command=cmd)
        style_btn(b, c)
        b.pack(side="right", padx=(6, 0))

    win.bind("<Return>", lambda e: _apply(True))
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, dialog_key="settings")
    win.grab_set()
    return win
