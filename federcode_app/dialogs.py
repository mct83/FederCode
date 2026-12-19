# -*- coding: utf-8 -*-
"""
dialogs.py – Fenster „Einstellungen“, „Tastenkürzel“ und „Über“.

Zweck:     Stellt die Einstiegspunkte für Einstellungen (delegiert an settings_dialog.py),
           Tastenkürzel-Übersicht und Über-Dialog bereit.
Schnittstelle:
    open_settings(app)   – öffnet das Einstellungsfenster mit Reitern
    show_shortcuts(app)  – Liste aller Tastenkürzel (shortcut_rows(): Mac mit ⌘)
    show_about(app)
Erwartet in app: root, c (Farben), settings, apply_all_settings().
"""

from tkinter import messagebox

from . import APP_NAME, AUTHOR, VERSION, settings_dialog
from .i18n import N_, keys_text, tr
from .platform_keys import IS_MAC, mac_symbols

SHORTCUTS = (
    (N_("F1"), N_("Hilfe-Fenster (alle Funktionen erklärt)")),
    (N_("Strg+N / Strg+O / Strg+S"), N_("Neu / Öffnen / Speichern")),
    (N_("Strg+T / Strg+W"), N_("Neuer Tab / Tab schließen")),
    (N_("Strg+Tab / Strg+Umschalt+Tab"), N_("Nächster / vorheriger Tab")),
    (N_("Strg+Umschalt+S"), N_("Speichern unter")),
    (N_("Strg+P"), N_("Drucken (Druckansicht im Browser)")),
    (N_("Strg+F / Strg+H"), N_("Suchen / Ersetzen")),
    (N_("F3 / Umschalt+F3"), N_("Weitersuchen / rückwärts suchen")),
    (N_("Strg+F2"), N_("Lesezeichen setzen / entfernen")),
    (N_("F2 / Umschalt+F2"), N_("Nächstes / vorheriges Lesezeichen")),
    (N_("Strg+G"), N_("Gehe zu Zeile (auch 120:5 für Spalte)")),
    (N_("Strg+M"), N_("Zur passenden Klammer bzw. zum passenden HTML/XML-Tag")),
    (N_("Strg+/"), N_("Kommentar ein/aus (Zeile oder Auswahl)")),
    (N_("Strg+D"), N_("Zeile duplizieren")),
    (N_("Tab / Umschalt+Tab"), N_("Auswahl ein-/ausrücken")),
    (N_("Strg+Leertaste"), N_("Code-Vorschläge zeigen (Tab/Enter übernimmt)")),
    (N_("Strg+Z / Strg+Y"), N_("Rückgängig / Wiederholen")),
    (N_("Strg+Mausrad, Strg++ / Strg+-"), N_("Schrift größer / kleiner")),
    (N_("Strg+0"), N_("Schriftgröße zurücksetzen")),
    (N_("Klick auf Zeilennummer"), N_("ganze Zeile markieren")),
    (N_("Klick auf Kodierung/Zeilenende"), N_("(Statusleiste) umstellen")),
    (N_("Klick auf Zähler (Statusleiste)"), N_("Wort- & Textstatistik öffnen")),
    (N_("Strg+Alt+J / Strg+Alt+X"), N_("JSON / XML formatieren")),
    (N_("Strg+Umschalt+P oder F12"), N_("Vorschau im Browser (HTML & Markdown, Live-Neuladen)")),
    (N_("Extras → Dateien vergleichen"), N_("Vergleichsfenster öffnen")),
    (N_("F7 / Umschalt+F7"), N_("(Vergleich) nächster / vorheriger Unterschied")),
    (N_("Strg+L / F5 / Esc"), N_("(Vergleich) Layout umschalten / aktualisieren / schließen")),
    (N_("F7 (Editor)"), N_("Rechtschreibprüfung ein/aus (Windows)")),
    (N_("F9"), N_("Diktat starten / beenden (Windows)")),
    (N_("Strg+K"), N_("Befehlspalette öffnen")),
    (N_("Strg+Umschalt+E"), N_("Emoji-Auswahl öffnen")),
    (N_("Strg+Alt+C"), N_("KI-Assistent: KI-Chat öffnen")),
    (N_("Strg+Alt+I"), N_("KI-Assistent: Freier Prompt")),
    (N_("Strg+Alt+L"), N_("Markiertes Wort im Lexikon nachschlagen")),
    (N_("Strg+Alt+B"), N_("Textbaustein-Kürzel am Cursor einfügen")),
    (N_("Strg+Klick auf Web-Link"), N_("Link im bevorzugten Browser öffnen")),
    (N_("Strg+Alt+N"), N_("Vorlage einfügen (YAML, HTML, CSV, JSON, Markdown)")),
    (N_("Strg+Alt+F"), N_("Code-Folding: Block falten / entfalten")),
    (N_("Strg+Alt+Umschalt+F"), N_("Code-Folding: Alle Blöcke entfalten")),
)


def shortcut_rows(mac: bool = IS_MAC):
    """Tastenkürzel-Liste; auf dem Mac mit ⌘ und ⇧ statt Strg und Umschalt
    (Vorschläge bleiben ⌃Leertaste/⌃Space, da ⌘+Leertaste Spotlight ist)."""
    rows = [(keys_text(tr(k)), tr(v)) for k, v in SHORTCUTS]
    if not mac:
        return rows
    return [((k.replace("Strg+", "⌃").replace("Ctrl+", "⌃")
              if ("Leertaste" in k or "Space" in k) else mac_symbols(k)), v)
            for k, v in rows]


def show_shortcuts(app):
    rows = shortcut_rows()
    width = max(len(k) for k, _ in rows)
    lines = [f"{k.ljust(width)}   {v}" for k, v in rows]
    messagebox.showinfo(tr("Tastenkürzel"), "\n".join(lines), parent=app.root)


def show_about(app):
    messagebox.showinfo(
        tr("Über {name}", name=APP_NAME),
        tr("{name} {version}\nvon {author}\n\n"
           "Leichter Editor für Text, Markdown, JSON, CSV, HTML/XML, Code und Skripte.\n"
           "Python + tkinter, keine Zusatzbibliotheken.",
           name=APP_NAME, version=VERSION, author=AUTHOR), parent=app.root)


def open_settings(app, initial_tab: int = 0):
    """Delegiert an das modulare Einstellungsfenster in settings_dialog.py."""
    return settings_dialog.open_settings(app, initial_tab=initial_tab)
