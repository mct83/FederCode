# -*- coding: utf-8 -*-
"""
settings_tab_v33.py – Einstellungs-Steuerelemente für FederCode 3.3.0.

Zweck:     Ergänzt die bestehenden Einstellungsreiter um Vorlagen-Automatik
           (Tabs & Dateien) sowie Schnellzugänge für Webhook & Home Assistant
           und Externe Werkzeuge (Web & Plugins), ohne die 7-Reiter-Struktur
           zu sprengen oder settings_tabs.py über 300 Zeilen wachsen zu lassen.
Schnittstelle:
    add_template_controls(frame, s, c, bool_vars, lbl_kw, chk_kw, start_row) -> callable
    add_v33_web_buttons(app, tab, c, start_row)
Benutzt von: settings_tabs.py, settings_tab_v3.py.
"""

import tkinter as tk

from .i18n import tr
from .settings_tabs import style_btn, style_opt
from .settings_v33 import TEMPLATE_CHOICES
from .templates import NEW_TEMPLATE_LABELS


def add_template_controls(frame, s, c, bool_vars, lbl_kw, chk_kw, start_row: int):
    """Fügt im Reiter Tabs & Dateien die Vorlagen-Optionen für neue Dateien hinzu."""
    bv = bool_vars["auto_template_on_new"] = tk.BooleanVar(
        value=bool(s.get("auto_template_on_new", False))
    )
    tk.Checkbutton(
        frame, text=tr("Bei neuer Datei automatisch Vorlage einfügen"),
        variable=bv, **chk_kw,
    ).grid(row=start_row, column=0, columnspan=2, sticky="w", pady=(8, 2))

    labels = {k: tr(NEW_TEMPLATE_LABELS[k]) for k in TEMPLATE_CHOICES}
    rev = {v: k for k, v in labels.items()}
    cur = s.get("default_new_template", "none")
    v_tpl = tk.StringVar(value=labels.get(cur, labels["none"]))

    tk.Label(frame, text=tr("Standard-Vorlage für neue Dateien:"), **lbl_kw).grid(
        row=start_row + 1, column=0, sticky="w", pady=4)
    om = tk.OptionMenu(frame, v_tpl, *labels.values())
    style_opt(om, c)
    om.grid(row=start_row + 1, column=1, sticky="ew", padx=(10, 0), pady=4)

    def collect() -> str:
        return rev.get(v_tpl.get(), "none")

    return collect


def add_v33_web_buttons(app, tab, c, start_row: int):
    """Ergänzt den Reiter Web & Plugins um Knöpfe für Webhook & Externe Werkzeuge."""
    bar = tk.Frame(tab, bg=c["panel_bg"])
    bar.grid(row=start_row, column=0, columnspan=2, sticky="w", pady=(10, 0))
    for text, cmd in (
        (tr("Webhook & Home Assistant …"), app.open_webhook_dialog),
        (tr("Externe Werkzeuge verwalten …"), app.open_external_tools_dialog),
    ):
        b = tk.Button(bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
