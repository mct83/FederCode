# -*- coding: utf-8 -*-
"""
templates.py – Vorlagen-Generator für YAML, HTML, CSV, JSON und Markdown (3.3.0).

Zweck:     Erzeugt saubere Grundstrukturen (YAML-Header & Struktur, HTML5-Gerüst,
           CSV-Kopfzeile, JSON-Grundgerüst, Markdown-Dokument) zum manuellen Einfügen
           per Menü/Tastenkürzel/Befehlspalette oder optional automatisch bei neuer Datei.
Schnittstelle:
    TEMPLATE_ORDER, TEMPLATE_LABELS, NEW_TEMPLATE_LABELS
    render_template(kind) -> str
    insert_template_into_app(app, kind, replace_if_empty=False) -> bool
    maybe_apply_auto_template(app) -> bool
    open_template_dialog(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, file_actions.py, tab_actions.py, settings_tab_v33.py.
"""

import tkinter as tk
from datetime import date

from .window_utils import focus_after_map, style_toplevel
from .i18n import N_, tr
from .settings_tabs import style_btn

TEMPLATE_ORDER = ("yaml", "html", "csv", "json", "markdown")

TEMPLATE_LABELS = {
    "yaml": N_("YAML (Konfiguration & Liste)"),
    "html": N_("HTML5 (Grundgerüst)"),
    "csv": N_("CSV (Tabelle mit Kopfzeile)"),
    "json": N_("JSON (Grundstruktur)"),
    "markdown": N_("Markdown (Dokument)"),
}

NEW_TEMPLATE_LABELS = {
    "none": N_("Keine (leere Datei)"),
    **TEMPLATE_LABELS,
}

TEMPLATE_LANGS = {
    "yaml": "yaml",
    "html": "html",
    "csv": "plain",
    "json": "json",
    "markdown": "markdown",
}


def render_template(kind: str) -> str:
    """Liefert die Grundstruktur für den gewünschten Vorlagentyp."""
    today = date.today().isoformat()
    if kind == "yaml":
        return (
            "---\n"
            f"# Erstellt am {today}\n"
            "name: beispiel-projekt\n"
            'version: "1.0.0"\n'
            "aktiv: true\n"
            "einstellungen:\n"
            "  modus: standard\n"
            "  timeout: 30\n"
            "eintraege:\n"
            "  - id: 1\n"
            "    titel: Erster Eintrag\n"
            "  - id: 2\n"
            "    titel: Zweiter Eintrag\n"
        )
    if kind == "html":
        return (
            "<!DOCTYPE html>\n"
            '<html lang="de">\n'
            "<head>\n"
            '  <meta charset="UTF-8">\n'
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            "  <title>Neues Dokument</title>\n"
            "</head>\n"
            "<body>\n"
            "  <main>\n"
            "    <h1>Überschrift</h1>\n"
            "    <p>Inhalt hier einfügen.</p>\n"
            "  </main>\n"
            "</body>\n"
            "</html>\n"
        )
    if kind == "csv":
        return (
            "Name;Kategorie;Menge;Preis\n"
            "Artikel A;Standard;2;19,90\n"
            "Artikel B;Standard;1;9,50\n"
        )
    if kind == "json":
        return (
            "{\n"
            f'  "created": "{today}",\n'
            '  "name": "beispiel",\n'
            '  "enabled": true,\n'
            '  "items": []\n'
            "}\n"
        )
    if kind == "markdown":
        return (
            "# Titel\n\n"
            f"*Datum: {today}*\n\n"
            "## Überblick\n\n"
            "- Punkt 1\n"
            "- Punkt 2\n"
        )
    return ""


def insert_template_into_app(app, kind: str, replace_if_empty: bool = False) -> bool:
    """Fügt eine Vorlage am Cursor ein (oder füllt ein leeres Dokument)."""
    content = render_template(kind)
    if not content or app.read_only:
        return False
    cur = app.text.get("1.0", "end-1c")
    app.text.edit_separator()
    if replace_if_empty and not cur.strip():
        app.text.delete("1.0", "end")
        app.text.insert("1.0", content)
        app.text.mark_set("insert", "1.0")
    else:
        app.text.insert("insert", content)
    app.text.edit_separator()
    lang = TEMPLATE_LANGS.get(kind)
    if lang and not app.path and not app.manual_lang:
        app.manual_lang = lang
        app.update_language()
    return True


def maybe_apply_auto_template(app) -> bool:
    """Fügt bei aktivierter Einstellung automatisch die Standard-Vorlage ein."""
    if not app.settings.get("auto_template_on_new", False):
        return False
    kind = app.settings.get("default_new_template", "none")
    if kind not in TEMPLATE_ORDER:
        return False
    ok = insert_template_into_app(app, kind, replace_if_empty=True)
    if ok:
        app.set_dirty(False)
    return ok


def open_template_dialog(app) -> tk.Toplevel:
    """Öffnet den Vorlagen-Generator-Dialog mit Vorschau."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Vorlage einfügen"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("560x400")
    win.minsize(420, 300)

    body = tk.Frame(win, bg=c["panel_bg"])
    body.pack(fill="both", expand=True, padx=12, pady=(10, 6))

    lb = tk.Listbox(
        body, width=26, bg=c["bg"], fg=c["fg"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], relief="flat", highlightthickness=1,
        highlightbackground=c["border"], activestyle="none", exportselection=False,
    )
    lb.pack(side="left", fill="y", padx=(0, 8))
    for k in TEMPLATE_ORDER:
        lb.insert("end", tr(TEMPLATE_LABELS[k]))
    lb.selection_set(0)

    preview = tk.Text(
        body, bg=c["bg"], fg=c["fg"], relief="flat", highlightthickness=1,
        highlightbackground=c["border"], font=app.editor_font,
    )
    preview.pack(side="left", fill="both", expand=True)

    def _selected_kind() -> str:
        sel = lb.curselection()
        return TEMPLATE_ORDER[sel[0]] if sel else TEMPLATE_ORDER[0]

    def _update_preview(_event=None):
        preview.configure(state="normal")
        preview.delete("1.0", "end")
        preview.insert("1.0", render_template(_selected_kind()))
        preview.configure(state="disabled")

    def _do_insert(_event=None):
        kind = _selected_kind()
        if insert_template_into_app(app, kind, replace_if_empty=True):
            app.statusbar.show_message(tr("Vorlage eingefügt: {name}", name=kind.upper()))
        win.destroy()

    lb.bind("<<ListboxSelect>>", _update_preview)
    lb.bind("<Double-Button-1>", _do_insert)
    _update_preview()

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    b_ins = tk.Button(bar, text=tr("Einfügen"), width=12, command=_do_insert)
    b_can = tk.Button(bar, text=tr("Abbrechen"), width=12, command=win.destroy)
    style_btn(b_ins, c)
    style_btn(b_can, c)
    b_can.pack(side="right", padx=(6, 0))
    b_ins.pack(side="right")

    win.bind("<Return>", _do_insert)
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, focus_widget=lb)
    return win
