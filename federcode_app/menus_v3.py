# -*- coding: utf-8 -*-
"""
menus_v3.py – Menüs, Tastenkürzel und Kontextmenü-Einträge für FederCode 3.0.0.

Zweck:     Hält menus.py und clipboard_actions.py kompakt unter 300 Zeilen, indem
           alle 3.0.0-Einträge (KI-Assistent, Lexikon, Befehlspalette, Textbausteine,
           Emoji-Auswahl, Plug-ins, Web-Link öffnen) hier sauber gebündelt werden.
Schnittstelle:
    add_edit_v3_items(app, edit_menu)
    add_view_v3_items(app, view_menu)
    add_extras_v3_items(app, extras_menu)
    rebuild_plugins_menu(app)
    bind_v3_shortcuts(app)
    add_v3_context_items(app, menu, index, has_sel)
Benutzt von: menus.py, clipboard_actions.py, v3_wiring.py.
"""

import tkinter as tk

from .ai_actions import AI_PRESETS
from . import menus_v33
from .i18n import tr
from .links import url_at_index
from .web_search import search_engine_short_name
from .platform_keys import IS_MAC
from .platform_keys import accel as accel_text
from .platform_keys import key_seq


def _cmd(menu, label, command, accel=None):
    menu.add_command(label=label, command=command, accelerator=accel_text(accel or ""))


def add_file_print_items(app, file_menu: tk.Menu):
    """Ergänzt das Datei-Menü um Drucken (Strg+P) und PDF-Export (3.2.0)."""
    file_menu.add_separator()
    _cmd(file_menu, tr("Drucken …"), app.print_document, "Strg+P")
    _cmd(file_menu, tr("Als PDF exportieren …"), app.export_pdf)


def add_edit_v3_items(app, edit_menu: tk.Menu):
    edit_menu.add_separator()
    _cmd(edit_menu, tr("Emoji einfügen …"), app.open_emoji_picker, "Strg+Umschalt+E")


def add_view_v3_items(app, view_menu: tk.Menu):
    view_menu.add_checkbutton(
        label=tr("Tab-Modus aktivieren"),
        variable=app.vars["tabs_enabled"],
        command=app.toggle_tabs_mode,
    )
    view_menu.add_separator()
    _cmd(view_menu, tr("Befehlspalette …"), app.open_command_palette, "Strg+K")


def add_extras_v3_items(app, extras_menu: tk.Menu):
    extras_menu.add_separator()
    ai_menu = tk.Menu(extras_menu, tearoff=0)
    for key, label_key, _tmpl in AI_PRESETS:
        _cmd(ai_menu, tr(label_key), lambda k=key: app.run_ai_preset(k))
    ai_menu.add_separator()
    _cmd(ai_menu, tr("KI-Chat öffnen …"), app.open_ai_chat, "Strg+Alt+C")
    _cmd(ai_menu, tr("Diktat verfeinern …"), app.open_dictation_polish, "Strg+Umschalt+D")
    _cmd(ai_menu, tr("Freier Prompt …"), app.open_ai_prompt, "Strg+Alt+I")
    _cmd(ai_menu, tr("KI & MCP einrichten …"), lambda: app.open_settings(initial_tab=5))
    extras_menu.add_cascade(label=tr("KI-Assistent"), menu=ai_menu)

    _cmd(extras_menu, tr("Onlinesuche"), app.search_selection_online)
    _cmd(extras_menu, tr("Im Lexikon nachschlagen"), app.lookup_lexicon, "Strg+Alt+L")

    snip_menu = tk.Menu(extras_menu, tearoff=0)
    _cmd(snip_menu, tr("Textbaustein am Cursor einfügen"), app.expand_user_snippet, "Strg+Alt+B")
    _cmd(snip_menu, tr("Textbausteine verwalten …"), app.open_snippets_dialog)
    extras_menu.add_cascade(label=tr("Textbausteine"), menu=snip_menu)

    app.plugins_menu = tk.Menu(extras_menu, tearoff=0)
    extras_menu.add_cascade(label=tr("Plug-ins"), menu=app.plugins_menu)
    rebuild_plugins_menu(app)
    menus_v33.add_extras_v33_items(app, extras_menu)


def rebuild_plugins_menu(app):
    """Aktualisiert das Untermenü Extras → Plug-ins aus app._plugins."""
    menu = getattr(app, "plugins_menu", None)
    if menu is None:
        return
    menu.delete(0, "end")
    if not app.settings.get("plugins_enabled", True):
        menu.add_command(label=tr("(Plug-ins deaktiviert)"), state="disabled")
    else:
        entries = getattr(app, "_plugins", [])
        if not entries:
            menu.add_command(label=tr("(keine Plug-ins gefunden)"), state="disabled")
        else:
            for entry in entries:
                lbl = f"{entry.name} (!)" if entry.error else entry.name
                menu.add_command(label=lbl, command=lambda e=entry: app.execute_plugin(e))
    menu.add_separator()
    menu.add_command(label=tr("Plug-ins neu laden"), command=app.reload_plugins)
    menu.add_command(label=tr("Beispiel-Plug-in anlegen"), command=app.create_example_user_plugin)


def bind_v3_shortcuts(app):
    """Bindet alle konfliktfreien 3.0.0-Tastenkürzel (ohne QWERTZ-AltGr-Kollision!)."""
    r, t = app.root, app.text
    keys = {
        "<Control-k>": app.open_command_palette,
        "<Control-K>": app.open_command_palette,
        "<Control-Shift-E>": app.open_emoji_picker,
        "<Control-Shift-e>": app.open_emoji_picker,
        "<Control-Shift-D>": app.open_dictation_polish,
        "<Control-Shift-d>": app.open_dictation_polish,
        "<Control-Alt-i>": app.open_ai_prompt,
        "<Control-Alt-l>": app.lookup_lexicon,
        "<Control-Alt-b>": app.expand_user_snippet,
        "<Control-p>": app.print_document,
    }
    for seq, func in keys.items():
        r.bind(key_seq(seq), lambda e, f=func: (f(), "break")[1])
    click_seq = "<Command-Button-1>" if IS_MAC else "<Control-Button-1>"
    t.bind(click_seq, app.on_link_click, add="+")
    menus_v33.bind_v33_shortcuts(app)


def add_v3_context_items(app, menu: tk.Menu, index: str, has_sel: bool):
    """Ergänzt das Rechtsklick-Kontextmenü um Web-Link, Lexikon, KI-Assistent & Emoji."""
    if app.settings.get("detect_links", True):
        url = url_at_index(app.text, index)
        if url:
            menu.add_separator()
            menu.add_command(
                label=tr("Link im Browser öffnen"),
                command=lambda u=url: app.open_web_url(u),
            )
    menu.add_separator()
    eng_name = search_engine_short_name(app.settings.get("web_search_engine", "google"))
    menu.add_command(
        label=tr("Onlinesuche ({engine})", engine=eng_name),
        command=app.search_selection_online,
    )
    if app.settings.get("lexicon_enabled", True):
        menu.add_command(label=tr("Im Lexikon nachschlagen"), command=app.lookup_lexicon)
    ai_sub = tk.Menu(menu, tearoff=0)
    for key, label_key, _tmpl in AI_PRESETS:
        ai_sub.add_command(label=tr(label_key), command=lambda k=key: app.run_ai_preset(k))
    ai_sub.add_separator()
    ai_sub.add_command(label=tr("KI-Chat öffnen …"), command=app.open_ai_chat)
    ai_sub.add_command(label=tr("Diktat verfeinern …"), command=app.open_dictation_polish)
    ai_sub.add_command(label=tr("Freier Prompt …"), command=app.open_ai_prompt)
    menu.add_cascade(label=tr("KI-Assistent"), menu=ai_sub)
    if not app.read_only:
        menu.add_command(label=tr("Emoji einfügen …"), command=app.open_emoji_picker)
