# -*- coding: utf-8 -*-
"""
help_v3_de.py – Ausführliche deutsche Hilfekapitel für alle Neuerungen in FederCode 3.0.0.

Zweck:     Erklärt praxisnah KI-Provider (inkl. Anpassen & Zurücksetzen), MCP-Server,
           Web-Links & Browser-Wahl, Lexikon, Plug-ins, Befehlspalette, Textbausteine,
           Datei-Überwachung, Auto-Backup und Emoji-Auswahl.
Schnittstelle:
    HELP_V3_DE – Liste von (id, titel, text), eingebunden in help_de.py.
Benutzt von: help_de.py.
"""

HELP_V3_DE = [
    ("ai_mcp", "KI-Assistent & MCP-Server (3.0.0)", """\
FederCode 3.0.0 verbindet sich auf Wunsch direkt mit lokalen und Cloud-KI-Anbietern – \
komplett mit Python-Standardmitteln und ohne Pflicht-Account:

• Fertige, anpassbare Provider-Profile (Einstellungen → Reiter „KI & MCP“):
  – Strata / LM Studio (lokal): OpenAI-kompatibel (Standard: http://localhost:1234/v1/chat/completions)
  – Hermes Agent: lokale/eigene Agent-URL (Standard: http://localhost:8000/v1/chat/completions)
  – Grok (xAI): https://api.x.ai/v1/chat/completions
  – OpenAI / ChatGPT: https://api.openai.com/v1/chat/completions
  – Claude (Anthropic): Anthropic Messages API (x-api-key + anthropic-version)
  – Gemini (Google): Google Generative Language API ({model} wird automatisch ersetzt)
  – Benutzerdefiniert: frei wählbares Protokoll (OpenAI-kompatibel, Anthropic, Gemini)

• Profile anpassen & zurücksetzen:
  Falls ein Anbieter seine Endpunkt-URL oder seinen Modellnamen ändert, kannst du im Reiter \
„KI & MCP“ jedes Feld (Protokoll, URL, Modell, API-Key, System-Prompt, Timeout) frei \
anpassen. Mit „Profil zurücksetzen“ stellst du das aktuelle Profil wieder auf die \
Werkseinstellungen her; „Alle Profile zurücksetzen“ setzt alle 7 Profile zurück.
  Über „Verbindung testen“ prüfst du sofort, ob Endpunkt und Schlüssel funktionieren.

• Sicherheit beim Export:
  Wenn du deine Einstellungen als JSON exportierst, werden alle API-Keys automatisch \
ausgespart und niemals in die Export-Datei geschrieben.

• Aktionen im Editor (Extras → KI-Assistent oder Rechtsklick):
  Zusammenfassen, Umformulieren, Übersetzen (DE ↔ EN), Erklären, Code prüfen und \
Freier Prompt (Strg+Alt+I). Die Anfrage läuft im Hintergrund, das Ergebnis erscheint in \
einem eigenen Fenster mit „Auswahl/Dokument ersetzen“, „Am Cursor einfügen“ (1-Schritt-Undo) \
und „Kopieren“.

• MCP-Server (federcode_mcp.py) für Grok Bot, Claude, Hermes Agent & Strata:
  FederCode liefert einen eigenständigen JSON-RPC-2.0-MCP-Server über stdio mit. \
Externe Agenten können damit sicher innerhalb eines festgelegten Arbeitsordners Dateien \
auflisten (list_workspace_files), lesen (read_file), durchsuchen (search_text) und \
Änderungs-Vorschläge als Unified-Diff erstellen (propose_edit – überschreibt niemals \
stillschweigend die Originaldatei). Das fertige JSON-Snippet kopierst du unter \
Einstellungen → KI & MCP → „MCP-Konfiguration …“."""),

    ("links_lexicon", "Web-Links, Browser & Lexikon (3.0.0)", """\
• Web-Link-Erkennung:
  URLs mit http://, https:// oder www. werden im Text automatisch erkannt und dezent \
unterstrichen hervorgehoben. Mit Strg+Klick (macOS: ⌘+Klick) oder Rechtsklick → \
„Link im Browser öffnen“ öffnest du den Link direkt.

• Bevorzugter Browser (Einstellungen → Web & Plugins):
  Wähle zwischen System-Standard, Microsoft Edge, Google Chrome, Mozilla Firefox, Brave \
oder einem eigenen Browser-Pfad. Falls der gewählte Browser nicht installiert ist, greift \
FederCode automatisch auf den System-Standard zurück.

• Lexikon-Anbindung (Strg+Alt+L oder Rechtsklick → „Im Lexikon nachschlagen“):
  Markiere ein Wort (oder stelle den Cursor hinein) und schlage es direkt bei Wikipedia \
oder Wiktionary (DE, EN oder automatisch passend zur Oberfläche) nach. Das kompakte \
Info-Fenster zeigt die Zusammenfassung im aktuellen Theme und bietet „Im Browser \
weiterlesen“ (nutzt deinen bevorzugten Browser). Bei fehlender Verbindung sorgt ein \
kurzes Timeout für eine saubere Meldung ohne Einfrieren."""),

    ("plugins_palette", "Plug-ins & Befehlspalette (3.0.0)", """\
• Befehlspalette (Strg+K oder Ansicht → Befehlspalette …):
  Starte jeden wichtigen Befehl blitzschnell durch Eintippen – inklusive aller 5 Themes, \
Text- und KI-Werkzeuge, JSON/XML, Lexikon, Snippets, Emoji-Auswahl und geladener Plug-ins. \
Steuerung mit ↑/↓, Enter zum Ausführen und Esc zum Schließen.

• Leichtgewichtiges Plug-in-System (Extras → Plug-ins):
  Lege kleine Python-Dateien (.py) in deinen Benutzer-Plug-in-Ordner (erreichbar über \
Einstellungen → Web & Plugins → „Plug-in-Ordner öffnen“). Jedes Plug-in definiert \
PLUGIN_NAME und eine Funktion run(text, selection, ctx) -> str | None.
  Über „Beispiel-Plug-in anlegen“ erzeugt FederCode sofort eine fertige Vorlage \
(word_reverse.py). Jedes Plug-in läuft mit eigenem Fehlerfang (try/except), respektiert \
den Schreibschutz und lässt sich per 1-Schritt-Strg+Z rückgängig machen. In den \
Einstellungen kannst du Plug-ins jederzeit komplett ein- oder ausschalten."""),

    ("snippets_emoji", "Textbausteine (Snippets) & Emojis (3.0.0)", """\
• Eigene Textbausteine (Extras → Textbausteine):
  Verwalte wiederkehrende Texte oder Code-Vorlagen mit eigenem Kürzel (z. B. „mfg“ oder \
„todo“). Der optionale Platzhalter $CURSOR legt fest, wo der Cursor nach dem Einfügen steht.
  – Schnelles Einfügen: Kürzel tippen und Strg+Alt+B drücken.
  – Verwaltung: Extras → Textbausteine verwalten … zum Anlegen, Bearbeiten, Löschen sowie \
JSON-Export und -Import.

• Emoji-Auswahl (Strg+Umschalt+E oder Bearbeiten → Emoji einfügen …):
  Kompakte Auswahl im aktuellen Theme mit 6 Kategorien (Smileys, Gesten, Technik & Code, \
Büro & Notizen, Symbole, Natur & Essen), Live-Suche mit deutschen und englischen \
Suchbegriffen sowie einer Leiste „Zuletzt verwendet“. Ein Klick fügt das Emoji am Cursor ein."""),

    ("watch_backup", "Datei-Überwachung & Auto-Backup (3.0.0)", """\
Beide Schutzfunktionen lassen sich unter Einstellungen → Tabs & Dateien getrennt \
voneinander aktivieren oder deaktivieren:

• Datei-Überwachung:
  Prüft im Hintergrund leichtgewichtig, ob eine geöffnete Datei außerhalb von FederCode \
geändert wurde (z. B. durch deine lokale KI oder ein Skript) und fragt sauber nach, ob \
neu geladen oder ignoriert werden soll. Wenn ausgeschaltet, erscheinen keine Nachfragen.

• Auto-Backup (Crash-Schutz):
  Sichert ungespeicherte Tabs in einem einstellbaren Intervall (10–600 Sekunden) im \
Benutzerprofil. Beim normalen Schließen oder Speichern werden die Sicherungen automatisch \
aufgeräumt. Nach einem unerwarteten Absturz bietet FederCode beim nächsten Start die \
Wiederherstellung der ungespeicherten Tabs an."""),

    ("dictation_polish", "Diktat → KI-Feinschliff (3.1.0)", """\
Mit „Diktat → KI-Feinschliff“ verwandelst du gesprochenen Text direkt im Editor mit Hilfe deines konfigurierten KI-Anbieters (z. B. Strata, Hermes Agent, Grok, ChatGPT, Claude oder Gemini) in saubere, fertige Texte:

• 5 praxisnahe Modi:
  – Bereinigter Fließtext: entfernt Füllwörter („ähm“, „also“), Wiederholungen und Sprechfehler, korrigiert Satzbau & Zeichensetzung und erhält den Inhalt unverändert.
  – Strukturierte Notiz: klare Überschrift und prägnante Stichpunkte.
  – To-do- / Checkliste: Markdown-Checkliste (- [ ] …) mit konkreten Aufgaben.
  – E-Mail-Entwurf: passende Betreffzeile, Anrede, strukturierter Text und Grußformel.
  – Protokoll / Zusammenfassung: Kernpunkte, Entscheidungen und offene Punkte.

• Intelligente Zielerkennung:
  FederCode merkt sich beim Diktieren (SAPI) automatisch den zuletzt diktierten Bereich. Beim Aufruf über Strg+Umschalt+D, Extras → KI-Assistent → Diktat verfeinern …, Rechtsklick oder die Befehlspalette (Strg+K) wird vorrangig eine aktive Markierung genutzt, sonst der zuletzt diktierte Abschnitt und andernfalls das gesamte Dokument.

• Automatisch nach dem Diktat & sicheres Übernehmen:
  Unter Einstellungen → Sprache & Diktat kannst du „Nach Diktat automatisch KI-Feinschliff öffnen“ aktivieren und deinen Standard-Modus festlegen. Im Ergebnis-Fenster wählst du zwischen „Ersetzen“, „Am Cursor einfügen“ (beide mit 1-Schritt-Strg+Z und Schreibschutz-Prüfung), „Kopieren“ und „Schließen“."""),
    ("print_pdf", "Drucken & PDF-Export (3.2.0)", """\
FederCode 3.2.0 bringt eine eingebaute Druckfunktion und einen direkten PDF-Export komplett ohne Zusatzprogramme:

• Drucken (Datei → Drucken … oder Strg+P / Befehlspalette):
  Erzeugt eine druckoptimierte, helle HTML5-Druckansicht (DIN A4, saubere Seitenränder, Dokumenttitel und Datum) und öffnet sie in deinem bevorzugten Browser (Einstellungen → Web & Plugins, Fallback: System-Standard). Dort startet automatisch der native System-Druckdialog inkl. Druckvorschau und Druckerwahl. Bei Markdown-Dateien (.md) wird der Inhalt sauber formatiert gerendert, bei Quelltext und Textdateien auf Wunsch mit Zeilennummern.

• Direkter PDF-Export (Datei → Als PDF exportieren … oder Befehlspalette):
  Erzeugt direkt aus FederCode heraus eine standardkonforme, mehrseitige PDF-1.4-Datei im DIN-A4-Format (100 % Python-Standardbibliothek). Deutsche Umlaute und Sonderzeichen (äöüÄÖÜß€–„“°§), automatischer Zeilenumbruch langer Zeilen, Kopfzeile mit Dateiname & Datum, Fußzeile mit „Seite X / Y“ sowie optionale Zeilennummern werden automatisch übernommen."""),
]
