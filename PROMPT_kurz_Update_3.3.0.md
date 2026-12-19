# Kurzer Prompt für deine lokale KI (FederCode 3.3.0)

Diesen Text in deinen KI-Chat kopieren, sobald der Projektordner **FederCode 3.3.0** geöffnet ist:

```text
Wir arbeiten an meinem Python-Editor **FederCode 3.3.0** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in `REGELN_LOKALE_KI.md`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Hinweis: FederCode 3.3.0 enthält bereits alle Änderungen seit 2.4.0 (2.4.1 Bugfixes,
2.5.0 Tabs/JSON-XML/Markdown-Vorschau, 2.6.0 5-Reiter-Einstellungen/Themes/Lesezeichen/
Text-Werkzeuge/Statistik, 3.0.0 KI-Assistent/MCP/Web-Links/Lexikon/Plug-ins/Palette/
Snippets/Datei-Überwachung/Auto-Backup/Emojis, 3.1.0 Diktat → KI-Feinschliff,
3.2.0 Drucken & direkter PDF-Export sowie neu in 3.3.0 die 9 neuen Power-Werkzeuge).
Du musst die Zwischenversionen nicht kennen – der aktuelle Projektordner ist der vollständige Stand.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-3.3.0.exe` / `dist\FederCode-3.3.0.msi`.
4. Danach mit mir testen (alle 9 Neuerungen aus 3.3.0 + wichtige Kernfunktionen):
   - **CSV-/Tabellen-Helfer (NEU in 3.3.0):** CSV/TSV-Text öffnen → *Extras → CSV-/Tabellen-Helfer …*
     → Als Markdown-Tabelle formatieren, nach Spalte sortieren (auch numerisch mit Komma) und
     Spaltenstatistik (Summe/Durchschnitt/Min/Max) berechnen & einfügen.
   - **Vorlagen-Generator (NEU in 3.3.0):** `Strg+Alt+N` (oder *Extras → Vorlage einfügen …*) für
     YAML, HTML5, CSV, JSON, Markdown testen; unter *Einstellungen → Tabs & Dateien* optional
     „Bei neuer Datei automatisch Vorlage einfügen“ + Standard-Vorlage prüfen.
   - **Diff-Erweiterung (NEU in 3.3.0):** Zwei Tabs öffnen → *Extras → Offene Tabs vergleichen …*
     (inkl. `F5` Aktualisieren) sowie *Extras → Mit Zwischenablage vergleichen*.
   - **Passwort-, UUID- & Hash-Generator (NEU in 3.3.0):** *Extras → Generatoren (Passwort/UUID/Hash) …*
     → Passwort, UUID v4, SHA-256/MD5 und Unix-/ISO-Timestamp am Cursor einfügen.
   - **Regex-Tester & Live-Matcher (NEU in 3.3.0):** *Extras → Regex-Tester & Live-Matcher …* →
     Muster eingeben, Live-Markierung & Trefferliste testen, Ersetzung prüfen & anwenden (mit `Strg+Z` prüfen).
   - **Datenschutz-Anonymisierer (NEU in 3.3.0):** *Extras → Datenschutz-Anonymisierer …* →
     E-Mail, IBAN, IP & Namen anonymisieren (`[EMAIL_1]`, `[IBAN_1]`, `[IP_1]`, `[NAME_1]`)
     und per **Zurücktauschen** wiederherstellen.
   - **Webhook- & Home-Assistant-Brücke (NEU in 3.3.0):** *Extras → Webhook & Home Assistant …* →
     Webhook-URL / „Beim Speichern feuern“ und optionalen lokalen Listener (`127.0.0.1`) prüfen.
   - **Code-Folding (NEU in 3.3.0):** Python- oder JSON-Datei öffnen → `Strg+Alt+F` (oder Doppelklick
     auf Zeilennummer) faltet/entfaltet Block, `Strg+Alt+Umschalt+F` entfaltet alle; Schalter unter
     *Einstellungen → Editor*.
   - **Externe Werkzeuge (NEU in 3.3.0):** *Extras → Externe Werkzeuge → Externe Werkzeuge verwalten …*
     → Werkzeug mit Platzhaltern (`{file}`, `{dir}`, `{line}`, `{selection}`) anlegen, Ausgabemodus
     testen und über Menü oder Befehlspalette (`Strg+K`) ausführen.
   - **Weitere Kernfunktionen:** Drucken (`Strg+P`) & PDF-Export, Diktat → KI-Feinschliff (`Strg+Umschalt+D`),
     KI & MCP, Befehlspalette (`Strg+K`), 5 Themes, DE/EN-Wechsel & ausführliche Hilfe (`F1`).
```
