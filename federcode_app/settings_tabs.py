# -*- coding: utf-8 -*-
"""
settings_tabs.py – Die 5 Reiter und Theme-Helfer des Einstellungsfensters (2.6.0).

Zweck:     Baut die Reiter Allgemein (inkl. Live-Schriftvorschau), Editor,
           Tabs & Dateien, Vorschau & Vergleich sowie Sprache & Diktat auf und
           färbt ttk-Notebook, OptionMenu, Spinbox und Buttons im aktuellen Theme ein.
Schnittstelle:
    configure_ttk_style(win, c) -> prefix
    style_btn(btn, c)
    build_settings_tabs(app, nb, prefix, c) -> collect_updates()
Benutzt von: settings_dialog.py.
"""

import tkinter as tk
from tkinter import font as tkfont, ttk

from .i18n import LANGUAGES, tr
from .platform_keys import IS_MAC
from .speech_actions import SPEECH_MODES
from .spell_backend import SPELL_MODES
from .themes import THEME_LABELS, THEME_ORDER, get_theme

PREVIEW_SAMPLE = 'def gruss(name): return f"Hallo {name}! äöüß 0123"'


def configure_ttk_style(win, c: dict) -> str:
    """Konfiguriert ttk.Notebook und ttk.Frame sauber im aktuellen Theme."""
    style = ttk.Style(win)
    if "clam" in style.theme_names():
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
    prefix = f"FC{id(win)}"
    style.configure(f"{prefix}.TNotebook", background=c["panel_bg"], borderwidth=1,
                    bordercolor=c["border"], lightcolor=c["panel_bg"], darkcolor=c["panel_bg"])
    style.configure(f"{prefix}.TNotebook.Tab", background=c["panel_bg"], foreground=c["panel_fg"],
                    padding=(10, 5), borderwidth=1, bordercolor=c["border"],
                    lightcolor=c["panel_bg"], darkcolor=c["panel_bg"])
    style.map(f"{prefix}.TNotebook.Tab",
              background=[("selected", c["bg"]), ("active", c["border"])],
              foreground=[("selected", c["fg"]), ("active", c["fg"])])
    style.configure(f"{prefix}.TFrame", background=c["panel_bg"])
    return prefix


def style_opt(menu_btn: tk.OptionMenu, c: dict):
    menu_btn.configure(bg=c["bg"], fg=c["fg"], activebackground=c["border"],
                       activeforeground=c["fg"], highlightthickness=1,
                       highlightbackground=c["border"], relief="flat")
    menu_btn["menu"].configure(bg=c["panel_bg"], fg=c["panel_fg"],
                               activebackground=c["select_bg"],
                               activeforeground=c["select_fg"])


def style_btn(btn: tk.Button, c: dict):
    btn.configure(bg=c["bg"], fg=c["fg"], activebackground=c["border"],
                  activeforeground=c["fg"], highlightthickness=1,
                  highlightbackground=c["border"])


def style_spin(spin: tk.Spinbox, c: dict):
    spin.configure(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                   buttonbackground=c["panel_bg"], readonlybackground=c["bg"],
                   highlightthickness=1, highlightbackground=c["border"])


def _add_checks(frame, items, s, bool_vars, chk_kw, start_row=0):
    for idx, (key, text) in enumerate(items, start_row):
        bv = bool_vars[key] = tk.BooleanVar(value=bool(s[key]))
        tk.Checkbutton(frame, text=text, variable=bv, **chk_kw).grid(
            row=idx, column=0, columnspan=2, sticky="w", pady=2)


def _add_speech_tab(app, t_sp, s, c, bool_vars, speech_vars, lbl_kw, chk_kw):
    row = 0
    if app.spell_available():
        bv = bool_vars["spellcheck"] = tk.BooleanVar(value=bool(s["spellcheck"]))
        tk.Checkbutton(t_sp, text=tr("Rechtschreibprüfung aktivieren"), variable=bv, **chk_kw).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=3)
        row += 1
        sp_labels = {k: tr(v) for k, v in SPELL_MODES.items()}
        sp_rev = {v: k for k, v in sp_labels.items()}
        v_sp = tk.StringVar(value=sp_labels.get(s["spell_lang"], sp_labels["de-DE"]))
        speech_vars["spell_lang"] = (v_sp, sp_rev)
        tk.Label(t_sp, text=tr("Rechtschreib-Sprache:"), **lbl_kw).grid(row=row, column=0, sticky="w", pady=4)
        om = tk.OptionMenu(t_sp, v_sp, *sp_labels.values())
        style_opt(om, c)
        om.grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=4)
        row += 1
    if app.speech_available():
        sm_labels = {k: tr(v) for k, v in SPEECH_MODES.items()}
        sm_rev = {v: k for k, v in sm_labels.items()}
        v_sm = tk.StringVar(value=sm_labels.get(s["speech_mode"], sm_labels["win_h"]))
        speech_vars["speech_mode"] = (v_sm, sm_rev)
        tk.Label(t_sp, text=tr("Diktat-Methode:"), **lbl_kw).grid(row=row, column=0, sticky="w", pady=4)
        om = tk.OptionMenu(t_sp, v_sm, *sm_labels.values())
        style_opt(om, c)
        om.grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=4)
        row += 1
        dl_labels = {k: tr(SPELL_MODES[k]) for k in ("de-DE", "en-US")}
        dl_rev = {v: k for k, v in dl_labels.items()}
        v_dl = tk.StringVar(value=dl_labels.get(s["speech_lang"], dl_labels["de-DE"]))
        speech_vars["speech_lang"] = (v_dl, dl_rev)
        tk.Label(t_sp, text=tr("Diktat-Sprache:"), **lbl_kw).grid(row=row, column=0, sticky="w", pady=4)
        om2 = tk.OptionMenu(t_sp, v_dl, *dl_labels.values())
        style_opt(om2, c)
        om2.grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=4)
    if not app.spell_available() and not app.speech_available():
        hint = (tr("Rechtschreibprüfung und Diktat nutzen die Windows-Systemdienste.\n"
                   "Auf macOS steht das eingebaute System-Diktat (Bearbeiten → Diktat starten) bereit.")
                if IS_MAC else
                tr("Rechtschreibprüfung und Diktat sind nur unter Windows verfügbar."))
        tk.Label(t_sp, text=hint, justify="left", wraplength=380, **lbl_kw).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=6)
        row = 1
    else:
        row += 1
    from .settings_tab_v3 import add_dictation_polish_controls
    add_dictation_polish_controls(t_sp, s, c, bool_vars, speech_vars, lbl_kw, chk_kw, row)


def build_settings_tabs(app, nb: ttk.Notebook, prefix: str, c: dict):
    """Füllt alle 5 Reiter und gibt collect_updates() -> dict zurück."""
    s = app.settings
    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"], "selectcolor": c["bg"],
              "activebackground": c["panel_bg"], "activeforeground": c["fg"],
              "highlightthickness": 0}
    bool_vars: dict[str, tk.BooleanVar] = {}
    speech_vars: dict[str, tuple] = {}

    def make_tab(title: str) -> tk.Frame:
        outer = ttk.Frame(nb, style=f"{prefix}.TFrame")
        inner = tk.Frame(outer, bg=c["panel_bg"], padx=14, pady=12)
        inner.pack(fill="both", expand=True)
        nb.add(outer, text=title)
        return inner

    # 1. Allgemein
    t_gen = make_tab(tr("Allgemein"))
    theme_to_label = {k: tr(THEME_LABELS[k]) for k in THEME_ORDER}
    label_to_theme = {v: k for k, v in theme_to_label.items()}
    v_theme_lbl = tk.StringVar(value=theme_to_label.get(s["theme"], theme_to_label["dark"]))
    v_lang = tk.StringVar(value=s["language"])
    mono = sorted(f for f in set(tkfont.families())
                  if tkfont.Font(family=f, size=10).metrics("fixed"))
    if s["font_family"] not in mono:
        mono.insert(0, s["font_family"])
    v_font = tk.StringVar(value=s["font_family"])
    v_size = tk.IntVar(value=s["font_size"])

    tk.Label(t_gen, text=tr("Design:"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=4)
    om_theme = tk.OptionMenu(t_gen, v_theme_lbl, *theme_to_label.values())
    style_opt(om_theme, c)
    om_theme.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=4)

    tk.Label(t_gen, text=tr("Sprache:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=4)
    lang_row = tk.Frame(t_gen, bg=c["panel_bg"])
    lang_row.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=4)
    for code, name in LANGUAGES.items():
        tk.Radiobutton(lang_row, text=name, value=code, variable=v_lang, **chk_kw).pack(
            side="left", padx=(0, 12))

    tk.Label(t_gen, text=tr("Schriftart:"), **lbl_kw).grid(row=2, column=0, sticky="w", pady=4)
    om_font = tk.OptionMenu(t_gen, v_font, *mono)
    style_opt(om_font, c)
    om_font.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=4)

    tk.Label(t_gen, text=tr("Schriftgröße:"), **lbl_kw).grid(row=3, column=0, sticky="w", pady=4)
    sp_size = tk.Spinbox(t_gen, from_=8, to=36, textvariable=v_size, width=6)
    style_spin(sp_size, c)
    sp_size.grid(row=3, column=1, sticky="w", padx=(10, 0), pady=4)

    tk.Label(t_gen, text=tr("Schriftvorschau:"), **lbl_kw).grid(
        row=4, column=0, columnspan=2, sticky="w", pady=(10, 2))
    preview_box = tk.Frame(t_gen, bg=c["border"], padx=1, pady=1)
    preview_box.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, 4))
    preview_lbl = tk.Label(preview_box, text=PREVIEW_SAMPLE, anchor="w", padx=8, pady=6)
    preview_lbl.pack(fill="x")

    def _update_preview(*_):
        tc = get_theme(label_to_theme.get(v_theme_lbl.get(), s["theme"]))
        try:
            sz = max(8, min(36, int(v_size.get())))
        except (tk.TclError, ValueError):
            sz = s["font_size"]
        preview_box.configure(bg=tc["border"])
        preview_lbl.configure(bg=tc["bg"], fg=tc["fg"], font=(v_font.get(), sz))

    for var in (v_theme_lbl, v_font, v_size):
        var.trace_add("write", _update_preview)
    _update_preview()
    t_gen.columnconfigure(1, weight=1)

    # 2. Editor
    t_ed = make_tab(tr("Editor"))
    v_tab = tk.IntVar(value=s["tab_width"])
    tk.Label(t_ed, text=tr("Tabulatorbreite:"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=4)
    sp_tab = tk.Spinbox(t_ed, from_=1, to=16, textvariable=v_tab, width=6)
    style_spin(sp_tab, c)
    sp_tab.grid(row=0, column=1, sticky="w", padx=(10, 0), pady=4)
    _add_checks(t_ed, (
        ("tabs_to_spaces", tr("Tab-Taste fügt Leerzeichen ein")),
        ("wrap", tr("Zeilenumbruch")),
        ("line_numbers", tr("Zeilennummern anzeigen")),
        ("highlight_active_line", tr("Aktive Zeile hervorheben")),
        ("active_line_border", tr("Rahmen um aktive Zeile")),
        ("syntax_highlight", tr("Syntax-Hervorhebung")),
        ("show_trailing_ws", tr("Leerzeichen am Zeilenende zeigen")),
        ("completions", tr("Code-Vorschläge beim Tippen")),
        ("code_folding_enabled", tr("Code-Folding aktivieren (Python & JSON)")),
    ), s, bool_vars, chk_kw, start_row=1)

    from .settings_tab_ai import add_ai_settings_tab
    from .settings_tab_v3 import add_watch_backup_controls, add_web_plugins_tab
    from .settings_tab_v33 import add_template_controls

    # 3. Tabs & Dateien
    t_tf = make_tab(tr("Tabs & Dateien"))
    _add_checks(t_tf, (
        ("show_tabs", tr("Tab-Leiste oben anzeigen")),
        ("restore_session", tr("Sitzung beim Start wiederherstellen")),
        ("make_backup", tr("Beim Speichern Sicherung „.bak“ anlegen")),
    ), s, bool_vars, chk_kw)
    v_nl = tk.StringVar(value=s["default_newline"])
    tk.Label(t_tf, text=tr("Zeilenende für neue Dateien:"), **lbl_kw).grid(
        row=3, column=0, sticky="w", pady=(8, 4))
    om_nl = tk.OptionMenu(t_tf, v_nl, "CRLF", "LF", "CR")
    style_opt(om_nl, c)
    om_nl.grid(row=3, column=1, sticky="w", padx=(10, 0), pady=(8, 4))
    get_backup_interval = add_watch_backup_controls(t_tf, s, c, bool_vars, lbl_kw, chk_kw, 4)
    get_default_tpl = add_template_controls(t_tf, s, c, bool_vars, lbl_kw, chk_kw, 7)

    # 4. Vorschau & Vergleich
    t_pv = make_tab(tr("Vorschau & Vergleich"))
    _add_checks(t_pv, (
        ("markdown_preview_enabled", tr("Live-Markdown-Vorschau aktivieren")),
        ("preview_live_unsaved", tr("Vorschau auch bei ungespeicherten Änderungen aktualisieren")),
        ("diff_ignore_ws", tr("Leerzeichen im Vergleich ignorieren")),
        ("diff_ignore_case", tr("Groß-/Kleinschreibung im Vergleich ignorieren")),
    ), s, bool_vars, chk_kw)
    v_diff = tk.StringVar(value=s["diff_layout"])
    tk.Label(t_pv, text=tr("Vergleichs-Layout:"), **lbl_kw).grid(
        row=4, column=0, sticky="w", pady=(8, 4))
    diff_row = tk.Frame(t_pv, bg=c["panel_bg"])
    diff_row.grid(row=4, column=1, sticky="w", padx=(10, 0), pady=(8, 4))
    tk.Radiobutton(diff_row, text=tr("Nebeneinander"), value="side",
                   variable=v_diff, **chk_kw).pack(side="left", padx=(0, 10))
    tk.Radiobutton(diff_row, text=tr("Untereinander"), value="stacked",
                   variable=v_diff, **chk_kw).pack(side="left")

    # 5. Sprache & Diktat
    t_sp = make_tab(tr("Sprache & Diktat"))
    _add_speech_tab(app, t_sp, s, c, bool_vars, speech_vars, lbl_kw, chk_kw)

    # 6. KI & MCP  +  7. Web & Plugins
    collect_ai = add_ai_settings_tab(app, nb, prefix, c, lbl_kw)
    collect_web = add_web_plugins_tab(app, nb, prefix, c, bool_vars, lbl_kw, chk_kw)

    def collect_updates() -> dict:
        try:
            fsize = max(8, min(36, int(v_size.get())))
        except (tk.TclError, ValueError):
            fsize = s["font_size"]
        try:
            twidth = max(1, min(16, int(v_tab.get())))
        except (tk.TclError, ValueError):
            twidth = s["tab_width"]
        upd = {
            "theme": label_to_theme.get(v_theme_lbl.get(), "dark"),
            "language": v_lang.get(),
            "font_family": v_font.get(),
            "font_size": fsize,
            "tab_width": twidth,
            "default_newline": v_nl.get(),
            "diff_layout": v_diff.get(),
        }
        for key, bv in bool_vars.items():
            upd[key] = bool(bv.get())
        for key, (var, rev) in speech_vars.items():
            upd[key] = rev.get(var.get(), s[key])
        upd["auto_backup_interval"] = get_backup_interval()
        upd["default_new_template"] = get_default_tpl()
        upd.update(collect_ai())
        upd.update(collect_web())
        return upd

    return collect_updates
