# -*- coding: utf-8 -*-
"""
settings_tab_windows.py – Reiter „Fenstergrößen“ im Einstellungsfenster (3.6.0).

Zweck:     Ermöglicht die freie Konfiguration von Breite und Höhe (px) für
           Einstellungen, Hilfe, Befehlspalette, KI-Chat und KI-Ergebnis sowie
           das automatische Merken geänderter Dialoggrößen beim Schließen.
Schnittstelle:
    add_windows_settings_tab(app, nb, prefix, c, bool_vars, lbl_kw, chk_kw) -> collect_fn
Benutzt von: settings_tabs.py.
"""

import tkinter as tk
from tkinter import ttk

from .i18n import tr
from .settings_v36 import DIALOG_SIZE_SPECS, MAX_DLG_H, MAX_DLG_W, get_dialog_size

_DIALOG_LABELS = (
    ("settings", "Einstellungen"),
    ("help", "Hilfe & Änderungsprotokoll"),
    ("palette", "Befehlspalette (Strg+K)"),
    ("ai_chat", "KI-Chat"),
    ("ai_result", "KI-Ergebnis"),
)


def _style_spin(spin: tk.Spinbox, c: dict):
    spin.configure(
        bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        buttonbackground=c["panel_bg"], readonlybackground=c["bg"],
        highlightthickness=1, highlightbackground=c["border"],
    )


def _style_btn(btn: tk.Button, c: dict):
    btn.configure(
        bg=c["bg"], fg=c["fg"], activebackground=c["border"],
        activeforeground=c["fg"], highlightthickness=1,
        highlightbackground=c["border"],
    )


def add_windows_settings_tab(
    app,
    nb: ttk.Notebook,
    prefix: str,
    c: dict,
    bool_vars: dict[str, tk.BooleanVar],
    lbl_kw: dict,
    chk_kw: dict,
):
    """Fügt den Reiter „Fenstergrößen“ hinzu und liefert collect() -> dict."""
    s = app.settings
    outer = ttk.Frame(nb, style=f"{prefix}.TFrame")
    frame = tk.Frame(outer, bg=c["panel_bg"], padx=14, pady=12)
    frame.pack(fill="both", expand=True)
    nb.add(outer, text=tr("Fenstergrößen"))

    tk.Label(
        frame,
        text=tr("Startgröße der Dialogfenster (Breite × Höhe in Pixel):"),
        **lbl_kw,
    ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

    tk.Label(frame, text=tr("Fenster"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=(0, 4))
    tk.Label(frame, text=tr("Breite (px)"), **lbl_kw).grid(row=1, column=1, sticky="w", padx=(12, 4), pady=(0, 4))
    tk.Label(frame, text="", **lbl_kw).grid(row=1, column=2, padx=2, pady=(0, 4))
    tk.Label(frame, text=tr("Höhe (px)"), **lbl_kw).grid(row=1, column=3, sticky="w", padx=(4, 0), pady=(0, 4))

    size_vars: dict[str, tuple[tk.IntVar, tk.IntVar]] = {}
    for row_idx, (dlg_key, label_de) in enumerate(_DIALOG_LABELS, start=2):
        _wk, _hk, _dw, _dh, min_w, min_h = DIALOG_SIZE_SPECS[dlg_key]
        cur_w, cur_h = get_dialog_size(s, dlg_key)
        vw = tk.IntVar(value=cur_w)
        vh = tk.IntVar(value=cur_h)
        size_vars[dlg_key] = (vw, vh)

        tk.Label(frame, text=tr(label_de), **lbl_kw).grid(row=row_idx, column=0, sticky="w", pady=4)
        sp_w = tk.Spinbox(frame, from_=min_w, to=MAX_DLG_W, increment=20, textvariable=vw, width=8)
        _style_spin(sp_w, c)
        sp_w.grid(row=row_idx, column=1, sticky="w", padx=(12, 4), pady=4)
        tk.Label(frame, text="×", **lbl_kw).grid(row=row_idx, column=2, padx=2, pady=4)
        sp_h = tk.Spinbox(frame, from_=min_h, to=MAX_DLG_H, increment=20, textvariable=vh, width=8)
        _style_spin(sp_h, c)
        sp_h.grid(row=row_idx, column=3, sticky="w", padx=(4, 0), pady=4)

    next_row = 2 + len(_DIALOG_LABELS)
    bv_rem = bool_vars["remember_dialog_sizes"] = tk.BooleanVar(
        value=bool(s.get("remember_dialog_sizes", True))
    )
    tk.Checkbutton(
        frame,
        text=tr("Geänderte Dialoggrößen beim Schließen automatisch merken"),
        variable=bv_rem,
        **chk_kw,
    ).grid(row=next_row, column=0, columnspan=4, sticky="w", pady=(12, 6))

    tk.Label(
        frame,
        text=tr("Hinweis: Fenster werden automatisch auf maximal 90 % der Bildschirmgröße begrenzt und zentriert geöffnet."),
        bg=c["panel_bg"], fg=c["gutter_fg"], justify="left", wraplength=620,
    ).grid(row=next_row + 1, column=0, columnspan=4, sticky="w", pady=(0, 12))

    def _restore_defaults():
        for dlg_key, (vw, vh) in size_vars.items():
            _wk, _hk, def_w, def_h, _mw, _mh = DIALOG_SIZE_SPECS[dlg_key]
            vw.set(def_w)
            vh.set(def_h)

    btn_reset = tk.Button(frame, text=tr("Standardgrößen wiederherstellen"), command=_restore_defaults)
    _style_btn(btn_reset, c)
    btn_reset.grid(row=next_row + 2, column=0, columnspan=4, sticky="w")

    frame.columnconfigure(0, weight=1)

    def collect() -> dict:
        out: dict[str, int] = {}
        for dlg_key, (vw, vh) in size_vars.items():
            w_key, h_key, def_w, def_h, min_w, min_h = DIALOG_SIZE_SPECS[dlg_key]
            try:
                w = int(vw.get())
            except (tk.TclError, ValueError):
                w = int(s.get(w_key, def_w))
            try:
                h = int(vh.get())
            except (tk.TclError, ValueError):
                h = int(s.get(h_key, def_h))
            out[w_key] = max(min_w, min(MAX_DLG_W, w))
            out[h_key] = max(min_h, min(MAX_DLG_H, h))
        return out

    return collect
