# -*- coding: utf-8 -*-
"""
help_v33_de.py – Deutsche Hilfe-Kapitel für alle 3.3.0-Funktionen.

Zweck:     Dokumentiert die 9 neuen Funktionen aus FederCode 3.3.0 (CSV-Helfer,
           Vorlagen-Generator, Diff-Erweiterung, Generatoren, Regex-Tester,
           Datenschutz-Anonymisierer, Webhook & Home Assistant, Code-Folding,
           Externe Werkzeuge) auf Deutsch ohne Emojis.
Schnittstelle:
    HELP_V33_DE – Liste von (id, titel, text), geladen von help_de.py.
Benutzt von: help_de.py.
"""

HELP_V33_DE = [
    ("v33_tools", "CSV, Vorlagen, Generatoren & Regex (3.3.0)", """\
• CSV-/Tabellen-Helfer (Extras → CSV-/Tabellen-Helfer …): Erkennt Komma, Semikolon und Tab \
automatisch, formatiert CSV/TSV als ausgerichtete Markdown-Tabelle, sortiert nach beliebiger \
Spalte (alphabetisch oder numerisch inkl. deutschem Komma) und berechnet Summe, Durchschnitt, \
Min, Max und Anzahl numerischer Spalten.
• Vorlagen-Generator (Extras → Vorlage einfügen …, Strg+Alt+N): Fügt fertige Grundstrukturen \
für YAML, HTML5, CSV, JSON und Markdown ein. Unter Einstellungen → Tabs & Dateien lässt sich \
optional aktivieren, dass bei jeder neuen Datei automatisch eine Standard-Vorlage eingefügt wird.
• Generatoren (Extras → Generatoren (Passwort/UUID/Hash) …): Erzeugt sichere Passwörter \
(secrets), UUID v4, SHA-256- und MD5-Prüfsummen sowie Unix- und ISO-8601-Zeitstempel direkt \
an der Cursor-Position.
• Regex-Tester & Live-Matcher (Extras → Regex-Tester & Live-Matcher …): Hebt alle Treffer \
live im Editor hervor, listet Fundstellen mit Zeile und Spalte, zeigt eine Ersetzungsvorschau \
und wendet Ersetzungen in einem sauberen Rückgängig-Block an."""),

    ("v33_privacy_diff", "Tab-/Zwischenablage-Vergleich & Anonymisierer (3.3.0)", """\
• Offene Tabs vergleichen (Extras → Offene Tabs vergleichen …): Vergleicht zwei beliebige \
offene Tabs direkt im Vergleichsfenster (inkl. F5-Aktualisierung).
• Mit Zwischenablage vergleichen (Extras → Mit Zwischenablage vergleichen): Vergleicht den \
aktuellen Editor-Inhalt direkt gegen den Text in der Zwischenablage.
• Datenschutz-Anonymisierer (Extras → Datenschutz-Anonymisierer …): Ersetzt E-Mail-Adressen, \
IBANs, IPv4-/IPv6-Adressen sowie Personennamen (Anrede-Muster und eigene Namensliste) \
konsistent durch Platzhalter ([EMAIL_1], [IBAN_1], [IP_1], [NAME_1]). Die Zuordnung bleibt \
für die Sitzung gespeichert – per „Zurücktauschen“ werden z. B. KI-Antworten mit einem Klick \
wieder mit den Originaldaten versehen."""),

    ("v33_automation", "Code-Folding, Webhooks & Externe Werkzeuge (3.3.0)", """\
• Code-Folding (Extras → Code-Folding, Strg+Alt+F / Strg+Alt+Umschalt+F): Faltet Blöcke in \
Python (Einrückungsebenen) und JSON ({…}, […]) auch per Doppelklick auf die Zeilennummer. \
Das Dokument bleibt beim Speichern unverändert. Ein-/ausschaltbar unter Einstellungen → Editor.
• Webhook & Home Assistant (Extras → Webhook & Home Assistant): Sendet beim Speichern oder \
manuell einen JSON-Webhook (optional mit Bearer-Token, nie im JSON-Export). Optional lässt \
sich ein lokaler HTTP-Befehls-Listener auf 127.0.0.1 (mit optionalem X-FederCode-Token) \
aktivieren, der JSON-Befehle (status, insert_text, new_tab, open_file, notify) entgegennimmt.
• Externe Werkzeuge (Extras → Externe Werkzeuge): Konfigurierbare Programme oder Skripte \
mit Platzhaltern {file}, {dir}, {filename}, {stem}, {line}, {selection}, optionalem \
Tastenkürzel und wählbarem Ausgabemodus (Ausgabefenster, Zwischenablage, Ersetzen, Einfügen). \
Alle Werkzeuge erscheinen automatisch im Menü und in der Befehlspalette (Strg+K)."""),
]
