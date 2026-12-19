# -*- coding: utf-8 -*-
"""
menus.py – Menüleiste und Tastenkürzel.

Schnittstelle:
    build_menus(app)     – erzeugt die Menüleiste (auch bei Sprachwechsel erneut aufrufbar);
                           legt in app ab:
                           app.recent_menu, app.encoding_menu, app.newline_menu,
                           app.vars (dict mit tk.BooleanVar/StringVar für Häkchen)
    bind_shortcuts(app)  – alle Tastenkürzel (Liste auch in README.md)
    rebuild_recent(app)  – Untermenü „Zuletzt geöffnet“ neu füllen
Erwartet in app die Methoden aus file_actions.py, edit_actions.py, preview_actions.py, app.py.
Mac: Kürzel-Texte und Tastenfolgen werden über platform_keys.py auf ⌘ umgestellt,
das App-Menü kommt aus mac_integration.py.
"""

import os
import tkinter as tk
from tkinter import messagebox

from . import diff_open, mac_integration, menus_v3
from .speech_actions import SPEECH_MODES
from .spell_backend import SPELL_MODES
from .file_io import ENCODINGS
from .i18n import tr
from .platform_keys import IS_MAC
from .platform_keys import accel as accel_text
from .platform_keys import key_seq
from .themes import ALL_THEME_LABELS, ALL_THEME_ORDER, is_dark_theme


def _cmd(menu, label, command, accel=None):
    menu.add_command(label=label, command=command, accelerator=accel_text(accel or ""))


def build_menus(app):
    root, s = app.root, app.settings
    bar = tk.Menu(root)
    mac = mac_integration.add_app_menu(app, bar)   # nur Mac: App-Menü zuerst
    v = app.vars = {key: tk.BooleanVar(value=s[key]) for key in (
        "wrap", "line_numbers", "highlight_active_line", "syntax_highlight",
        "show_trailing_ws")}
    v["theme"] = tk.StringVar(value=s["theme"])
    v["dark"] = tk.BooleanVar(value=is_dark_theme(s["theme"]))
    v["read_only"] = tk.BooleanVar(value=False)
    v["encoding"] = tk.StringVar(value="utf-8")
    v["newline"] = tk.StringVar(value=s["default_newline"])
    v["preview_live"] = tk.BooleanVar(value=s["preview_live_unsaved"])
    v["tabs_enabled"] = tk.BooleanVar(value=s.get("tabs_enabled", True))
    v["show_tabs"] = tk.BooleanVar(value=s["show_tabs"])
    v["markdown_preview"] = tk.BooleanVar(value=s["markdown_preview_enabled"])
    v["spellcheck"] = tk.BooleanVar(value=False)       # echter Zustand: spell_actions
    v["spell_lang"] = tk.StringVar(value=s["spell_lang"])
    v["speech_mode"] = tk.StringVar(value=s["speech_mode"])
    v["speech_lang"] = tk.StringVar(value=s["speech_lang"])

    m = tk.Menu(bar, tearoff=0)
    _cmd(m, tr("Neu"), app.new_file, "Strg+N")
    _cmd(m, tr("Neuer Tab"), app.new_tab, "Strg+T")
    _cmd(m, tr("Tab schließen"), app.close_tab, "Strg+W")
    _cmd(m, tr("Öffnen …"), app.open_file, "Strg+O")
    app.recent_menu = tk.Menu(m, tearoff=0)
    m.add_cascade(label=tr("Zuletzt geöffnet"), menu=app.recent_menu)
    m.add_separator()
    _cmd(m, tr("Speichern"), app.save_file, "Strg+S")
    _cmd(m, tr("Speichern unter …"), app.save_file_as, "Strg+Umschalt+S")
    menus_v3.add_file_print_items(app, m)
    m.add_separator()
    app.encoding_menu = tk.Menu(m, tearoff=0)
    app.encoding_menu.add_command(label=tr("Kodierung beim Speichern:"), state="disabled")
    for key, (_c, _b, label) in ENCODINGS.items():
        app.encoding_menu.add_radiobutton(label=tr(label), value=key, variable=v["encoding"],
                                          command=lambda k=key: app.set_save_encoding(k))
    app.encoding_menu.add_separator()
    reload_menu = tk.Menu(app.encoding_menu, tearoff=0)
    for key, (_c, _b, label) in ENCODINGS.items():
        reload_menu.add_command(label=tr(label), command=lambda k=key: app.reload_with_encoding(k))
    app.encoding_menu.add_cascade(label=tr("Neu laden als …"), menu=reload_menu)
    m.add_cascade(label=tr("Kodierung"), menu=app.encoding_menu)
    app.newline_menu = tk.Menu(m, tearoff=0)
    for key, label in (("CRLF", tr("CRLF – Windows")), ("LF", tr("LF – Linux/macOS")),
                       ("CR", tr("CR – altes Mac-Format"))):
        app.newline_menu.add_radiobutton(label=label, value=key, variable=v["newline"],
                                         command=lambda k=key: app.set_newline(k))
    m.add_cascade(label=tr("Zeilenende"), menu=app.newline_menu)
    if not mac:   # Mac: „Beenden“ (⌘Q) steht im App-Menü
        m.add_separator()
        _cmd(m, tr("Beenden"), app.on_close, "Alt+F4")
    bar.add_cascade(label=tr("Datei"), menu=m)

    m = tk.Menu(bar, tearoff=0)
    _cmd(m, tr("Rückgängig"), app.undo, "Strg+Z")
    _cmd(m, tr("Wiederholen"), app.redo, "Strg+Y")
    m.add_separator()
    for label, event, accel in ((tr("Ausschneiden"), "<<Cut>>", "Strg+X"),
                                (tr("Kopieren"), "<<Copy>>", "Strg+C"),
                                (tr("Einfügen"), "<<Paste>>", "Strg+V"),
                                (tr("Alles markieren"), "<<SelectAll>>", "Strg+A")):
        _cmd(m, label, lambda ev=event: app.text.event_generate(ev), accel)
    m.add_separator()
    _cmd(m, tr("Suchen …"), lambda: app.findbar.show(), "Strg+F")
    _cmd(m, tr("Ersetzen …"), lambda: app.findbar.show(replace=True), "Strg+H")
    _cmd(m, tr("Weitersuchen"), lambda: app.findbar.find(), "F3")
    _cmd(m, tr("Rückwärts suchen"), lambda: app.findbar.find(True), "Umschalt+F3")
    _cmd(m, tr("Gehe zu Zeile …"), app.goto_line, "Strg+G")
    _cmd(m, tr("Zur passenden Klammer / zum Tag"), app.jump_to_match, "Strg+M")
    bm_menu = tk.Menu(m, tearoff=0)
    _cmd(bm_menu, tr("Setzen / Entfernen"), app.toggle_bookmark, "Strg+F2")
    _cmd(bm_menu, tr("Nächstes Lesezeichen"), app.next_bookmark, "F2")
    _cmd(bm_menu, tr("Vorheriges Lesezeichen"), app.prev_bookmark, "Umschalt+F2")
    bm_menu.add_separator()
    _cmd(bm_menu, tr("Alle entfernen"), app.clear_bookmarks)
    m.add_cascade(label=tr("Lesezeichen"), menu=bm_menu)
    m.add_separator()
    _cmd(m, tr("Kommentar ein/aus"), app.toggle_comment, "Strg+/")
    _cmd(m, tr("Zeile duplizieren"), app.duplicate_line, "Strg+D")
    _cmd(m, tr("Einrücken"), app.on_tab, "Tab")
    _cmd(m, tr("Ausrücken"), app.on_shift_tab, "Umschalt+Tab")
    menus_v3.add_edit_v3_items(app, m)
    bar.add_cascade(label=tr("Bearbeiten"), menu=m)

    m = tk.Menu(bar, tearoff=0)
    for key, label in (("wrap", tr("Zeilenumbruch")), ("line_numbers", tr("Zeilennummern")),
                       ("highlight_active_line", tr("Aktive Zeile hervorheben")),
                       ("syntax_highlight", tr("Syntax-Hervorhebung")),
                       ("show_trailing_ws", tr("Leerzeichen am Zeilenende zeigen"))):
        m.add_checkbutton(label=label, variable=v[key],
                          command=lambda k=key: app.toggle_setting(k))
    m.add_checkbutton(label=tr("Tab-Leiste anzeigen"), variable=v["show_tabs"],
                      command=app.toggle_tabs)
    theme_menu = tk.Menu(m, tearoff=0)
    for key in ALL_THEME_ORDER:
        theme_menu.add_radiobutton(label=tr(ALL_THEME_LABELS[key]), value=key, variable=v["theme"],
                                   command=lambda k=key: app.set_theme(k))
    m.add_cascade(label=tr("Design"), menu=theme_menu)
    m.add_checkbutton(label=tr("Dark Mode"), variable=v["dark"], command=app.toggle_dark_mode)
    m.add_checkbutton(label=tr("Schreibschutz (nur lesen)"), variable=v["read_only"],
                      command=lambda: app.set_read_only(v["read_only"].get()))
    m.add_separator()
    _cmd(m, tr("Schrift größer"), lambda: app.zoom(1), "Strg++")
    _cmd(m, tr("Schrift kleiner"), lambda: app.zoom(-1), "Strg+-")
    _cmd(m, tr("Schrift normal"), lambda: app.zoom(0), "Strg+0")
    m.add_separator()
    if not mac:   # Mac: „Einstellungen …“ (⌘,) steht im App-Menü
        _cmd(m, tr("Einstellungen …"), app.open_settings)
    _cmd(m, tr("Einstellungen zurücksetzen …"), app.reset_all_settings)
    menus_v3.add_view_v3_items(app, m)
    bar.add_cascade(label=tr("Ansicht"), menu=m)

    m = tk.Menu(bar, tearoff=0)
    fmt_menu = tk.Menu(m, tearoff=0)
    _cmd(fmt_menu, tr("JSON formatieren"), app.format_json, "Strg+Alt+J")
    _cmd(fmt_menu, tr("JSON minifizieren"), app.minify_json)
    _cmd(fmt_menu, tr("JSON prüfen"), app.validate_json)
    fmt_menu.add_separator()
    _cmd(fmt_menu, tr("XML formatieren"), app.format_xml, "Strg+Alt+X")
    _cmd(fmt_menu, tr("XML minifizieren"), app.minify_xml)
    _cmd(fmt_menu, tr("XML prüfen"), app.validate_xml)
    m.add_cascade(label=tr("JSON / XML"), menu=fmt_menu)
    txt_menu = tk.Menu(m, tearoff=0)
    _cmd(txt_menu, tr("GROSSBUCHSTABEN"), app.text_upper)
    _cmd(txt_menu, tr("kleinbuchstaben"), app.text_lower)
    _cmd(txt_menu, tr("Titel-Schreibweise"), app.text_title)
    txt_menu.add_separator()
    _cmd(txt_menu, tr("Leerzeilen entfernen"), app.text_remove_blank_lines)
    _cmd(txt_menu, tr("Zeilen sortieren (A → Z)"), app.text_sort_asc)
    _cmd(txt_menu, tr("Zeilen sortieren (Z → A)"), app.text_sort_desc)
    _cmd(txt_menu, tr("Doppelte Zeilen entfernen"), app.text_remove_duplicates)
    txt_menu.add_separator()
    _cmd(txt_menu, tr("Base64 kodieren"), app.text_base64_encode)
    _cmd(txt_menu, tr("Base64 dekodieren"), app.text_base64_decode)
    _cmd(txt_menu, tr("URL kodieren"), app.text_url_encode)
    _cmd(txt_menu, tr("URL dekodieren"), app.text_url_decode)
    m.add_cascade(label=tr("Text-Werkzeuge"), menu=txt_menu)
    _cmd(m, tr("Textstatistik …"), app.show_text_stats)
    _cmd(m, tr("Klammern prüfen"), app.check_brackets)
    m.add_separator()
    _cmd(m, tr("Dateien vergleichen …"), lambda: diff_open.compare_files(app))
    m.add_separator()
    _cmd(m, tr("Vorschau im Browser"), app.preview_in_browser, "Strg+Umschalt+P")
    m.add_checkbutton(label=tr("Vorschau: auch ungespeicherte Änderungen zeigen"),
                      variable=v["preview_live"], command=app.toggle_preview_live)
    m.add_checkbutton(label=tr("Markdown-Vorschau aktivieren"),
                      variable=v["markdown_preview"], command=app.toggle_markdown_preview)
    _cmd(m, tr("Vorschau beenden"), app.stop_preview)
    menus_v3.add_extras_v3_items(app, m)
    _speech_menus(app, m, v)
    bar.add_cascade(label=tr("Extras"), menu=m)

    m = tk.Menu(bar, tearoff=0)
    _cmd(m, tr("Hilfe anzeigen"), app.show_help, "F1")
    _cmd(m, tr("Tastenkürzel"), app.show_shortcuts)
    _cmd(m, tr("Änderungsprotokoll"), app.show_changelog)
    m.add_separator()
    if mac:
        _cmd(m, tr("Dateien öffnen auf dem Mac …"), lambda: messagebox.showinfo(
            tr("Dateien öffnen"), tr(mac_integration.MAC_OPEN_HINT), parent=root))
    else:
        _cmd(m, tr("Über FederCode"), app.show_about)
    bar.add_cascade(label=tr("Hilfe"), menu=m)
    root.config(menu=bar)
    rebuild_recent(app)


def _speech_menus(app, m, v):
    """Rechtschreibung und Diktat (Extras). Nur Windows; Mac: Hinweis zum System-Diktat."""
    app.spell_menu = tk.Menu(m, tearoff=0)
    for key, label in SPELL_MODES.items():
        app.spell_menu.add_radiobutton(label=tr(label), value=key, variable=v["spell_lang"],
                                       command=lambda k=key: app.set_spell_mode(k))
    if app.spell_available():
        m.add_separator()
        m.add_checkbutton(label=tr("Rechtschreibprüfung"), variable=v["spellcheck"],
                          accelerator=accel_text("F7"),
                          command=app.toggle_spell)
        m.add_cascade(label=tr("Rechtschreib-Sprache"), menu=app.spell_menu)
    if app.speech_available():
        m.add_separator()
        _cmd(m, tr("Diktat starten / beenden"), app.toggle_dictation, "F9")
        mode_menu = tk.Menu(m, tearoff=0)
        for key, label in SPEECH_MODES.items():
            mode_menu.add_radiobutton(label=tr(label), value=key, variable=v["speech_mode"],
                                      command=lambda k=key: app.set_speech_mode(k))
        m.add_cascade(label=tr("Diktat-Methode"), menu=mode_menu)
        lang_menu = tk.Menu(m, tearoff=0)
        for key in ("de-DE", "en-US"):
            lang_menu.add_radiobutton(label=tr(SPELL_MODES[key]), value=key,
                                      variable=v["speech_lang"],
                                      command=lambda k=key: app.set_speech_lang(k))
        m.add_cascade(label=tr("Diktat-Sprache (klassisch)"), menu=lang_menu)
        _cmd(m, tr("Diktat → KI-Feinschliff …"), app.open_dictation_polish, "Strg+Umschalt+D")
    elif IS_MAC:
        m.add_separator()
        _cmd(m, tr("Diktat (macOS) …"), app.toggle_dictation)
        _cmd(m, tr("Diktat → KI-Feinschliff …"), app.open_dictation_polish, "Strg+Umschalt+D")


def rebuild_recent(app):
    menu = app.recent_menu
    menu.delete(0, "end")
    recent = [p for p in app.settings["recent_files"] if os.path.isfile(p)]
    if not recent:
        menu.add_command(label=tr("(leer)"), state="disabled")
        return
    for i, path in enumerate(recent, 1):
        menu.add_command(label=f"{i}  {path}", command=lambda p=path: app.open_path(p))
    menu.add_separator()
    menu.add_command(label=tr("Liste leeren"), command=app.clear_recent)


def bind_shortcuts(app):
    r, t, fb = app.root, app.text, app.findbar
    keys = {
        "<Control-n>": lambda e: app.new_file(), "<Control-o>": lambda e: app.open_file(),
        "<Control-s>": lambda e: app.save_file(),
        "<Control-Shift-S>": lambda e: app.save_file_as(),
        "<Control-f>": lambda e: fb.show(), "<Control-h>": lambda e: fb.show(replace=True),
        "<F3>": lambda e: fb.find(), "<Shift-F3>": lambda e: fb.find(True),
        "<Control-g>": app.goto_line, "<Control-plus>": lambda e: app.zoom(1),
        "<Control-equal>": lambda e: app.zoom(1), "<Control-minus>": lambda e: app.zoom(-1),
        "<Control-KP_Add>": lambda e: app.zoom(1),
        "<Control-KP_Subtract>": lambda e: app.zoom(-1), "<Control-0>": lambda e: app.zoom(0),
        "<Control-Shift-P>": app.preview_in_browser, "<Control-P>": app.preview_in_browser,
        "<F12>": app.preview_in_browser, "<F1>": app.show_help,
        "<F7>": app.toggle_spell, "<F9>": app.toggle_dictation,
        "<Control-t>": app.new_tab, "<Control-w>": app.close_tab,
        "<Control-Tab>": app.next_tab, "<Control-Shift-Tab>": app.prev_tab,
        "<Control-ISO_Left_Tab>": app.prev_tab,
        "<Control-Alt-j>": app.format_json, "<Control-Alt-x>": app.format_xml,
        "<Control-F2>": app.toggle_bookmark, "<F2>": app.next_bookmark,
        "<Shift-F2>": app.prev_bookmark,
    }
    # Feststelltaste: Strg+S kommt dann als "Control-S" an -> auch große Buchstaben binden
    for seq in list(keys):
        if len(seq) == len("<Control-x>") and seq[-2].islower():
            keys.setdefault(seq[:-2] + seq[-2].upper() + ">", keys[seq])
    for seq, func in keys.items():
        r.bind(key_seq(seq), lambda e, f=func: (f(e), "break")[1])
    # Diese Kürzel gehören direkt ins Textfeld (überschreiben Tk-Standards):
    text_keys = {
        "<Control-z>": app.undo, "<Control-y>": app.redo, "<Control-Z>": app.redo,
        "<Control-slash>": app.toggle_comment, "<Control-numbersign>": app.toggle_comment,
        "<Control-d>": app.duplicate_line, "<Control-m>": app.jump_to_match,
        "<Return>": app.on_return, "<Tab>": app.on_tab, "<Shift-Tab>": app.on_shift_tab,
        "<Control-o>": lambda e: (app.open_file(), "break")[1],
        "<Control-h>": lambda e: (fb.show(replace=True), "break")[1],
    }
    if r.tk.call("tk", "windowingsystem") == "x11":
        text_keys["<ISO_Left_Tab>"] = app.on_shift_tab
    for seq, func in text_keys.items():
        t.bind(key_seq(seq), func)
    # Auf macOS bleibt Strg+Leertaste unverändert (⌘+Leertaste ist Spotlight)
    t.bind("<Control-space>", app.trigger_completion)
    t.bind("<KeyRelease>", app.on_cursor_moved, add="+")
    t.bind("<ButtonRelease-1>", app.on_cursor_moved, add="+")
    menus_v3.bind_v3_shortcuts(app)
