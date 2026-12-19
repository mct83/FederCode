# -*- coding: utf-8 -*-
"""
help_v34_de.py – Hilfe-Abschnitte für alle Neuerungen in FederCode 3.4.0 (Deutsch).

Zweck:     Erweitert help_de.py um die 3.4.0-Kapitel (KI-Chat & Immer im Vordergrund,
           Tab-Modus, Code-Folding-Pfeile, Windows-System-Design, Rechtsklick-Onlinesuche
           sowie ausführliche Anleitungen für Plug-ins & Externe Werkzeuge).
Schnittstelle:
    HELP_V34_DE – Liste von (id, titel, text), eingebunden von help_de.py.
"""

HELP_V34_DE = [
    ("v34_ai_chat", "KI-Chat & Fenster-Bedienung (3.4.0)", """• Interaktiver KI-Chat (Strg+Alt+C oder Extras → KI-Assistent → KI-Chat öffnen …):
  Führe beliebig viele Rückfragen nacheinander im selben Gesprächsverlauf.
• Editor-Kontext: Mit der Option „Aktuellen Editor-Text als Kontext mitgeben“ kennt die KI
  automatisch deine aktuelle Markierung (sonst das gesamte Dokument).
• Direkt ins Hauptfenster übernehmen: Per Klick auf „Gesamten Text ersetzen“, „Markierung
  ersetzen“, „Am Cursor einfügen“ (alles mit Strg+Z rückgängig machbar) oder „Als Diff
  vergleichen“ (öffnet das Vergleichsfenster gegen deinen aktuellen Text).
• Immer im Vordergrund: Unten links im KI-Chat und im KI-Antwortfenster lässt sich das
  Fenster jederzeit über anderen Fenstern fixieren (-topmost).
• Größere, mittig zentrierte Dialoge: Einstellungen (860×680), Hilfe (980×720), MCP-Dialog
  (840×620) und KI-Fenster öffnen mittig auf dem Bildschirm und sind frei vergrößerbar."""),

    ("v34_tabs_fold_theme", "Tab-Modus, Code-Folding-Pfeile & Windows-Design (3.4.0)", """• Tab-Modus aktivieren / deaktivieren (Ansicht → Tab-Modus aktivieren oder Einstellungen →
  Tabs & Dateien):
  – AN (Standard): Datei → Neu (Strg+N) und Datei → Öffnen (Strg+O) öffnen echte neue Tabs,
    ohne den ersten Tab zu überschreiben. Ist der aktuelle Tab komplett leer und unbenannt,
    wird er direkt genutzt; eine bereits offene Datei springt zu ihrem bestehenden Tab.
  – AUS: Reiner Einzelfenster-Modus ohne Tab-Leiste (Neu/Öffnen ersetzen das aktive Dokument).
• Klickbare Code-Folding-Pfeile (▾ / ▸): Bei Python- und JSON-Dateien erscheinen neben
  faltbaren Blöcken kleine Pfeile im Zeilennummern-Rand – ein Einzelklick klappt den Block
  auf oder zu. Unter Einstellungen → Editor jederzeit separat abschaltbar.
• Windows-System-Design & native Titelleiste: Unter Ansicht → Design und Einstellungen →
  Allgemein steht „Windows-System (Auto)“ bereit (erkennt Hell/Dunkel automatisch aus Windows
  bzw. macOS). Auf Windows 10/11 passt sich zusätzlich die Fenster-Titelleiste automatisch
  an dunkle und helle Designs an (abschaltbar unter Einstellungen → Allgemein)."""),

    ("v34_search_plugins", "Onlinesuche, Plug-ins & Externe Werkzeuge (3.4.0)", """• Rechtsklick → Onlinesuche: Markiere ein Wort oder einen Ausdruck (oder setze den Cursor auf
  ein Wort) und wähle im Rechtsklick-Menü „Onlinesuche“ (auch über Extras oder Strg+K).
• Suchmaschine konfigurieren: Unter Einstellungen → Web & Plugins wählst du zwischen Google
  (Standard), DuckDuckGo, Bing, Ecosia, Startpage oder einer eigenen URL-Vorlage mit {query}.
• Plug-ins erstellen: Jede .py-Datei im Plug-ins-Ordner mit register(api) wird automatisch
  geladen (api.add_command, api.get_text, api.get_selection, api.replace_selection_or_all,
  api.insert_text, api.show_message). In Einstellungen → Web & Plugins öffnet der Knopf
  „Plug-in-Hilfe & Anleitung“ jederzeit das vollständige Minimalbeispiel.
• Externe Werkzeuge: Im Dialog Extras → Externe Werkzeuge → Externe Werkzeuge verwalten …
  öffnet „Hilfe & Beispiele“ die Übersicht aller Platzhalter ({file}, {dir}, {filename},
  {stem}, {line}, {selection}), aller 4 Ausgabemodi und fertiger Befehle für Windows & macOS."""),
]
