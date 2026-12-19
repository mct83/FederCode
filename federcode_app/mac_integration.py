# -*- coding: utf-8 -*-
"""
mac_integration.py – macOS-Besonderheiten (auf Windows/Linux passiert hier nichts).

  * App-Menü „FederCode“ (ganz links neben dem Apfel) mit „Über FederCode“;
    „Einstellungen …“ (⌘,) und „Beenden“ (⌘Q) baut macOS dort selbst ein –
    wir hängen nur unsere Funktionen daran (::tk::mac::ShowPreferences, ::tk::mac::Quit).
  * Dateien öffnen über das Dock-Symbol oder im Finder „Öffnen mit → FederCode“:
    macOS schickt sie an ::tk::mac::OpenDocument. (Echtes Drag & Drop ins Fenster
    geht auf dem Mac nur mit Zusatzbibliotheken wie tkinterdnd2 – nicht Standard.)
Schnittstelle:
    is_aqua(root) -> bool                 – läuft Tk mit der Mac-Oberfläche?
    add_app_menu(app, menüleiste)         – VOR allen anderen Menüs aufrufen
    install_handlers(app) -> bool         – Einstellungen/Beenden/Datei öffnen verbinden
    MAC_OPEN_HINT                         – Hilfetext (Menü Hilfe auf dem Mac)
Erwartet in app: root, show_about(), open_settings(), on_close(), open_dropped(pfade),
                 show_help().
"""

import tkinter as tk

from . import crash_guard
from .i18n import N_, tr

MAC_OPEN_HINT = N_(
    "Dateien in FederCode öffnen (Mac):\n\n"
    "• Datei auf das FederCode-Symbol im Dock ziehen\n"
    "• im Finder: Rechtsklick → „Öffnen mit“ → FederCode\n"
    "• oder ⌘O im Programm\n\n"
    "Direktes Hineinziehen ins Fenster ist auf dem Mac ohne Zusatzbibliothek "
    "nicht möglich.")


def is_aqua(root) -> bool:
    try:
        return root.tk.call("tk", "windowingsystem") == "aqua"
    except tk.TclError:
        return False


def add_app_menu(app, bar) -> bool:
    if not is_aqua(app.root):
        return False
    menu = tk.Menu(bar, name="apple", tearoff=0)   # Name "apple" = App-Menü von macOS
    menu.add_command(label=tr("Über FederCode"), command=app.show_about)
    menu.add_separator()
    bar.add_cascade(menu=menu)
    return True


def install_handlers(app) -> bool:
    root = app.root
    if not is_aqua(root):
        return False
    g = lambda f: crash_guard.guarded(root, f)   # Fehler dürfen mainloop() nicht beenden
    root.createcommand("tk::mac::ShowPreferences", g(app.open_settings))
    root.createcommand("tk::mac::Quit", g(app.on_close))
    root.createcommand("tk::mac::ShowHelp", g(app.show_help))
    root.createcommand("::tk::mac::OpenDocument", g(lambda *paths: app.open_dropped(list(paths))))
    return True
