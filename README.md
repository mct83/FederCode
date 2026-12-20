<p align="center">
  <img src="docs/images/federcode-banner.svg" alt="FederCode 3.6.0 – Leichtgewichtiger Text-, Code- &amp; KI-Editor für Windows" width="100%">
</p>

# FederCode 3.6.0

Version **3.6.0**

Ein leichtgewichtiger, modularer **Text- und Code-Editor** für Windows (und lauffähig unter macOS & Linux), entwickelt mit **Python 3 + tkinter** – **100 % Python-Standardbibliothek**, ohne externe Laufzeit-Pakete.

Entwickelt von **Sebastian Teschner**.

---

## ✨ Neu in FederCode 3.6.0 (Windows-only, inkl. 3.5.1-Fixes)

- **Sitzungs-Wiederherstellung standardmäßig AUS:** FederCode startet jetzt mit einem frischen, leeren Tab (`restore_session = False`). Unter *Einstellungen → Allgemein* (*Letzte Sitzung beim Start wiederherstellen*) jederzeit umschaltbar; im Aus-Zustand werden beim Beenden keine alten Dateipfade mehr gespeichert.
- **Neuer Reiter „Fenstergrößen“ in den Einstellungen:** Breite × Höhe (px) für **Einstellungen** (`1100×760`), **Hilfe & Änderungsprotokoll** (`1440×960`), **Befehlspalette** (`960×680`), **KI-Chat** (`1000×740`) und **KI-Ergebnis** (`920×680`) frei konfigurierbar – inkl. *Geänderte Dialoggrößen beim Schließen automatisch merken*, 90 %-Bildschirm-Cap, Zentrierung und *Standardgrößen wiederherstellen*.
- **Performance-Optimierung für große HTML- & Code-Dateien (156 KB+):** Viewport-Highlighting schon ab 35 KB (± 120 Zeilen), Langzeilen-Schutz (> 4.000 Zeichen für minifiziertes HTML/CSS/JS), adaptives Debouncing, Wortzahl-Cache pro Dokumentversion, gezielte Klammer-/Tag-Prüfung und Viewport-Link-Scan.
- **3.5.1-Fixes enthalten:** API-Key-Export/Import-Passwortdialog ohne `TclError`, dynamische `User-Agent`-Header mit `VERSION`.

## ✨ Neu in FederCode 3.5.0 (Windows-only)

- **Garantiert zentriertes Einstellungsfenster:** Öffnet versteckt vorgebaut und sauber mittig über dem Hauptfenster (mit `<Map>`-Guard – nie mehr oben links).
- **Größere Befehlspalette (`Strg+K`):** `780×560` (min. `640×420`, frei vergrößerbar, zentriert) für bequem lesbare Befehle und Tastenkürzel.
- **Größeres Hilfe-Fenster (`F1`):** `1120×820` (automatisch auf max. 90 % Bildschirmgröße begrenzt, zentriert, frei vergrößerbar).
- **Persistente Konfigurationsdatei (`federcode_settings.json`):** Speichert standardmäßig neben der Standalone-EXE bzw. im MSI-Installationsordner (mit `Users`-Schreibrechten & automatischer Übernahme bei Updates; AppData-Fallback) sowie optionalem eigenem Speicherpfad unter *Einstellungen → Allgemein*.
- **Windows-DPAPI-Verschlüsselung:** Alle KI-API-Keys, der MCP-API-Key und Webhook-Tokens werden unter Windows über `crypt32.dll` (`dpapi:v1:…`) verschlüsselt gespeichert – kein Klartext auf der Festplatte.
- **API-Schlüssel-Export/-Import (PC-Umzug):** Passwortgeschützte `.fckeys`-Dateien (PBKDF2-HMAC-SHA256 mit 200.000 Iterationen + Encrypt-then-MAC mit HMAC-SHA256) direkt unter *Einstellungen → KI & MCP*.
- **Englischer MCP- & KI-System-Prompt + wählbare Antwortsprache (DE/EN):** Standard-System-Prompt auf Englisch mit umschaltbarer KI-Antwortsprache (*Deutsch* / *Englisch*, plus `FEDERCODE_AI_LANG`).

## 🖼️ Einblicke & Screenshots

### Hauptfenster im Dark Mode (Tabs, Syntax-Highlighting & Code-Folding)

<p align="center">
  <img src="docs/images/screenshot-dark-editor.svg" alt="FederCode 3.6.0 im Dark Mode mit mehreren Tabs, Python-Syntax-Highlighting und klickbaren Code-Folding-Pfeilen" width="100%">
</p>

*Mehrere offene Tabs, Zeilennummern mit klickbaren Code-Folding-Pfeilen (`▾` / `▸`, eingeklappter Block inkl. Zeilenhinweis), hervorgehobene aktive Zeile und informative Statusleiste.*

---

### KI-Chat (`Strg+Alt+C`) & Einstellungen

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/screenshot-ai-chat.svg" alt="FederCode 3.6.0 KI-Chat mit Kontextübergabe und direkter Editor-Übernahme" width="100%">
      <br>
      <sub><b>KI-Chat (<code>Strg+Alt+C</code>):</b> Multi-Turn-Dialog mit lokalen &amp; Cloud-Providern, optionalem Editor-Kontext, <i>Immer im Vordergrund</i> und direkter Übernahme (<i>Markierung ersetzen</i>, <i>Am Cursor einfügen</i>, <i>Als Diff vergleichen</i>).</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/screenshot-settings.svg" alt="FederCode 3.6.0 Einstellungen-Dialog mit 7 Reitern und Windows-System-Theme" width="100%">
      <br>
      <sub><b>Einstellungen-Dialog:</b> 7 übersichtliche Reiter für Design (inkl. <i>Windows-System-Theme</i> &amp; Titelleisten-Sync), Sprache (DE/EN), Schriftvorschau, Tab-Modus, KI &amp; MCP sowie Web &amp; Plug-ins.</sub>
    </td>
  </tr>
</table>

### Light Mode & JSON-Folding

<p align="center">
  <img src="docs/images/screenshot-light-mode.svg" alt="FederCode 3.6.0 im Light Mode mit JSON-Syntax-Highlighting und Code-Folding" width="100%">
</p>

*Helles Design (oder automatisches Windows-System-Theme) mit JSON-Syntax-Highlighting, einklappbaren JSON-Blöcken (`▾` / `▸`) und Statusleiste.*

---

## Highlights & Architektur

- **Keine Zusatzpakete zur Laufzeit:** Läuft direkt mit jeder Standard-Installation von Python 3.10+ (inkl. `tkinter`).
- **Modular & wartbar für lokale KI:** Jede Python-Datei bleibt kompakt (≤ 300 Zeilen pro Modul), klar getrennt in Logik, UI, i18n, Themes und Tests (siehe `REGELN_LOKALE_KI.md`).
- **Zweisprachig (DE / EN):** Oberfläche, Menüs, Einstellungen, Hilfe (`F1`) und Änderungsprotokoll schalten sofort zwischen Deutsch (Standard) und Englisch um.
- **5 Farb-Themes:** Dunkel, Hell, Nord, Sepia (Warm) und Hoher Kontrast.
- **Umfangreiche Testsuite:** **447 automatisierte Tests** (`unittest`) + `smoke_test.py` (`SMOKE-TEST OK`).
- **KI-Assistent & MCP-Server:** Multi-Provider-Anbindung (Strata/LM Studio, Hermes Agent, Grok, OpenAI/ChatGPT, Claude, Gemini, Benutzerdefiniert) plus eigenständiger MCP-Server (`federcode_mcp.py`).

---

## Schnellstart & Tests

### Editor direkt starten

```bat
py federcode.py                 :: Windows (Standard)
py federcode.py datei.txt       :: Datei direkt öffnen
pyw federcode.py                :: Windows ohne Konsolenfenster
python3 federcode.py            :: macOS / Linux
```

### Tests ausführen

```bat
py smoke_test.py                                :: Schneller Start- & GUI-Smoke-Test ("SMOKE-TEST OK")
run_tests.bat                                   :: Komplette Testsuite unter Windows
py -3 -m unittest discover -s tests -t . -v     :: Alle 447 Tests direkt ausführen
```

---

## Windows-EXE und MSI-Installer erzeugen (Schritt-für-Schritt)

Die Build-Skripte liegen im Ordner `packaging/` und bauen sowohl eine eigenständige Einzeldatei-EXE als auch einen vollwertigen Windows-MSI-Installer.

### 1. Voraussetzungen

- **Python 3.11+** (mind. 3.10+) von [python.org](https://www.python.org/downloads/) inklusive `py`-Launcher und `tkinter` (bei der Installation *tcl/tk and IDLE* aktiviert lassen).
- **PyInstaller** (für die EXE): wird von `packaging\build_exe.bat` automatisch via `pip` installiert/aktualisiert.
- **WiX Toolset v5** (nur für den MSI-Installer):
  ```bat
  dotnet tool install --global wix --version 5.0.2
  wix extension add -g WixToolset.UI.wixext/5.0.2
  ```
- **App-Icon erzeugen** (einmalig, da Binärdateien `icon.ico` / `icon.png` nicht im Git-Repo liegen):
  ```bat
  py -3 -m pip install pillow
  py -3 make_icon.py
  ```
  Das Skript erzeugt automatisch `icon.ico` (Windows-EXE & MSI) und `icon.png` (1024 px, für macOS) direkt im Projektstamm.

### 2. Windows-EXE bauen

Aus dem Projektstamm (oder per Doppelklick auf die Datei):

```bat
packaging\build_exe.bat
```

Was passiert dabei automatisch?
1. PyInstaller wird installiert bzw. aktualisiert.
2. Alle automatisierten Tests laufen durch (`py -3 -m unittest discover -s tests -t .`). Bei einem Fehler wird **keine** EXE gebaut und die fehlgeschlagenen Tests werden namentlich samt Protokoll `build\test_protokoll.txt` angezeigt.
3. PyInstaller baut anhand von `packaging\FederCode.spec` die fertige Datei:
   **Ergebnis:** `dist\FederCode-3.5.0.exe`

> **Nur für Notfälle:** `packaging\build_exe.bat --ohne-tests` überspringt die Testsuite (die erzeugte EXE ist dann ungeprüft).

### 3. Windows-MSI-Installer bauen

Voraussetzung: `dist\FederCode-3.5.0.exe` existiert bereits (Schritt 2).

```bat
packaging\build_msi.bat
```

Der Befehl ruft intern auf:
```bat
wix build FederCode.wxs -arch x64 -ext WixToolset.UI.wixext -o ..\dist\FederCode-3.5.0.msi
```

**Ergebnis:** `dist\FederCode-3.5.0.msi`

Besonderheiten des MSI-Pakets (`packaging\FederCode.wxs`):
- **Fester `UpgradeCode`:** Windows erkennt neue FederCode-Versionen automatisch als Upgrade über eine bestehende Installation (niemals ändern!).
- **Wählbare Komponenten (`WixUI_FeatureTree`):** Installationsordner frei wählbar, Startmenü-Verknüpfung und Desktop-Verknüpfung einzeln an-/abwählbar.

### 4. Typische Fehlerquellen & Troubleshooting

- **UTF-8-Zeichensatz in der Windows-Konsole:** Bei Encoding-Warnungen in älteren Terminals Python explizit mit `py -3 -X utf8 ...` starten. Die Batch-Skripte setzen bereits `chcp 65001 >nul`.
- **Windows Defender / Antivirus-Hinweis bei unsignierter EXE:** Selbst gebaute PyInstaller-EXEs sind nicht code-signiert und können von SmartScreen oder Virenscannern als „unbekannt“ gemeldet werden. Für die eigene Nutzung lokal freigeben oder mit eigenem Zertifikat signieren.
- **GUI-Tests unter Windows:** Während `build_exe.bat` die Tests ausführt, blinken kurz Editor-Fenster auf – bitte währenddessen nicht dazwischenklicken, damit Fokus-Tests sauber durchlaufen.
- **`icon.ico` fehlt beim Build:** Einmalig `py -3 make_icon.py` (mit installiertem `pillow`) im Projektstamm ausführen.

---

## Komplette Update-Historie (2.0.0 bis 3.3.0)

Die vollständige technische Historie steht außerdem in `CHANGELOG.md` und im Programm unter *Hilfe → Änderungsprotokoll*.

### Version 3.4.0 (19.12.2026) – Windows-Feinschliff, KI-Chat & echter Tab-Modus
- **4 Windows-Fixes (Analyse der lokalen KI):** Anführungszeichen-Fix in `external_tools.py` (`_strip_outer_quotes()`), Fokus-Fix im Regex-Tester (`wait_visibility()` + `focus_force()`, `Escape` funktioniert wieder) sowie robustere Windows-Tests (`pdftotext`-Startversuch, deterministisches Mapping-Polling).
- **Größere, zentrierte Fenster + Font-Cache:** Einstellungen, Hilfe, MCP-Server-Konfiguration und KI-Fenster öffnen größer und mittig auf dem Bildschirm; Font-Cache beschleunigt das Öffnen der Einstellungen.
- **Echter, abschaltbarer Tab-Modus:** `Strg+N` / `Strg+O` öffnen neue Tabs statt den aktiven zu überschreiben (bereits offene Dateien werden fokussiert); Tab-Leiste komplett deaktivierbar für den klassischen Einzelfenster-Modus.
- **Multi-Turn-KI-Chat:** Gesprächsverlauf, optional Editor-Text als Kontext, Checkbox **„Immer im Vordergrund“**, Antworten per Klick übernehmen (Gesamten Text / Markierung ersetzen, am Cursor einfügen, als Diff vergleichen, kopieren – alles mit `Strg+Z` rückgängig).
- **Klickbare Code-Folding-Pfeile** (`▾` / `▸`) im Zeilennummern-Rand für Python & JSON, in den Einstellungen abschaltbar.
- **Windows-System-Design & DWM-Titelleiste:** Theme passt sich auf Wunsch dem Windows-Hell/Dunkel-Modus an, inkl. passender Titelleiste.
- **Rechtsklick-Onlinesuche:** Markierten Text im Web suchen; Suchmaschine unter *Einstellungen → Web & Plug-ins* einstellbar (Standard: google.com).
- **Ausführliche Hilfe** direkt in den Dialogen für Plug-ins und Externe Werkzeuge.
- **447 Tests grün** + `SMOKE-TEST OK`.

### Version 3.3.0 (19.12.2026) – 9 neue Power-Werkzeuge
1. **CSV-/Tabellen-Helfer** (*Extras → CSV-/Tabellen-Helfer …*): Automatische Trennzeichen-Erkennung (`,`, `;`, Tab), Formatierung als Markdown-Tabelle, Spalten-Sortierung (alphabetisch & numerisch inkl. deutschem Komma) sowie Spalten-Statistik (Anzahl, Summe, Durchschnitt, Min, Max).
2. **Vorlagen-Generator** (`Strg+Alt+N`): Grundstrukturen für YAML, HTML5, CSV, JSON und Markdown – manuell per Kürzel/Befehlspalette oder optional automatisch bei jeder neuen Datei (*Einstellungen → Tabs & Dateien*).
3. **Diff-Erweiterung:** Zwei beliebige offene Tabs direkt miteinander vergleichen (inkl. `F5`-Aktualisierung) sowie aktives Dokument direkt gegen die Zwischenablage vergleichen.
4. **Passwort-, UUID- & Hash-Generator:** Sichere Passwörter (`secrets`), UUID v4, SHA-256/MD5-Hashes und Unix-/ISO-8601-Timestamps direkt an der Cursor-Position erzeugen.
5. **Regex-Tester & Live-Matcher:** Reguläre Ausdrücke live am offenen Text testen, Treffer farblich hervorheben, Trefferliste anzeigen und Ersetzungen mit Vorschau & Undo-Block anwenden.
6. **E-Mail-/Datenschutz-Anonymisierer:** Namen, E-Mail-Adressen, IBANs und IP-Adressen vor dem Versand an eine Cloud-KI automatisch durch Platzhalter (`[EMAIL_1]`, `[IBAN_1]`, `[IP_1]`, `[NAME_1]`) ersetzen und per 1-Klick-Zurücktauschen wiederherstellen.
7. **Webhook- & Home-Assistant-Brücke:** Ausgehende Webhooks manuell oder beim Speichern feuern plus optionaler lokaler HTTP-Befehlsempfänger auf `127.0.0.1` (Tokens werden beim JSON-Export geschützt).
8. **Code-Folding als Option:** Einrückungsebenen (Python) und Klammerblöcke (JSON) per `Strg+Alt+F` oder Doppelklick auf die Zeilennummer auf-/zuklappen, `Strg+Alt+Umschalt+F` entfaltet alle (schaltbar unter *Einstellungen → Editor*).
9. **Externe Werkzeuge:** Frei konfigurierbare Programme und Skripte mit Platzhaltern (`{file}`, `{dir}`, `{line}`, `{selection}`), optionalem Kürzel und wählbarem Ausgabemodus (Ausgabefenster, Zwischenablage, Markierung ersetzen oder am Cursor einfügen).

### Version 3.2.0 (19.12.2026) – Drucken & direkter PDF-Export
- **Drucken (`Strg+P` / `⌘P`):** Helle HTML5-Druckansicht (`@media print`, gerendertes Markdown oder Quelltext mit Zeilennummern) im bevorzugten Browser inkl. System-Druckdialog.
- **Direkter PDF-Export (*Datei → Als PDF exportieren …*):** Reiner Standardbibliothek-PDF-1.4-Generator (DIN A4, Umlaute/WinAnsi inkl. `äöüÄÖÜß€`, Zeilenumbruch, Kopf-/Fußzeile, Zeilennummern), integriert in Befehlspalette & DE/EN-Hilfe.

### Version 3.1.0 (19.12.2026) – Diktat → KI-Feinschliff
- **Diktat → KI-Feinschliff (`Strg+Umschalt+D`):** 5 Modi (*Bereinigter Fließtext*, *Strukturierte Notiz*, *To-do-/Checkliste*, *E-Mail-Entwurf*, *Protokoll/Zusammenfassung*) über den aktiven KI-Anbieter, automatische Merkfunktion für den zuletzt diktierten Bereich.
- Neue Optionen unter *Einstellungen → Sprache & Diktat* (Auto-Feinschliff nach Diktat & Standard-Modus) inkl. DE/EN-Hilfe.

### Version 3.0.0 (19.12.2026) – KI-Assistent, MCP, Plug-ins & Produktivität
- **KI-Assistent (Multi-Provider):** Profile für Strata/LM Studio, Hermes Agent, Grok, OpenAI/ChatGPT, Claude, Gemini und Benutzerdefiniert – frei anpassbar, Einzel-/Gesamt-Reset, Verbindungstest, API-Key-Schutz beim JSON-Export.
- **Eigenständiger MCP-Server (`federcode_mcp.py`)** für die Anbindung externer KI-Clients.
- **Web-Link-Erkennung** (`Strg+Klick` & Rechtsklick) mit wählbarem bevorzugtem Browser sowie **Lexikon-Anbindung** (Wikipedia & Wiktionary DE/EN, `Strg+Alt+L`).
- **Plug-in-System** (*Extras → Plug-ins*, Fehlerfang pro Plug-in, Beispiel-Vorlage) & **Befehlspalette (`Strg+K`)**.
- **Eigene Textbausteine/Snippets** (`Strg+Alt+B`, `$CURSOR`, JSON-Export/-Import), **Emoji-Auswahl** (`Strg+Umschalt+E`, DE/EN-Suche) sowie einzeln schaltbare **Datei-Überwachung** & **Auto-Backup** mit Crash-Wiederherstellung.

### Version 2.6.0 (19.12.2026) – Einstellungen, Themes, Lesezeichen & Text-Werkzeuge
- Einstellungsfenster mit Reitern, Live-Schriftvorschau, Übernehmen-Button, Sitzungswiederherstellung und JSON-Export/-Import.
- Drei zusätzliche Farb-Themes neben Dunkel & Hell: **Nord**, **Sepia (Warm)** und **Hoher Kontrast**.
- **Lesezeichen** (`Strg+F2`, `F2` / `Umschalt+F2`) mit Markern in der Zeilennummern-Spalte pro Tab.
- **Text-Werkzeuge** (Groß-/Klein-/Titel-Schreibweise, Leerzeilen/Duplikate entfernen, Sortieren A→Z / Z→A, Base64 & URL kodieren/dekodieren) und **Wort-/Textstatistik** inkl. Lesezeit.

### Version 2.5.0 (19.12.2026) – Tabs, JSON/XML & Live-Markdown-Vorschau
- Ein- und ausschaltbare **Tab-Leiste & Sitzungswiederherstellung** (`Strg+T`, `Strg+W`, `Strg+Tab`, Mittelklick).
- **JSON- & XML-Werkzeuge** (`Strg+Alt+J` / `Strg+Alt+X`): Formatieren, Minifizieren und Prüfen mit Sprung zur Fehlerzeile/-spalte.
- **Live-Markdown-Vorschau** im Browser (`F12` / `Strg+Umschalt+P`) – reiner stdlib-Renderer inkl. Tabellen, Codeblöcken, Aufgabenlisten und XSS-Schutz.

### Version 2.4.1 (19.12.2026) – Bugfixes Auto-Schließen & Vorschläge
- Verschachtelte Klammern & deutsche QWERTZ-`AltGr`-Zeichen (`{ [ ] }`) sauber unterstützt.
- Schalter „Vorschläge“ deaktiviert nun auch Auto-Schließen & HTML-Endtags vollständig.
- Vorschlags-Popup präzise unter der Cursor-Spalte (inkl. Randklemmung, Zoom & JSON-Schlüssel-Update).
- Snippets-Fixes (Bash-`if`, mehrzeilige Einrückung, CSS-Bindestriche, PowerShell-Operatoren).

### Version 2.4.0 (13.12.2026) – Code-Vorschläge & Auto-Schließen
- **Code-Vorschläge beim Tippen** (`Strg+Leertaste`): Schlüsselwörter, Snippets mit Cursor-Ziel, Wörter & JSON-Schlüssel aus dem Dokument.
- **Auto-Schließen** für Klammern, Anführungszeichen und HTML-Endtags.

### Version 2.3.0 (12.12.2026) – Rechtschreibprüfung & Diktat
- **Rechtschreibprüfung (Windows):** Deutsch, Englisch oder beides (`F7`, Schalter `ABC` in der Statusleiste, in Code-Dateien nur Kommentare & Strings, isolierter Selbsttest).
- **Diktat per Mikrofon (Windows):** `F9` / Statusleiste (Windows-Spracheingabe `Win+H` oder klassische Spracherkennung).

### Version 2.2.1 (12.12.2026) – Stabilität & Zwischenablage
- Absturz der EXE bei `Strg+V` ohne Auswahl behoben; `Strg+A` überall korrigiert.
- Eigenes Einfügen/Kopieren/Ausschneiden inkl. Zeilenenden-Normalisierung, Kontextmenü und `crash.log`.

### Version 2.2.0 (10.12.2026) – Hilfe, DE/EN & Dark-Mode-Kontrast
- Durchsuchbares Hilfe-Fenster (`F1`) und Änderungsprotokoll im Programm.
- Sofortige Sprachumschaltung Deutsch/Englisch und „Einstellungen zurücksetzen“.
- Verbesserter Dark-Mode-Kontrast (aktiver Zeilenrahmen, Trennlinien, Markierungen).

### Version 2.1.0 & 2.1.1 (10.12.2026) – Dateien vergleichen & Browser-Vorschau
- **Dateivergleich** (nebeneinander/untereinander, Wort-Markierung, synchrones Scrollen, `F7`/`Umschalt+F7`).
- **Browser-Vorschau** mit Auto-Reload über lokalen `127.0.0.1`-Server.
- Fokus-Fixes für Windows-GUI-Tests, `run_tests.bat` und `--ohne-tests` in `build_exe.bat`.

### Version 2.0.0 (10.12.2026) – Modularer Neuaufbau
- Vollständige Modularisierung, eigener Scroll-/Zeilennummern-Engine (kein 32.767-px-Limit mehr), verbesserte Suche & Ersetzen (Wort, Regex, Auswahl, Rückwärts, 1-Schritt-Undo), Kodierungs- & Zeilenenden-Erkennung, Syntaxhervorhebung, Klammerprüfung, Zoom, Schreibschutz und erste automatische Tests.

---

## Projektstruktur & Regeln für lokale KI

```text
FederCode/
├── federcode.py                    # Einstiegspunkt des Editors
├── federcode_mcp.py                # Eigenständiger MCP-Server
├── smoke_test.py                   # Schneller Start- & GUI-Smoke-Test
├── run_tests.bat                   # Windows-Teststarter
├── make_icon.py                    # Erzeugt icon.ico & icon.png (mit Pillow)
├── REGELN_LOKALE_KI.md             # Verbindliche Entwicklungs- & Architekturregeln (≤ 300 Zeilen/Datei)
├── PROMPT_kurz_Update_3.6.0.md     # Fertiger Kurz-Prompt für lokale KI (Test, Build & Abnahme)
├── CHANGELOG.md                    # Vollständiges Änderungsprotokoll
├── federcode_app/                  # Alle Editor-, UI-, KI-, Tool- & Plugin-Module (118 Dateien)
├── packaging/                      # PyInstaller (.spec), WiX (.wxs) & Windows/macOS Build-Skripte
├── tests/                          # Automatisierte Unit- & GUI-Tests (45 Dateien, 447 Tests)
├── Beispiele/                      # Beispieldateien (Python, JSON, XML, Markdown, CSV, Log, ...)
└── plugins_example/                # Beispiel-Plug-in als Vorlage
```

Wer mit einer lokalen KI (z. B. LM Studio / Strata / Ollama) weiterentwickelt oder baut, findet in `REGELN_LOKALE_KI.md` die verbindlichen Leitplanken und in `PROMPT_kurz_Update_3.6.0.md` den direkt kopierbaren Arbeits-Prompt für Version 3.4.0.
