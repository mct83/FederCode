# -*- coding: utf-8 -*-
"""
command_palette.py – Befehlspalette (Strg+K) mit Live-Suche über alle Aktionen (3.0.0).

Zweck:     Ermöglicht schnelles Auslösen von Editor-Befehlen, Themes, Text-/KI-Werkzeugen,
           Lexikon, Snippets, Emojis und geladenen Plug-ins rein per Tastatur.
Schnittstelle:
    collect_commands(app) -> list[(category, label, accel, callback)]
    filter_commands(commands, query) -> list[(category, label, accel, callback)]
    open_command_palette(app) -> tk.Toplevel
Benutzt von: v3_wiring.py, menus_v3.py.
"""

import tkinter as tk

from .ai_actions import AI_PRESETS
from .window_utils import focus_after_map, style_toplevel
from .i18n import tr
from .menus_v33 import v33_palette_commands
from .platform_keys import accel as accel_text
from .themes import THEME_LABELS, THEME_ORDER


def collect_commands(app) -> list[tuple[str, str, str, object]]:
    """Sammelt alle wichtigen Befehle als (Kategorie, Name, Kürzel, Callback)."""
    cmds = [
        (tr("Datei"), tr("Neu"), "Strg+N", app.new_file),
        (tr("Datei"), tr("Neuer Tab"), "Strg+T", app.new_tab),
        (tr("Datei"), tr("Tab schließen"), "Strg+W", app.close_tab),
        (tr("Datei"), tr("Öffnen …"), "Strg+O", app.open_file),
        (tr("Datei"), tr("Speichern"), "Strg+S", app.save_file),
        (tr("Datei"), tr("Speichern unter …"), "Strg+Umschalt+S", app.save_file_as),
        (tr("Datei"), tr("Drucken …"), "Strg+P", app.print_document),
        (tr("Datei"), tr("Als PDF exportieren …"), "", app.export_pdf),
        (tr("Bearbeiten"), tr("Suchen …"), "Strg+F", lambda: app.findbar.show()),
        (tr("Bearbeiten"), tr("Ersetzen …"), "Strg+H", lambda: app.findbar.show(replace=True)),
        (tr("Bearbeiten"), tr("Gehe zu Zeile …"), "Strg+G", app.goto_line),
        (tr("Bearbeiten"), tr("Lesezeichen setzen / entfernen"), "Strg+F2", app.toggle_bookmark),
        (tr("Bearbeiten"), tr("Nächstes Lesezeichen"), "F2", app.next_bookmark),
        (tr("Bearbeiten"), tr("Emoji einfügen …"), "Strg+Umschalt+E", app.open_emoji_picker),
        (tr("Ansicht"), tr("Einstellungen …"), "", app.open_settings),
        (tr("Ansicht"), tr("Vorschau im Browser"), "F12", app.preview_in_browser),
        (tr("Extras"), tr("Textstatistik …"), "", app.show_text_stats),
        (tr("Extras"), tr("JSON formatieren"), "Strg+Alt+J", app.format_json),
        (tr("Extras"), tr("XML formatieren"), "Strg+Alt+X", app.format_xml),
        (tr("Extras"), tr("GROSSBUCHSTABEN"), "", app.text_upper),
        (tr("Extras"), tr("kleinbuchstaben"), "", app.text_lower),
        (tr("Extras"), tr("Leerzeilen entfernen"), "", app.text_remove_blank_lines),
        (tr("Extras"), tr("Zeilen sortieren (A → Z)"), "", app.text_sort_asc),
        (tr("Extras"), tr("Doppelte Zeilen entfernen"), "", app.text_remove_duplicates),
        (tr("Extras"), tr("Base64 kodieren"), "", app.text_base64_encode),
        (tr("Extras"), tr("URL kodieren"), "", app.text_url_encode),
        (tr("Extras"), tr("Im Lexikon nachschlagen"), "Strg+Alt+L", app.lookup_lexicon),
        (tr("Extras"), tr("Textbausteine verwalten …"), "", app.open_snippets_dialog),
        (tr("Extras"), tr("Textbaustein am Cursor einfügen"), "Strg+Alt+B", app.expand_user_snippet),
        (tr("Extras"), tr("Plug-ins neu laden"), "", app.reload_plugins),
        (tr("Hilfe"), tr("Anleitung / Hilfe"), "F1", app.show_help),
        (tr("Hilfe"), tr("Tastenkürzel"), "", app.show_shortcuts),
    ]
    for key in THEME_ORDER:
        cmds.append((tr("Design"), tr(THEME_LABELS[key]), "", lambda k=key: app.set_theme(k)))
    for key, label_key, _tmpl in AI_PRESETS:
        cmds.append((tr("KI-Assistent"), tr(label_key), "", lambda k=key: app.run_ai_preset(k)))
    cmds.append((tr("KI-Assistent"), tr("Diktat → KI-Feinschliff …"), "Strg+Umschalt+D", app.open_dictation_polish))
    cmds.append((tr("KI-Assistent"), tr("Freier Prompt …"), "Strg+Alt+I", app.open_ai_prompt))
    if app.settings.get("plugins_enabled", True):
        for entry in getattr(app, "_plugins", []):
            if not entry.error and callable(entry.func):
                cmds.append((tr("Plug-ins"), entry.name, "", lambda e=entry: app.execute_plugin(e)))
    cmds.extend(v33_palette_commands(app))
    return cmds


def filter_commands(commands: list[tuple[str, str, str, object]], query: str):
    """Filtert Befehle per Mehrfach-Wort-Teilstring (Groß-/Kleinschreibung egal)."""
    tokens = [tok.lower() for tok in (query or "").split() if tok.strip()]
    if not tokens:
        return list(commands)
    out = []
    for item in commands:
        hay = f"{item[0]} {item[1]} {item[2]}".lower()
        if all(tok in hay for tok in tokens):
            out.append(item)
    return out


def open_command_palette(app) -> tk.Toplevel:
    """Öffnet die themegestylte Befehlspalette."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.withdraw()
    win.title(tr("Befehlspalette"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(640, 420)

    all_cmds = collect_commands(app)
    shown = [list(all_cmds)]

    v_query = tk.StringVar()
    entry = tk.Entry(
        win, textvariable=v_query, bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        highlightthickness=1, highlightbackground=c["active_border"], relief="flat",
        font=app.editor_font,
    )
    entry.pack(fill="x", padx=10, pady=(10, 6))

    frame = tk.Frame(win, bg=c["panel_bg"])
    frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    scroll = tk.Scrollbar(frame)
    scroll.pack(side="right", fill="y")
    lb = tk.Listbox(
        frame, bg=c["bg"], fg=c["fg"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], highlightthickness=1, highlightbackground=c["border"],
        relief="flat", activestyle="none", font=app.editor_font, yscrollcommand=scroll.set,
    )
    lb.pack(side="left", fill="both", expand=True)
    scroll.configure(command=lb.yview)

    def _refresh(*_):
        shown[0] = filter_commands(all_cmds, v_query.get())
        lb.delete(0, "end")
        for cat, lbl, acc, _cb in shown[0]:
            acc_str = f"   [{accel_text(acc)}]" if acc else ""
            lb.insert("end", f"{cat}: {lbl}{acc_str}")
        if shown[0]:
            lb.selection_set(0)
            lb.activate(0)

    def _run_selected(_event=None):
        sel = lb.curselection()
        if not sel or sel[0] >= len(shown[0]):
            return "break"
        cb = shown[0][sel[0]][3]
        win.destroy()
        app.root.after(10, cb)
        return "break"

    def _move(delta: int):
        if not shown[0]:
            return "break"
        sel = lb.curselection()
        idx = sel[0] if sel else 0
        nxt = max(0, min(len(shown[0]) - 1, idx + delta))
        lb.selection_clear(0, "end")
        lb.selection_set(nxt)
        lb.activate(nxt)
        lb.see(nxt)
        return "break"

    v_query.trace_add("write", _refresh)
    entry.bind("<Down>", lambda e: _move(1))
    entry.bind("<Up>", lambda e: _move(-1))
    entry.bind("<Return>", _run_selected)
    lb.bind("<Double-Button-1>", _run_selected)
    lb.bind("<Return>", _run_selected)
    win.bind("<Escape>", lambda e: win.destroy())

    _refresh()
    style_toplevel(win, app=app, width=780, height=560, focus_widget=entry)
    return win
