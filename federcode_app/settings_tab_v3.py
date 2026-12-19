# -*- coding: utf-8 -*-
"""
settings_tab_v3.py – Einstellungs-Reiter „Web & Plugins“ sowie Datei-Überwachung/Auto-Backup (3.0.0).

Zweck:     Baut den Reiter „Web & Plugins“ (Link-Erkennung, bevorzugter Browser,
           Lexikon-Quelle/Sprache, Plug-ins mit Ordner-/Beispiel-Buttons) und ergänzt
           die beiden einzeln schaltbaren Optionen Datei-Überwachung & Auto-Backup
           im Reiter „Tabs & Dateien“.
Schnittstelle:
    add_watch_backup_controls(frame, s, c, bool_vars, lbl_kw, chk_kw, start_row) -> get_interval()
    add_web_plugins_tab(app, nb, prefix, c, bool_vars, lbl_kw, chk_kw) -> collect_web_updates()
Benutzt von: settings_tabs.py.
"""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .i18n import tr
from .links import BROWSER_LABELS
from .platform_keys import IS_MAC
from .speech_actions import SPEECH_MODES
from .spell_backend import SPELL_MODES
from .plugin_manager import create_example_plugin, discover_plugins, plugins_dir
from .settings_tabs import style_btn, style_opt, style_spin
from .settings_v3 import BROWSER_ORDER, POLISH_MODE_ORDER
from .tool_help_dialogs import open_plugin_help
from .web_search import SEARCH_ENGINE_LABELS, SEARCH_ENGINE_ORDER

_LEX_SOURCES = (("wikipedia", "Wikipedia"), ("wiktionary", "Wiktionary"))
_LEX_LANGS = (("auto", "Automatisch (wie UI)"), ("de", "Deutsch (DE)"), ("en", "Englisch (EN)"))


def _open_folder(path):
    p = str(path)
    os.makedirs(p, exist_ok=True)
    try:
        if sys.platform == "win32":
            os.startfile(p)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", p])
        else:
            subprocess.Popen(["xdg-open", p])
    except OSError:
        pass


def add_watch_backup_controls(frame, s, c, bool_vars, lbl_kw, chk_kw, start_row: int):
    """Ergänzt Datei-Überwachung und Auto-Backup (beide einzeln schaltbar) in Tabs & Dateien."""
    bv_w = bool_vars["file_watch_enabled"] = tk.BooleanVar(value=bool(s.get("file_watch_enabled", True)))
    tk.Checkbutton(
        frame, text=tr("Datei-Überwachung aktivieren (Hinweis bei externer Änderung)"),
        variable=bv_w, **chk_kw,
    ).grid(row=start_row, column=0, columnspan=2, sticky="w", pady=(8, 2))

    bv_b = bool_vars["auto_backup_enabled"] = tk.BooleanVar(value=bool(s.get("auto_backup_enabled", True)))
    tk.Checkbutton(
        frame, text=tr("Auto-Backup für ungespeicherte Tabs aktivieren (Crash-Schutz)"),
        variable=bv_b, **chk_kw,
    ).grid(row=start_row + 1, column=0, columnspan=2, sticky="w", pady=2)

    v_int = tk.IntVar(value=int(s.get("auto_backup_interval", 30)))
    tk.Label(frame, text=tr("Auto-Backup-Intervall (Sek.):"), **lbl_kw).grid(
        row=start_row + 2, column=0, sticky="w", pady=4)
    sp = tk.Spinbox(frame, from_=10, to=600, textvariable=v_int, width=7)
    style_spin(sp, c)
    sp.grid(row=start_row + 2, column=1, sticky="w", padx=(10, 0), pady=4)

    def get_interval() -> int:
        try:
            return max(10, min(600, int(v_int.get())))
        except (ValueError, tk.TclError):
            return int(s.get("auto_backup_interval", 30))

    return get_interval


def add_web_plugins_tab(app, nb, prefix: str, c: dict, bool_vars: dict, lbl_kw: dict, chk_kw: dict):
    """Fügt den Reiter „Web & Plugins“ zum Einstellungs-Notebook hinzu."""
    s = app.settings
    tab = ttk.Frame(nb, style=f"{prefix}.TFrame", padding=12)
    nb.add(tab, text=tr("Web & Plugins"))

    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat")

    # Web-Links & Browser
    bv_lnk = bool_vars["detect_links"] = tk.BooleanVar(value=bool(s.get("detect_links", True)))
    tk.Checkbutton(tab, text=tr("Web-Links im Text erkennen (Strg+Klick zum Öffnen)"),
                   variable=bv_lnk, **chk_kw).grid(row=0, column=0, columnspan=2, sticky="w", pady=2)

    br_labels = {k: tr(BROWSER_LABELS[k]) for k in BROWSER_ORDER}
    br_rev = {v: k for k, v in br_labels.items()}
    v_br = tk.StringVar(value=br_labels.get(s.get("preferred_browser", "system"), br_labels["system"]))
    tk.Label(tab, text=tr("Bevorzugter Browser:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=3)
    om_br = tk.OptionMenu(tab, v_br, *br_labels.values())
    style_opt(om_br, c)
    om_br.grid(row=1, column=1, sticky="ew", pady=3)

    v_bpath = tk.StringVar(value=s.get("custom_browser_path", ""))
    tk.Label(tab, text=tr("Eigener Browser-Pfad:"), **lbl_kw).grid(row=2, column=0, sticky="w", pady=3)
    path_row = tk.Frame(tab, bg=c["panel_bg"])
    path_row.grid(row=2, column=1, sticky="ew", pady=3)
    tk.Entry(path_row, textvariable=v_bpath, width=32, **ent_kw).pack(side="left", fill="x", expand=True)

    def _pick_browser():
        p = filedialog.askopenfilename(parent=tab.winfo_toplevel(), title=tr("Browser auswählen"))
        if p:
            v_bpath.set(p)
            v_br.set(br_labels["custom"])

    b_pick = tk.Button(path_row, text="…", width=3, command=_pick_browser)
    style_btn(b_pick, c)
    b_pick.pack(side="left", padx=(4, 0))

    # Lexikon
    bv_lex = bool_vars["lexicon_enabled"] = tk.BooleanVar(value=bool(s.get("lexicon_enabled", True)))
    tk.Checkbutton(tab, text=tr("Lexikon-Anbindung aktivieren (Wikipedia / Wiktionary)"),
                   variable=bv_lex, **chk_kw).grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 2))

    src_labels = {k: v for k, v in _LEX_SOURCES}
    src_rev = {v: k for k, v in src_labels.items()}
    v_src = tk.StringVar(value=src_labels.get(s.get("lexicon_source", "wikipedia"), "Wikipedia"))
    tk.Label(tab, text=tr("Lexikon-Quelle:"), **lbl_kw).grid(row=4, column=0, sticky="w", pady=3)
    om_src = tk.OptionMenu(tab, v_src, *src_labels.values())
    style_opt(om_src, c)
    om_src.grid(row=4, column=1, sticky="w", pady=3)

    ll_labels = {k: tr(v) for k, v in _LEX_LANGS}
    ll_rev = {v: k for k, v in ll_labels.items()}
    v_ll = tk.StringVar(value=ll_labels.get(s.get("lexicon_lang", "auto"), ll_labels["auto"]))
    tk.Label(tab, text=tr("Lexikon-Sprache:"), **lbl_kw).grid(row=5, column=0, sticky="w", pady=3)
    om_ll = tk.OptionMenu(tab, v_ll, *ll_labels.values())
    style_opt(om_ll, c)
    om_ll.grid(row=5, column=1, sticky="w", pady=3)

    # Online-Suche (Rechtsklick -> Onlinesuche)
    se_labels = {k: tr(SEARCH_ENGINE_LABELS[k]) for k in SEARCH_ENGINE_ORDER}
    se_rev = {v: k for k, v in se_labels.items()}
    v_se = tk.StringVar(value=se_labels.get(s.get("web_search_engine", "google"), se_labels["google"]))
    tk.Label(tab, text=tr("Online-Suchmaschine:"), **lbl_kw).grid(row=6, column=0, sticky="w", pady=(8, 3))
    om_se = tk.OptionMenu(tab, v_se, *se_labels.values())
    style_opt(om_se, c)
    om_se.grid(row=6, column=1, sticky="ew", pady=(8, 3))

    v_se_url = tk.StringVar(value=s.get("web_search_custom_url", "https://www.google.com/search?q={query}"))
    tk.Label(tab, text=tr("Such-URL-Vorlage ({query}):"), **lbl_kw).grid(row=7, column=0, sticky="w", pady=3)
    tk.Entry(tab, textvariable=v_se_url, **ent_kw).grid(row=7, column=1, sticky="ew", pady=3)

    # Plug-ins
    bv_plg = bool_vars["plugins_enabled"] = tk.BooleanVar(value=bool(s.get("plugins_enabled", True)))
    tk.Checkbutton(tab, text=tr("Plug-ins aus Benutzerordner aktivieren"),
                   variable=bv_plg, **chk_kw).grid(row=8, column=0, columnspan=2, sticky="w", pady=(8, 2))

    v_plg_info = tk.StringVar()

    def _refresh_plugins():
        entries = discover_plugins()
        if not entries:
            v_plg_info.set(tr("Keine Plug-ins im Ordner gefunden: {dir}", dir=str(plugins_dir())))
        else:
            names = ", ".join(f"{e.name}" + (" (!)" if e.error else "") for e in entries)
            v_plg_info.set(tr("Erkannte Plug-ins ({n}): {names}", n=len(entries), names=names))
        app.reload_plugins()

    def _make_example():
        path = create_example_plugin()
        _refresh_plugins()
        messagebox.showinfo(tr("Plug-ins"), tr("Beispiel-Plug-in angelegt:\n{path}", path=str(path)),
                            parent=tab.winfo_toplevel())

    tk.Label(tab, textvariable=v_plg_info, wraplength=480, justify="left", **lbl_kw).grid(
        row=7, column=0, columnspan=2, sticky="w", pady=2)
    p_bar = tk.Frame(tab, bg=c["panel_bg"])
    p_bar.grid(row=8, column=0, columnspan=2, sticky="w", pady=(4, 0))
    for text, cmd in (
        (tr("Plug-ins neu laden"), _refresh_plugins),
        (tr("Beispiel-Plug-in anlegen"), _make_example),
        (tr("Plug-in-Ordner öffnen"), lambda: _open_folder(plugins_dir())),
    ):
        b = tk.Button(p_bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))

    from .settings_tab_v33 import add_v33_web_buttons
    add_v33_web_buttons(app, tab, c, 9)
    tab.columnconfigure(1, weight=1)
    _refresh_plugins()

    def collect():
        return {
            "preferred_browser": br_rev.get(v_br.get(), "system"),
            "custom_browser_path": v_bpath.get().strip(),
            "lexicon_source": src_rev.get(v_src.get(), "wikipedia"),
            "lexicon_lang": ll_rev.get(v_ll.get(), "auto"),
            "web_search_engine": se_rev.get(v_se.get(), "google"),
            "web_search_custom_url": v_se_url.get().strip() or "https://www.google.com/search?q={query}",
        }

    return collect


def add_speech_tab(app, t_sp, s, c, bool_vars, speech_vars, lbl_kw, chk_kw):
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




def add_dictation_polish_controls(frame, s, c, bool_vars, speech_vars, lbl_kw, chk_kw, start_row: int):
    """Ergänzt die 3.1.0-Optionen für Diktat → KI-Feinschliff im Reiter Sprache & Diktat."""
    from .dictation_polish import POLISH_MODE_LABELS

    bv = bool_vars["dictation_ai_polish"] = tk.BooleanVar(
        value=bool(s.get("dictation_ai_polish", False)))
    tk.Checkbutton(
        frame, text=tr("Nach Diktat automatisch KI-Feinschliff öffnen"),
        variable=bv, **chk_kw,
    ).grid(row=start_row, column=0, columnspan=2, sticky="w", pady=(10, 3))

    pm_labels = {k: tr(POLISH_MODE_LABELS[k]) for k in POLISH_MODE_ORDER}
    pm_rev = {v: k for k, v in pm_labels.items()}
    cur = s.get("dictation_polish_mode", "clean")
    v_pm = tk.StringVar(value=pm_labels.get(cur, pm_labels["clean"]))
    speech_vars["dictation_polish_mode"] = (v_pm, pm_rev)
    tk.Label(frame, text=tr("Standard-Modus für Diktat-Feinschliff:"), **lbl_kw).grid(
        row=start_row + 1, column=0, sticky="w", pady=4)
    om = tk.OptionMenu(frame, v_pm, *pm_labels.values())
    style_opt(om, c)
    om.grid(row=start_row + 1, column=1, sticky="ew", padx=(10, 0), pady=4)
