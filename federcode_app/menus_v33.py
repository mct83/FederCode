# -*- coding: utf-8 -*-
"""
menus_v33.py – Menüs, Tastenkürzel & Befehlspaletten-Einträge für FederCode 3.3.0.

Zweck:     Bündelt alle Menüeinträge, konfliktfreien Tastenkürzel und Einträge der
           Befehlspalette für die 9 neuen 3.3.0-Funktionen, damit menus.py und
           menus_v3.py kompakt unter 300 Zeilen bleiben.
Schnittstelle:
    add_extras_v33_items(app, extras_menu)
    rebuild_external_tools_menu(app)
    bind_v33_shortcuts(app)
    bind_external_tool_shortcuts(app)
    v33_palette_commands(app) -> list[tuple[str, str, str, callable]]
Benutzt von: menus_v3.py, command_palette.py, v33_wiring.py.
"""

import tkinter as tk

from .i18n import tr
from .platform_keys import accel as accel_text
from .platform_keys import key_seq

_FORBIDDEN_ALTGR = {"e", "q", "7", "8", "9", "0", "m"}


def _cmd(menu, label, command, accel=None):
    menu.add_command(label=label, command=command, accelerator=accel_text(accel or ""))


def add_extras_v33_items(app, extras_menu: tk.Menu):
    """Ergänzt das Extras-Menü um alle 9 neuen 3.3.0-Funktionen."""
    extras_menu.add_separator()
    _cmd(extras_menu, tr("Offene Tabs vergleichen …"), app.compare_open_tabs)
    _cmd(extras_menu, tr("Mit Zwischenablage vergleichen"), app.compare_with_clipboard)
    extras_menu.add_separator()
    _cmd(extras_menu, tr("CSV-/Tabellen-Helfer …"), app.open_csv_helper)
    _cmd(extras_menu, tr("Vorlage einfügen …"), app.open_template_dialog, "Strg+Alt+N")
    _cmd(extras_menu, tr("Generatoren (Passwort/UUID/Hash) …"), app.open_generators_dialog)
    _cmd(extras_menu, tr("Regex-Tester & Live-Matcher …"), app.open_regex_tester)
    _cmd(extras_menu, tr("Datenschutz-Anonymisierer …"), app.open_anonymizer_dialog)

    fold_menu = tk.Menu(extras_menu, tearoff=0)
    _cmd(fold_menu, tr("Block falten / entfalten"), app.toggle_code_fold, "Strg+Alt+F")
    _cmd(fold_menu, tr("Alle Blöcke entfalten"), app.unfold_all_code, "Strg+Alt+Umschalt+F")
    extras_menu.add_cascade(label=tr("Code-Folding"), menu=fold_menu)

    wh_menu = tk.Menu(extras_menu, tearoff=0)
    _cmd(wh_menu, tr("Webhook jetzt senden"), app.send_webhook_now)
    _cmd(wh_menu, tr("Webhook & Home Assistant …"), app.open_webhook_dialog)
    extras_menu.add_cascade(label=tr("Webhook & Home Assistant"), menu=wh_menu)

    app.external_tools_menu = tk.Menu(extras_menu, tearoff=0)
    extras_menu.add_cascade(label=tr("Externe Werkzeuge"), menu=app.external_tools_menu)
    rebuild_external_tools_menu(app)


def rebuild_external_tools_menu(app):
    """Aktualisiert das Untermenü Extras → Externe Werkzeuge aus den Einstellungen."""
    menu = getattr(app, "external_tools_menu", None)
    if menu is None:
        return
    menu.delete(0, "end")
    tools = app.settings.get("external_tools", [])
    if not tools:
        menu.add_command(label=tr("(keine externen Werkzeuge konfiguriert)"), state="disabled")
    else:
        for tool in tools:
            _cmd(
                menu,
                tool["name"],
                lambda t=dict(tool): app.run_configured_external_tool(t),
                tool.get("shortcut") or None,
            )
    menu.add_separator()
    menu.add_command(label=tr("Externe Werkzeuge verwalten …"), command=app.open_external_tools_dialog)


def _parse_user_shortcut(raw: str) -> str | None:
    """Wandelt z. B. 'Strg+Alt+T' oder '<Control-Alt-t>' sicher in eine Tk-Sequenz um."""
    s = (raw or "").strip()
    if not s:
        return None
    if s.startswith("<") and s.endswith(">"):
        seq = s
    else:
        parts = [p.strip() for p in s.replace("Ctrl+", "Control+").replace("Strg+", "Control+")
                 .replace("Umschalt+", "Shift+").split("+") if p.strip()]
        if not parts:
            return None
        key = parts[-1]
        mods = parts[:-1]
        if "Control" in mods and "Alt" in mods and key.lower() in _FORBIDDEN_ALTGR:
            return None
        if len(key) == 1 and "Shift" not in mods:
            key = key.lower()
        seq = "<" + "-".join([*mods, key]) + ">"
    return key_seq(seq)


def bind_external_tool_shortcuts(app):
    """Bindet optionale Tastenkürzel für konfigurierte externe Werkzeuge."""
    prev = getattr(app, "_ext_tool_bindings", [])
    for seq in prev:
        try:
            app.root.unbind(seq)
        except tk.TclError:
            pass
    bound = []
    for tool in app.settings.get("external_tools", []):
        seq = _parse_user_shortcut(tool.get("shortcut", ""))
        if not seq:
            continue
        try:
            app.root.bind(seq, lambda e, t=dict(tool): (app.run_configured_external_tool(t), "break")[1])
            bound.append(seq)
        except tk.TclError:
            pass
    app._ext_tool_bindings = bound


def bind_v33_shortcuts(app):
    """Bindet alle konfliktfreien 3.3.0-Tastenkürzel (keine QWERTZ-AltGr-Kollision!)."""
    r = app.root
    keys = {
        "<Control-Alt-c>": app.open_ai_chat,
        "<Control-Alt-n>": app.open_template_dialog,
        "<Control-Alt-f>": app.toggle_code_fold,
        "<Control-Alt-Shift-F>": app.unfold_all_code,
        "<Control-Alt-Shift-f>": app.unfold_all_code,
    }
    for seq, func in keys.items():
        r.bind(key_seq(seq), lambda e, f=func: (f(), "break")[1])
    bind_external_tool_shortcuts(app)


def v33_palette_commands(app) -> list[tuple[str, str, str, object]]:
    """Liefert alle 3.3.0-Befehle (inkl. konfigurierter externer Werkzeuge) für Strg+K."""
    ext = tr("Extras")
    cmds = [
        (tr("KI-Assistent"), tr("KI-Chat öffnen …"), "Strg+Alt+C", app.open_ai_chat),
        (ext, tr("Onlinesuche"), "", app.search_selection_online),
        (ext, tr("Offene Tabs vergleichen …"), "", app.compare_open_tabs),
        (ext, tr("Mit Zwischenablage vergleichen"), "", app.compare_with_clipboard),
        (ext, tr("CSV-/Tabellen-Helfer …"), "", app.open_csv_helper),
        (ext, tr("Vorlage einfügen …"), "Strg+Alt+N", app.open_template_dialog),
        (ext, tr("Generatoren (Passwort/UUID/Hash) …"), "", app.open_generators_dialog),
        (ext, tr("Regex-Tester & Live-Matcher …"), "", app.open_regex_tester),
        (ext, tr("Datenschutz-Anonymisierer …"), "", app.open_anonymizer_dialog),
        (tr("Code-Folding"), tr("Block falten / entfalten"), "Strg+Alt+F", app.toggle_code_fold),
        (tr("Code-Folding"), tr("Alle Blöcke entfalten"), "Strg+Alt+Umschalt+F", app.unfold_all_code),
        (tr("Webhook & Home Assistant"), tr("Webhook jetzt senden"), "", app.send_webhook_now),
        (tr("Webhook & Home Assistant"), tr("Webhook & Home Assistant …"), "", app.open_webhook_dialog),
        (tr("Externe Werkzeuge"), tr("Externe Werkzeuge verwalten …"), "", app.open_external_tools_dialog),
    ]
    for tool in app.settings.get("external_tools", []):
        cmds.append((
            tr("Externe Werkzeuge"),
            tool["name"],
            tool.get("shortcut", ""),
            lambda t=dict(tool): app.run_configured_external_tool(t),
        ))
    return cmds
