# -*- coding: utf-8 -*-
"""
changelog_data.py – Versionsverlauf für das Fenster Hilfe → Änderungsprotokoll.

Warum als Python-Modul? Es ist damit automatisch in der EXE (PyInstaller) und in der Mac-App
enthalten – ohne zusätzliche Datendateien. Die ausführliche Fassung (mit allen Ursachen) steht
in CHANGELOG.md; hier die Kurzfassung auf Deutsch UND Englisch. tests/test_changelog.py prüft,
dass jede Version aus CHANGELOG.md auch hier steht (gleiche Reihenfolge) und dass es zu jedem
deutschen Eintrag einen englischen gibt.

Schnittstelle:
    ENTRIES  – Liste von (version, datum, [(art, deutsch, englisch), …]), neueste zuerst;
               art: "neu", "fix" oder "chg"
    KIND_TITLES – {art: (deutscher Titel, englischer Titel)}
    changelog_text(lang) -> list[(version_und_datum, text)]  für help_window.py
Neue Version: Eintrag GANZ OBEN einfügen (zusammen mit CHANGELOG.md).
"""

KIND_TITLES = {"neu": ("Neu", "New"), "fix": ("Behoben", "Fixed"), "chg": ("Geändert", "Changed")}

ENTRIES = [
    ("3.6.0", "20.12.2026", [
        ("chg", "Sitzungs-Wiederherstellung beim Start standardmäßig deaktiviert (restore_session = False), "
                "prominent unter Einstellungen → Allgemein umschaltbar; bei deaktivierter Option werden beim "
                "Beenden keine alten Tabs mehr in session_tabs gespeichert.",
         "Session restore on startup is now disabled by default (restore_session = False), prominently "
         "toggled under Settings → General; when disabled, old tabs are cleared instead of saved on exit."),
        ("neu", "Neuer Reiter „Fenstergrößen“ in den Einstellungen: Breite × Höhe für Einstellungen (1100×760), "
                "Hilfe (1440×960), Befehlspalette (960×680), KI-Chat (1000×740) und KI-Ergebnis (920×680) frei "
                "einstellbar, plus „Geänderte Dialoggrößen beim Schließen automatisch merken“ und Reset-Button.",
         "New “Window Sizes” tab in Settings: freely configure Width × Height for Settings (1100×760), "
         "Help (1440×960), Command Palette (960×680), AI Chat (1000×740), and AI Result (920×680), plus "
         "“Automatically remember resized dialog sizes on close” and a reset button."),
        ("neu", "Performance-Optimierung für große HTML-/Code-Dateien (~156 KB+): Viewport-Highlighting schon ab "
                "35 KB (± 120 Zeilen), Langzeilen-Schutz (> 4.000 Zeichen), adaptives Debouncing, Wortzahl-Cache "
                "pro Dokumentversion, Viewport-Link-Scan und gezieltes Klammer-/Tag-Matching.",
         "Performance optimization for large HTML/code files (~156 KB+): viewport highlighting starting at "
         "35 KB (± 120 lines), long-line protection (> 4,000 chars), adaptive debouncing, per-version "
         "word-count cache, viewport link scanning, and targeted bracket/tag matching."),
    ]),
    ("3.5.1", "20.12.2026", [
        ("fix", "Absturz beim Exportieren/Importieren von API-Schlüsseln ('bad screen distance \"0 12\"'): "
                "Tuple-Padding im tk.Frame-Konstruktor (settings_tab_v35.py) – Widget-Optionen wollen "
                "Einzelwerte, Tupel nur in pack()/grid(). Padding jetzt korrekt im pack()-Aufruf + Regressionstest.",
         "Crash when exporting/importing API keys ('bad screen distance \"0 12\"'): tuple padding in the "
         "tk.Frame constructor (settings_tab_v35.py) — widget options want scalar values, tuples only work in "
         "pack()/grid(). Padding now correctly in the pack() call + regression test."),
        ("chg", "Größere Fenster: Einstellungen 1100×700 (zuvor 860×660), Befehlspalette 900×640 "
                "(zuvor 780×560), Hilfe-Fenster 1440×960 (zuvor 1120×820).",
         "Larger windows: Settings 1100×700 (was 860×660), Command Palette 900×640 (was 780×560), "
         "Help window 1440×960 (was 1120×820)."),
        ("chg", "User-Agent-Header (KI-Client, Lexicon, Webhook-Bridge) leiten sich jetzt dynamisch aus "
                "VERSION ab – waren teils seit 3.0.0 bzw. 3.3.0 fest veraltet.",
         "User-Agent headers (AI client, lexicon, webhook bridge) now derive dynamically from VERSION — "
         "previously hardcoded and stale (3.0.0 / 3.3.0)."),
    ]),
    ("3.5.0", "20.12.2026", [
        ("fix", "Einstellungsfenster öffnet garantiert mittig über dem Hauptfenster (versteckt vorgebaut, "
                "relativ zum Elternfenster mit <Map>-Guard – nie mehr oben links).",
         "Settings dialog now opens guaranteed centered over the main window (built hidden, centered "
         "relative to parent with <Map> guard — never top-left)."),
        ("chg", "Befehlspalette (Strg+K) deutlich größer (780×560, min. 640×420, vergrößerbar) und "
                "Hilfe-Fenster (F1) größer (1120×820, max. 90 % Bildschirmgröße).",
         "Command Palette (Ctrl+K) significantly larger (780×560, min 640×420, resizable) and "
         "Help window (F1) larger (1120×820, capped at 90% screen size)."),
        ("neu", "Persistente Konfigurationsdatei federcode_settings.json: neben der Standalone-EXE bzw. "
                "im MSI-Installationsordner (mit Users-Schreibrechten & Erhalt bei Updates, AppData-Fallback) "
                "sowie optionalem eigenem Speicherpfad unter Einstellungen → Allgemein.",
         "Persistent federcode_settings.json: stored next to standalone EXE or inside MSI install folder "
         "(with Users write permissions & preserved across updates, AppData fallback) plus optional "
         "custom storage path under Settings → General."),
        ("neu", "Windows-DPAPI-Verschlüsselung (crypt32.dll, dpapi:v1:…) für alle KI-API-Keys, "
                "MCP-API-Key & Webhook-Tokens – kein Klartext-Key auf der Festplatte.",
         "Windows DPAPI encryption (crypt32.dll, dpapi:v1:…) for all AI API keys, MCP API key & "
         "webhook tokens — zero plaintext keys on disk."),
        ("neu", "API-Schlüssel-Export/-Import (.fckeys) für PC-Umzug unter Einstellungen → KI & MCP "
                "(PBKDF2-HMAC-SHA256 mit 200.000 Iterationen + Encrypt-then-MAC mit HMAC-SHA256).",
         "Password-protected API key export/import (.fckeys) for PC migration under Settings → AI & MCP "
         "(PBKDF2-HMAC-SHA256 with 200,000 iterations + Encrypt-then-MAC with HMAC-SHA256)."),
        ("neu", "MCP- & KI-System-Prompt standardmäßig auf Englisch mit wählbarer KI-Antwortsprache "
                "(Deutsch / Englisch, plus FEDERCODE_AI_LANG-Override).",
         "English default MCP & AI system prompt with selectable AI response language "
         "(German / English, plus FEDERCODE_AI_LANG override)."),
    ]),
    ("3.4.0", "19.12.2026", [
        ("neu", "Interaktiver KI-Chat (Strg+Alt+C): Multi-Turn-Gesprächsverlauf, optionaler Editor-Kontext, "
                "direkte Übernahme ins Hauptfenster (Gesamttext/Markierung ersetzen, am Cursor einfügen, "
                "als Diff vergleichen) sowie Checkbox „Immer im Vordergrund“ (-topmost) in KI-Chat & KI-Antwort.",
         "Interactive AI Chat (Ctrl+Alt+C): multi-turn conversation history, optional editor context, "
         "direct apply to main editor (replace all/selection, insert at cursor, compare as diff) "
         "and “Always on top” (-topmost) toggle in AI Chat & AI Result windows."),
        ("neu", "Echter Tab-Modus (Ansicht → Tab-Modus aktivieren / Einstellungen → Tabs & Dateien): "
                "Strg+N und Strg+O öffnen echte neue Tabs statt den aktuellen Tab zu ersetzen; "
                "bei Bedarf komplett abschaltbar für reinen Einzelfenster-Modus.",
         "True Tab Mode (View → Enable tab mode / Settings → Tabs & Files): Ctrl+N and Ctrl+O open "
         "real new tabs instead of overwriting the active tab; can be turned off completely for pure "
         "single-window mode."),
        ("neu", "Klickbare Code-Folding-Pfeile (▾/▸) direkt im Zeilennummern-Rand bei Python & JSON "
                "(Einzelklick faltet/entfaltet, separat abschaltbar unter Einstellungen → Editor).",
         "Clickable code-folding arrows (▾/▸) right in the gutter for Python & JSON "
         "(single click toggles block, independently toggleable under Settings → Editor)."),
        ("neu", "Windows-System-Design („Windows-System (Auto)“) mit automatischer Hell/Dunkel-Erkennung "
                "und nativer Windows-10/11-Titelleiste (DWMWA_USE_IMMERSIVE_DARK_MODE).",
         "Windows System theme (“Windows System (Auto)”) with automatic OS light/dark detection "
         "and native Windows 10/11 titlebar theming (DWMWA_USE_IMMERSIVE_DARK_MODE)."),
        ("neu", "Rechtsklick → Onlinesuche für markierten Text (Suchmaschine einstellbar unter "
                "Einstellungen → Web & Plugins, Standard Google) sowie ausführliche Hilfe-Fenster "
                "direkt bei Plug-ins und Externen Werkzeugen.",
         "Right-click → Online search for selected text (configurable search engine under "
         "Settings → Web & Plug-ins, default Google) plus detailed Help & Examples dialogs "
         "right inside Plug-ins and External Tools."),
        ("chg", "Größere, mittig zentrierte und frei vergrößerbare Fenster für Einstellungen (860×680), "
                "Hilfe (980×720), MCP-Konfiguration (840×620) und KI-Fenster (820×640) plus Font-Cache.",
         "Larger, centered, resizable dialogs for Settings (860×680), Help (980×720), "
         "MCP Configuration (840×620) and AI windows (820×640) plus monospace font caching."),
        ("fix", "Windows-Fixes: Anführungszeichen-Bereinigung bei Externen Werkzeugen (shlex posix=False), "
                "zuverlässiger Fokus nach Dialog-Mapping (<Escape> unter Windows) und robustere Windows-Tests.",
         "Windows fixes: strip outer quotes in External Tools (shlex posix=False), reliable focus "
         "after dialog mapping (<Escape> on Windows) and more robust Windows test helpers."),
    ]),
    ("3.3.0", "19.12.2026", [
        ("neu", "CSV-/Tabellen-Helfer (Extras → CSV-/Tabellen-Helfer …): Auto-Trennzeichen (, ; Tab), "
                "Markdown-Tabellen-Formatierung, Spalten-Sortierung (alphabetisch & numerisch inkl. Komma) "
                "sowie Spalten-Statistik (Anzahl, Summe, Durchschnitt, Min, Max).",
         "CSV / Table Helper (Tools → CSV / Table Helper …): auto delimiter (, ; Tab), "
         "Markdown table formatting, column sorting (alphabetical & numeric incl. German comma) "
         "and column statistics (count, sum, average, min, max)."),
        ("neu", "Vorlagen-Generator (Strg+Alt+N): Grundstrukturen für YAML, HTML5, CSV, JSON und Markdown, "
                "optional automatisch bei neuer Datei (Einstellungen → Tabs & Dateien).",
         "Template Generator (Ctrl+Alt+N): boilerplates for YAML, HTML5, CSV, JSON and Markdown, "
         "optionally auto-inserted on new files (Settings → Tabs & Files)."),
        ("neu", "Diff-Erweiterung: Zwei offene Tabs vergleichen (inkl. F5-Aktualisierung) sowie "
                "aktuelles Dokument direkt mit der Zwischenablage vergleichen.",
         "Diff extensions: compare any two open tabs (with live F5 refresh) and compare the active "
         "document directly against the clipboard."),
        ("neu", "Generatoren (Passwort via secrets, UUID v4, SHA-256/MD5, Unix- & ISO-8601-Timestamp), "
                "Regex-Tester & Live-Matcher (Treffer-Tags & Ersetzungsvorschau) sowie "
                "Datenschutz-Anonymisierer (E-Mail, IBAN, IP, Namen mit 1-Klick-Zurücktauschen).",
         "Generators (secrets passwords, UUID v4, SHA-256/MD5, Unix & ISO-8601 timestamps), "
         "Regex Tester & Live Matcher (live tags & replace preview) and Privacy Anonymizer "
         "(email, IBAN, IP, names with 1-click de-anonymization)."),
        ("neu", "Code-Folding als Option für Python & JSON (Strg+Alt+F / Strg+Alt+Umschalt+F & "
                "Zeilennummern-Doppelklick), Webhook- & Home-Assistant-Brücke (ausgehend & lokaler "
                "HTTP-Listener auf 127.0.0.1) sowie konfigurierbare Externe Werkzeuge mit Platzhaltern.",
         "Optional Code Folding for Python & JSON (Ctrl+Alt+F / Ctrl+Alt+Shift+F & gutter double-click), "
         "Webhook & Home Assistant bridge (outgoing & local 127.0.0.1 HTTP listener) and configurable "
         "External Tools with placeholders."),
    ]),
    ("3.2.0", "19.12.2026", [
        ("neu", "Drucken (Datei → Drucken …, Strg+P / ⌘P): helle HTML5-Druckansicht (@media print, "
                "gerendertes Markdown oder Quelltext mit Zeilennummern) im bevorzugten Browser inkl. System-Druckdialog.",
         "Printing (File → Print …, Ctrl+P / ⌘P): light HTML5 print view (@media print, "
         "rendered Markdown or source with line numbers) in your preferred browser with native print dialog."),
        ("neu", "Direkter PDF-Export (Datei → Als PDF exportieren …): reiner stdlib-PDF-1.4-Generator (DIN A4, "
                "Umlaute/WinAnsi, Zeilenumbruch, Kopf-/Fußzeile, Zeilennummern) sowie Befehlspalette & DE/EN-Hilfe.",
         "Direct PDF export (File → Export as PDF …): pure stdlib PDF 1.4 generator (A4, "
         "Umlauts/WinAnsi, line wrap, header/footer, line numbers), Command Palette & DE/EN help."),
    ]),
    ("3.1.0", "19.12.2026", [
        ("neu", "Diktat → KI-Feinschliff (Strg+Umschalt+D): 5 Modi (Bereinigter Fließtext, Strukturierte Notiz, "
                "To-do-/Checkliste, E-Mail-Entwurf, Protokoll/Zusammenfassung) über den aktiven KI-Anbieter, "
                "automatische Merkfunktion für den zuletzt diktierten Bereich sowie optionaler Auto-Start nach Diktat.",
         "Dictation → AI Polish (Ctrl+Shift+D): 5 modes (Clean prose, Structured note, To-do/Checklist, "
         "Email draft, Minutes/Summary) via the active AI provider, automatic tracking of the last dictated "
         "range, and optional auto-open after dictation."),
        ("neu", "Neue Optionen unter Einstellungen → Sprache & Diktat (Auto-Feinschliff nach Diktat & Standard-Modus) "
                "sowie ausführliche DE/EN-Hilfe zu Diktat → KI-Feinschliff.",
         "New options in Settings → Speech & Dictation (auto-polish after dictation & default mode) "
         "plus detailed DE/EN help for Dictation → AI Polish."),
    ]),
    ("3.0.0", "19.12.2026", [
        ("neu", "KI-Assistent (Multi-Provider: Strata/LM Studio, Hermes Agent, Grok, OpenAI/ChatGPT, "
                "Claude, Gemini, Benutzerdefiniert) mit editierbaren Profilen, Einzel-/Gesamt-Reset, "
                "Verbindungstest, API-Key-Schutz beim JSON-Export und eigenständigem MCP-Server (federcode_mcp.py).",
         "AI Assistant (multi-provider: Strata/LM Studio, Hermes Agent, Grok, OpenAI/ChatGPT, "
         "Claude, Gemini, Custom) with editable profiles, single/all reset, connection test, "
         "API key stripping on JSON export, and standalone MCP server (federcode_mcp.py)."),
        ("neu", "Web-Link-Erkennung (Strg+Klick & Rechtsklick) mit wählbarem bevorzugtem Browser "
                "sowie Lexikon-Anbindung (Wikipedia & Wiktionary DE/EN, Strg+Alt+L).",
         "Web link detection (Ctrl+Click & right-click) with preferred browser selection, "
         "plus lexicon lookup (Wikipedia & Wiktionary DE/EN, Ctrl+Alt+L)."),
        ("neu", "Leichtgewichtiges Plug-in-System (Extras → Plug-ins, Fehlerfang pro Plug-in, "
                "Beispiel-Vorlage) und Befehlspalette (Strg+K).",
         "Lightweight plug-in system (Tools → Plug-ins, per-plug-in error isolation, example "
         "template) and Command Palette (Ctrl+K)."),
        ("neu", "Eigene Textbausteine/Snippets (Strg+Alt+B, $CURSOR, JSON-Export/-Import), "
                "Emoji-Auswahl (Strg+Umschalt+E, DE/EN-Suche) sowie einzeln schaltbare "
                "Datei-Überwachung & Auto-Backup mit Crash-Wiederherstellung.",
         "User snippets (Ctrl+Alt+B, $CURSOR, JSON export/import), Emoji Picker (Ctrl+Shift+E, "
         "DE/EN search), and independently toggleable file watching & auto-backup with crash recovery."),
        ("neu", "Ausführliche DE/EN-Hilfekapitel für alle 3.0.0-Funktionen.",
         "Comprehensive DE/EN help chapters for all 3.0.0 features."),
    ]),
    ("2.6.0", "19.12.2026", [
        ("neu", "Neues Einstellungsfenster mit 5 Reitern (Allgemein, Editor, Tabs & Dateien, "
                "Vorschau & Vergleich, Sprache & Diktat), Live-Schriftvorschau, Übernehmen-"
                "Button, Sitzungswiederherstellung-Schalter und JSON-Export/-Import.",
         "Redesigned Settings dialog with 5 tabs (General, Editor, Tabs & Files, Preview & "
         "Compare, Language & Dictation), live font preview, Apply button, session-restore "
         "toggle, and JSON export/import."),
        ("neu", "Drei zusätzliche Farb-Themes neben Dunkel und Hell: Nord, Sepia (Warm) "
                "und Hoher Kontrast (über Ansicht → Design oder Einstellungen).",
         "Three additional color themes alongside Dark and Light: Nord, Sepia (Warm), and "
         "High Contrast (via View → Theme or Settings)."),
        ("neu", "Lesezeichen im Text: Strg+F2 zum Setzen/Entfernen, F2 / Umschalt+F2 zum "
                "Springen (mit Wrap-around), Marker in der Zeilennummern-Spalte und Erhalt "
                "pro Tab.",
         "Bookmarks in text: Ctrl+F2 to toggle, F2 / Shift+F2 to jump (with wrap-around), "
         "gutter markers, and per-tab persistence."),
        ("neu", "Text-Werkzeuge (Extras → Text-Werkzeuge): Groß-/Klein-/Titel-Schreibweise, "
                "Leerzeilen/Duplikate entfernen, Zeilen A→Z / Z→A sortieren sowie Base64 & "
                "URL kodieren/dekodieren (Auswahl oder Ganztext, 1-Schritt-Undo).",
         "Text tools (Tools → Text Tools): UPPER/lower/Title Case, remove blank or duplicate "
         "lines, sort lines A→Z / Z→A, and Base64 & URL encode/decode (selection or full "
         "document, single-step undo)."),
        ("neu", "Wort- & Textstatistik per Klick auf das Zählerfeld in der Statusleiste "
                "(oder Extras → Textstatistik …) für Dokument und Auswahl inkl. Lesezeit.",
         "Word & text statistics by clicking the status bar counter (or Tools → Text "
         "Statistics …) for both document and selection, including reading time."),
    ]),
    ("2.5.0", "19.12.2026", [
        ("neu", "Ein- und ausschaltbare Tabs & Sitzung: mehrere Dateien gleichzeitig "
                "bearbeiten (Strg+T, Strg+W, Strg+Tab, „+“/„×“/Mittelklick), Tab-Leiste "
                "über Ansicht → Tab-Leiste anzeigen komplett ausblendbar; offene Dateien "
                "und aktiver Tab bleiben beim Neustart erhalten.",
         "Toggleable tabs & session: edit multiple files in parallel (Ctrl+T, Ctrl+W, "
         "Ctrl+Tab, “+”/“×”/middle-click), hide the tab bar completely via View → Show "
         "tab bar; open files and active tab persist across restarts."),
        ("neu", "JSON- & XML-Werkzeuge (Extras → JSON / XML): Formatieren (Strg+Alt+J / "
                "Strg+Alt+X), Minifizieren und Prüfen mit direktem Cursor-Sprung auf "
                "Fehlerzeile und -spalte sowie 1-Schritt-Rückgängig.",
         "JSON & XML tools (Tools → JSON / XML): format (Ctrl+Alt+J / Ctrl+Alt+X), "
         "minify, and validate with direct cursor jump to error line/column and "
         "single-step undo."),
        ("neu", "Ein- und ausschaltbare Live-Markdown-Vorschau im Browser (Extras → "
                "Markdown-Vorschau aktivieren, persistent): reiner stdlib-Renderer inkl. "
                "Tabellen, Codeblöcken, Aufgabenlisten, XSS-Schutz und Dark-/Light-Design.",
         "Toggleable live Markdown preview in browser (Tools → Enable Markdown preview, "
         "persisted): pure stdlib renderer with tables, code blocks, task lists, XSS "
         "protection, and Dark/Light styling."),
    ]),
]

from .changelog_data_legacy import LEGACY_ENTRIES
ENTRIES.extend(LEGACY_ENTRIES)


def changelog_text(lang: str):
    """[(Überschrift, Text)] je Version, in der Sprache lang ("de"/"en")."""
    idx = 1 if lang == "de" else 2
    out = []
    for version, date, items in ENTRIES:
        lines = []
        for kind in ("neu", "fix", "chg"):
            chosen = [it[idx] for it in items if it[0] == kind]
            if chosen:
                title = KIND_TITLES[kind][0 if lang == "de" else 1]
                lines.append(title + ":")
                lines.extend("  • " + text for text in chosen)
                lines.append("")
        out.append((f"{version} – {date}", "\n".join(lines).rstrip()))
    return out
