# Änderungen

Regel: Jede Änderung bekommt eine neue Versionsnummer (Fehlerkorrektur → 2.2.1,
neue Funktion → 2.3.0) und einen Abschnitt hier oben.

## 3.6.0 (2026-12-20)

### Neu & Verbessert (Windows-only Release, auf Basis von 3.5.1)
- **Sitzungs-Wiederherstellung standardmäßig AUS:** `restore_session` steht ab Werk auf `False` und ist prominent unter *Einstellungen → Allgemein* (*Letzte Sitzung beim Start wiederherstellen*) umschaltbar. Solange die Option deaktiviert ist, leert `save_session_tabs()` beim Beenden `session_tabs`, sodass beim nächsten Start garantiert keine alte Sitzung mehr geladen wird.
- **Neuer Reiter „Fenstergrößen“ in den Einstellungen:** Breite × Höhe (px) für **Einstellungen** (`1100×760`), **Hilfe & Änderungsprotokoll** (`1440×960`), **Befehlspalette** (`960×680`), **KI-Chat** (`1000×740`) und **KI-Ergebnis** (`920×680`) sind frei konfigurierbar (mit 90 %-Bildschirm-Cap, Zentrierung und „Standardgrößen wiederherstellen“). Mit der Option *Geänderte Dialoggrößen beim Schließen automatisch merken* bleiben per Maus vergrößerte Dialoge dauerhaft in `federcode_settings.json` gespeichert.
- **Performance-Optimierung für große HTML- & Code-Dateien (z. B. 156 KB+):**
  - **Früheres Viewport-Highlighting (`highlight.py`):** `FULL_CHARS` auf `35_000` (zuvor `200_000`), `MARGIN_LINES` auf `120` (zuvor `300`) und Schnellprüfung ab `450` Zeilen – große Dateien färben nur noch den sichtbaren Bereich ± 120 Zeilen.
  - **Langzeilen-Schutz:** Einzelzeilen über `4.000` Zeichen (z. B. minifiziertes HTML/CSS/JS) werden begrenzt gelext, ohne die umliegenden Zeilen ungefärbt zu lassen oder die Oberfläche einzufrieren.
  - **Flüssiges Tippen & Scrollen (`view_updates.py`, `links.py`):** Adaptives Debouncing für große Dokumente, Wortzahl- & Format-Cache pro Dokumentversion (Cursorbewegung ohne 156-KB-Vollscan), gezielte Klammer-/Tag-Prüfung erst bei Klammer/Tag am Cursor sowie Viewport-begrenztes Link-Highlighting.

## 3.5.1 (2026-12-20)

### Behoben
- **Absturz beim Exportieren/Importieren von API-Schlüsseln:** Der Klick auf *API-Schlüssel exportieren (PC-Umzug) …* bzw. *API-Schlüssel importieren …* löste `_tkinter.TclError: bad screen distance "0 12"` aus (Dialog „Unerwarteter Fehler"). Ursache: ein Tuple-Wert (`pady=(0, 12)`) als Option im `tk.Frame`-Konstruktor in `settings_tab_v35.py` – Tk parst Widget-Konstruktor-Optionen als Einzelwerte (Screen Distance), Tupel-Padding funktioniert nur in `pack()`/`grid()`. Das Padding sitzt jetzt korrekt im `pack()`-Aufruf; ein neuer Regressionstest (`tests/test_v35_features.py`) öffnet den Passwort-Dialog direkt.

### Geändert
- **Größere Fenster:** Einstellungsfenster `1100×700` (zuvor `860×660`), Befehlspalette `900×640` (zuvor `780×560`), Hilfe-Fenster `1440×960` (zuvor `1120×820`; 90 %-Bildschirm-Cap bleibt). Mindestgrößen unverändert (`780×580` bzw. `640×420`).
- Hilfetexte (DE/EN) und README auf die neuen Fenstergrößen aktualisiert.
- **User-Agent-Header** (`ai_client.py`, `lexicon.py`, `webhook_bridge.py`) leiten sich jetzt dynamisch aus `VERSION` ab – waren teils seit 3.0.0 bzw. 3.3.0 fest veraltet.

## 3.5.0 (2026-12-20)

### Neu & Verbessert (Windows-only Release)
- **Garantiert zentriertes Einstellungsfenster:** `settings_dialog.py` und `window_utils.py` bauen Dialoge versteckt (`withdraw()`) auf, zentrieren relativ zum Elternfenster mit Bildschirm-Clamping, zeigen dann via `deiconify()` an und sichern gegen Windows-WM-Resets auf `(0, 0)` per einmaligem `<Map>`/`after_idle`-Guard ab.
- **Größere Befehlspalette (`Strg+K`):** Öffnet jetzt mit `780×560` (Mindestgröße `640×420`, frei vergrößerbar, zentriert), sodass Befehlsnamen und Tastenkürzel bequem ohne Abschneiden lesbar sind.
- **Größeres Hilfe-Fenster (`F1`):** Öffnet jetzt mit `1120×820` (automatisch auf max. 90 % der Bildschirmbreite/-höhe begrenzt, zentriert, frei vergrößerbar).
- **Persistente Konfigurationsdatei (`federcode_settings.json`) & eigener Speicherpfad:**
  - Standalone-EXE speichert standardmäßig direkt neben der `.exe`.
  - MSI-Installer legt Schreibrechte für `Users` auf `INSTALLFOLDER` an (`<CreateFolder><Permission User="Users" GenericAll="yes" /></CreateFolder>`), sodass `federcode_settings.json` im Installationsordner liegt und bei MSI-Updates (`MajorUpgrade`) automatisch erhalten bleibt.
  - Automatischer AppData-Fallback bei schreibgeschützten Ordnern und saubere Test-Isolation via `FEDERCODE_CONFIG_DIR` / `FEDERCODE_CONFIG_PATH`.
  - Optionaler eigener Speicherort in *Einstellungen → Allgemein* (*Ordner wählen …* / *Standard wiederherstellen*, gespeichert in `config_location.json`).
- **Windows-DPAPI-Verschlüsselung (`secret_store.py`):** Alle KI-API-Keys, der MCP-API-Key und Webhook-Tokens werden unter Windows über `crypt32.dll` (`CryptProtectData` / `CryptUnprotectData`, `dpapi:v1:…`) verschlüsselt gespeichert. Kein Klartext-Key auf der Platte; Legacy-Klartext wird beim nächsten Speichern automatisch geschützt.
- **API-Schlüssel-Export/-Import für PC-Umzug (`key_migration.py`):** Passwortgeschützte `.fckeys`-Dateien (PBKDF2-HMAC-SHA256 mit 200.000 Iterationen, SHA-256-CTR + Encrypt-then-MAC mit HMAC-SHA256) direkt unter *Einstellungen → KI & MCP*.
- **Englischer MCP- & KI-System-Prompt + wählbare Antwortsprache (DE/EN):** Standard-System-Prompt auf Englisch für hohe Modellqualität; neue Einstellung `ai_response_language` (`de` / `en`) in *Einstellungen → KI & MCP* sowie `FEDERCODE_AI_LANG`-Override in `federcode_mcp.py`.

---

## 3.4.0 – 19.12.2026

### Neu
- **Interaktiver KI-Chat (`Strg+Alt+C`):** Multi-Turn-Gesprächsverlauf, optionaler Editor-Kontext, direkte Übernahme ins Hauptfenster (Gesamten Text ersetzen, Markierung ersetzen, Am Cursor einfügen, Als Diff vergleichen, Kopieren) sowie Checkbox **„Immer im Vordergrund“** (`-topmost`) im KI-Chat und KI-Antwortfenster.
- **Echter Tab-Modus (`Ansicht → Tab-Modus aktivieren` / `Einstellungen → Tabs & Dateien`):** `Strg+N` und `Strg+O` öffnen echte neue Tabs statt den aktuellen Tab zu überschreiben; bei Bedarf komplett abschaltbar für reinen Einzelfenster-Modus.
- **Klickbare Code-Folding-Pfeile (`▾` / `▸`):** Direkt im Zeilennummern-Rand bei Python- und JSON-Dateien (Einzelklick faltet/entfaltet, separat abschaltbar unter *Einstellungen → Editor*).
- **Windows-System-Design & native Titelleiste:** Neue Design-Option **„Windows-System (Auto)“** (automatische Hell/Dunkel-Erkennung unter Windows & macOS) sowie automatische Anpassung der Windows-10/11-Titelleiste (`DWMWA_USE_IMMERSIVE_DARK_MODE`).
- **Rechtsklick → Onlinesuche:** Markierten Text (oder Wort unter dem Cursor) direkt per Rechtsklick online suchen; Suchmaschine konfigurierbar unter *Einstellungen → Web & Plugins* (Standard: `google.com`, plus DuckDuckGo, Bing, Ecosia, Startpage & Benutzerdefiniert).
- **Ausführliche Hilfe direkt bei Plug-ins & Externen Werkzeugen:** Neue Schaltflächen *„Plug-in-Hilfe & Anleitung“* und *„Hilfe & Beispiele“* mit fertigen Beispielen für Windows & macOS.

### Geändert
- Größere, mittig zentrierte und frei vergrößerbare Fenster für **Einstellungen** (860×680), **Hilfe** (980×720), **MCP-Konfiguration** (840×620) und **KI-Fenster** (820×640 / 780×580) sowie **Font-Cache** im Einstellungsdialog (~1 s schneller ab dem 2. Öffnen).

### Behoben
- **Windows-Bug in `external_tools.py`:** Äußere Anführungszeichen aus `shlex.split(..., posix=False)` werden unter Windows sauber entfernt.
- **Windows-Fokus-Fix:** Zentraler `focus_after_map`-Helper verhindert verschlucktes `<Escape>` nach dem Dialog-Mapping.
- **Windows-sichere Tests:** Echter Startversuch für `pdftotext` in `test_print_pdf.py` und deterministisches Mapping-Polling in `test_gui_more.py`.

## 3.3.0 – 19.12.2026

### Neu
- **CSV-/Tabellen-Helfer (`Extras → CSV-/Tabellen-Helfer …`):** Automatische Trennzeichen-Erkennung (`,`, `;`, Tab), Formatierung als ausgerichtete Markdown-Tabelle, Spaltensortierung (alphabetisch & numerisch inkl. deutschem Komma) sowie Spaltenstatistik (Anzahl, Summe, Durchschnitt, Min, Max).
- **Vorlagen-Generator (`Strg+Alt+N`):** Grundstrukturen für YAML, HTML5, CSV, JSON und Markdown, manuell einfügbar oder optional automatisch bei neuen Dateien (*Einstellungen → Tabs & Dateien*).
- **Diff-Erweiterung:** Zwei offene Tabs vergleichen (inkl. Live-Aktualisieren per `F5`) sowie aktuelles Dokument direkt mit der Zwischenablage vergleichen.
- **Passwort-, UUID- & Hash-Generator:** Sichere Passwörter (`secrets`), UUID v4, SHA-256 & MD5 sowie Unix- und ISO-8601-Zeitstempel direkt am Cursor einfügen.
- **Regex-Tester & Live-Matcher:** Live-Hervorhebung aller Treffer im Editor, Trefferliste mit Sprungfunktion, Ersetzungsvorschau (`re.sub`) und Anwenden im Undo-Block.
- **E-Mail-/Datenschutz-Anonymisierer:** Ersetzt E-Mails, IBANs, IPv4/IPv6 und Personennamen konsistent durch Platzhalter (`[EMAIL_1]`, `[IBAN_1]`, `[IP_1]`, `[NAME_1]`) mit 1-Klick-**Zurücktauschen** pro Sitzung.
- **Webhook- & Home-Assistant-Brücke:** Ausgehende JSON-Webhooks (manuell oder automatisch beim Speichern, optionales Bearer-Token – nie im JSON-Export) sowie optionaler lokaler HTTP-Befehls-Listener auf `127.0.0.1` (`status`, `insert_text`, `new_tab`, `open_file`, `notify`, optionales `X-FederCode-Token`).
- **Code-Folding als Option (Python & JSON):** Faltet Einrückungs- bzw. Klammerblöcke per `Strg+Alt+F` / `Strg+Alt+Umschalt+F` oder Doppelklick auf die Zeilennummer mittels `elide=True` (Dokumenttext bleibt beim Speichern 100 % unverändert).
- **Externe Werkzeuge:** Konfigurierbare Programme/Skripte mit Platzhaltern (`{file}`, `{dir}`, `{filename}`, `{stem}`, `{line}`, `{selection}`), optionalem Tastenkürzel und 4 Ausgabemodi (Fenster, Zwischenablage, Ersetzen, Einfügen) in Menü und Befehlspalette (`Strg+K`).

## 3.2.0 – 19.12.2026

### Neu
- **Drucken (`Datei → Drucken …`, `Strg+P` / `⌘P`):** Erzeugt eine helle, druckoptimierte HTML5-Druckansicht (`@media print`, DIN A4, Kopfzeile mit Titel & Datum, gerendertes Markdown bei `.md`-Dateien bzw. Quelltext mit optionalen Zeilennummern) und öffnet sie im eingestellten bevorzugten Browser (Fallback: System-Standard) inkl. automatischem System-Druckdialog.
- **Direkter PDF-Export (`Datei → Als PDF exportieren …`):** Reiner Python-Standardbibliothek-PDF-1.4-Generator (`pdf_export.py`) ohne Fremdpakete – DIN A4, mehrseitig, deutsche Umlaute & Sonderzeichen (`äöüÄÖÜß€–„“°§` via WinAnsi/cp1252), sicherer Fallback für Emojis/Sonderzeichen, automatischer Zeilenumbruch, Kopfzeile (Titel + Datum), Fußzeile (`Seite X / Y` bzw. `Page X / Y`) und optionale Zeilennummern.
- **Integration & Hilfe:** Beide Aktionen auch über die Befehlspalette (`Strg+K`), Tastenkürzel-Übersicht, vollständige DE/EN-Übersetzungen und neues DE/EN-Hilfekapitel.

## 3.1.0 – 19.12.2026

### Neu
- **Diktat → KI-Feinschliff (`Strg+Umschalt+D`):** Verwandelt diktierten Text (oder jede Auswahl bzw. das gesamte Dokument) über den aktiven KI-Anbieter (Strata, Hermes Agent, Grok, OpenAI/ChatGPT, Claude, Gemini, Benutzerdefiniert) in 5 Modi: **Bereinigter Fließtext**, **Strukturierte Notiz**, **To-do- / Checkliste**, **E-Mail-Entwurf** und **Protokoll / Zusammenfassung** – asynchron im Hintergrund mit themegestyltem Vorschau-Dialog (**Ersetzen**, **Am Cursor einfügen** mit 1-Schritt-Undo & Schreibschutz-Prüfung, **Kopieren**).
- **Diktat-Bereichsverfolgung & Auto-Start:** Merkt sich beim SAPI-Diktat automatisch den zuletzt diktierten Abschnitt; unter *Einstellungen → Sprache & Diktat* lassen sich **Nach Diktat automatisch KI-Feinschliff öffnen** und der **Standard-Modus** konfigurieren.
- **Integration & Hilfe:** Einträge unter *Extras → KI-Assistent*, im Diktat-Menü, im Kontextmenü und in der Befehlspalette (`Strg+K`), vollständige DE/EN-Übersetzungen sowie neues DE/EN-Hilfekapitel.

## 3.0.0 – 19.12.2026

### Neu
- **KI-Assistent (Multi-Provider) & MCP-Server:** Fertige, vollständig anpassbare Profile für **Strata / LM Studio (lokal)**, **Hermes Agent**, **Grok (xAI)**, **OpenAI / ChatGPT**, **Claude (Anthropic)**, **Gemini (Google)** und **Benutzerdefiniert** im neuen Einstellungs-Reiter *KI & MCP* – inkl. **Profil zurücksetzen**, **Alle Profile zurücksetzen**, **Verbindung testen**, automatischem **API-Key-Schutz beim Einstellungs-JSON-Export** sowie eigenständigem stdlib-only **MCP-Server** (`federcode_mcp.py`, JSON-RPC 2.0 über `stdio`) mit kopierbarem Konfigurations-Snippet.
- **Web-Link-Erkennung & bevorzugter Browser:** `http://`, `https://` und `www.`-Links im Text werden dezent unterstrichen und per `Strg+Klick` oder Rechtsklick im gewählten Browser (System, Edge, Chrome, Firefox, Brave oder eigener Pfad) geöffnet.
- **Lexikon-Anbindung:** Markiertes Wort (oder Wort unter dem Cursor) per `Strg+Alt+L` oder Rechtsklick bei Wikipedia oder Wiktionary (DE/EN) nachschlagen – im themegestylten Info-Fenster mit Offline-Timeout.
- **Plug-in-System:** Optionale `.py`-Plug-ins aus dem Benutzerordner (`Extras → Plug-ins`) mit Ein/Aus-Schalter, Fehlerfang pro Plug-in und 1-Klick-Beispiel-Vorlage.
- **Befehlspalette (`Strg+K`):** Blitzschnelle Live-Suche über alle Aktionen, Themes, Text-/KI-Werkzeuge, Lexikon, Snippets, Emojis und Plug-ins.
- **Eigene Textbausteine (Snippets):** Verwaltung unter *Extras → Textbausteine*, Einfügen per Kürzel (`Strg+Alt+B`), `$CURSOR`-Platzhalter und JSON-Export/-Import.
- **Datei-Überwachung & Auto-Backup:** Beide einzeln in *Einstellungen → Tabs & Dateien* aktivier-/deaktivierbar (extern geänderte Dateien erkennen + periodische Crash-Sicherung ungespeicherter Tabs mit Wiederherstellung).
- **Emoji-Auswahl (`Strg+Umschalt+E`):** 6 Kategorien, DE/EN-Live-Suche und „Zuletzt verwendet“.
- **Ausführliche DE/EN-Hilfe** für alle neuen 3.0.0-Funktionen.

## 2.6.0 (19.12.2026)

### Neu
- **Einstellungen-Upgrade:** 5 übersichtliche Reiter (*Allgemein*, *Editor*, *Tabs & Dateien*, *Vorschau & Vergleich*, *Sprache & Diktat*), Live-Schriftvorschau, **Übernehmen**-Button, Schalter *Sitzung beim Start wiederherstellen*, durchgängige Theme-Optik sowie **Exportieren/Importieren** als JSON.
- **Zusätzliche Farb-Themes:** *Nord*, *Sepia (Warm)* und *Hoher Kontrast* neben *Dunkel* und *Hell* (*Ansicht → Design* und *Einstellungen*), alle WCAG-kontrastgeprüft.
- **Lesezeichen im Text:** `Strg+F2` zum Setzen/Entfernen, `F2` / `Umschalt+F2` zum Springen (Wrap-around), Marker in der Zeilennummern-Spalte und Erhalt pro Tab (*Bearbeiten → Lesezeichen*).
- **Text-Werkzeuge (*Extras → Text-Werkzeuge*):** GROSSBUCHSTABEN, kleinbuchstaben, Titel-Schreibweise, Leerzeilen entfernen, Zeilen sortieren (A→Z / Z→A), doppelte Zeilen entfernen sowie Base64 & URL kodieren/dekodieren (für Auswahl oder Ganztext, mit 1-Schritt-Undo und Schreibschutz-Prüfung).
- **Wort- & Textstatistik:** Klick auf den Zähler in der Statusleiste (oder *Extras → Textstatistik …*) zeigt Wörter, Zeichen (mit/ohne Leerzeichen), Zeilen, nicht-leere Zeilen, Absätze und geschätzte Lesezeit für Dokument und Auswahl.

## 2.5.0 – 19.12.2026

### Neu

- **Ein- und ausschaltbare Tabs & Sitzung (persistent):**
  - Mehrere Dateien parallel in Tabs bearbeiten (Strg+T / „+“-Button, Strg+W / „×“ / Mittelklick, Strg+Tab / Strg+Umschalt+Tab).
  - Über *Ansicht → Tab-Leiste anzeigen* komplett ausblendbar (0 px Platzbedarf); Einstellung bleibt beim Neustart erhalten.
  - Offene gespeicherte Dateien und aktiver Tab werden beim Beenden gemerkt und beim Neustart automatisch wiederhergestellt.
- **JSON- & XML-Werkzeuge (*Extras → JSON / XML*):**
  - JSON & XML formatieren (Strg+Alt+J / Strg+Alt+X), minifizieren und prüfen (100 % stdlib).
  - Bei Syntaxfehlern springt der Cursor direkt auf Fehlerzeile und -spalte; Strg+Z macht alles in einem Schritt rückgängig.
- **Ein- und ausschaltbare Live-Markdown-Vorschau im Browser (persistent):**
  - Reiner stdlib-Markdown-Renderer (Überschriften, Tabellen, Codeblöcke, Listen, Aufgabenlisten, Blockzitate, XSS-Schutz, Dark-/Light-Design) mit Live-Neuladen.
  - Ein- und ausschaltbar über *Extras → Markdown-Vorschau aktivieren* (bleibt beim Neustart erhalten).

## 2.4.1 – 19.12.2026

### Behoben

- **Auto-Schließen – verschachtelte Klammern & AltGr (QWERTZ):**
  - Verschachtelte Klammern (`((`, `[[`, `{{`) fügen jetzt korrekt ein neues Paar ein, statt
    über das folgende Schließzeichen hinwegzuspringen.
  - Auf deutschen Windows-Tastaturen (QWERTZ) funktioniert AltGr (`Ctrl+Alt`) für `{`, `[`,
    `]`, `}` (ebenso `Option` auf macOS), während echte Tastenkürzel (reines `Strg+…`,
    `Win`/`⌘`) weiter ignoriert werden.
  - Der Schalter **„Vorschläge“** in der Statusleiste (bzw. in den Einstellungen) schaltet
    jetzt wie in der Hilfe beschrieben auch das Auto-Schließen und HTML-Endtags komplett ab.
- **Vorschlags-Fenster:**
  - Positioniert sich jetzt über `bbox("insert")` direkt unter der Cursor-Spalte statt am
    linken Zeilenanfang und klemmt sauber am rechten und unteren Bildschirmrand (auch nach
    Scrollen/Zoomen).
  - Aktualisiert die Listbox-Schrift beim Zoomen (`Strg+Mausrad` / `Strg++` / `Strg+-`).
  - Der Dokument-Cache berücksichtigt jetzt auch die Sprache (`(version, lang)`), sodass
    JSON-Schlüssel sofort nach manuellem Sprachwechsel erscheinen.
- **Snippets, Bindestriche & macOS:**
  - Syntaxfehler im Bash-`if`-Snippet behoben (`]]]` → `]]`).
  - Mehrzeilige Snippets übernehmen jetzt die führende Einrückung der aktuellen Zeile.
  - Bindestriche in CSS-Eigenschaften (`background-color`) und PowerShell-Operatoren (`-eq`)
    werden beim Tippen sauber als Präfix erkannt.
  - Auf macOS bleibt der Vorschlags-Shortcut auf `Strg+Leertaste` (`⌃Leertaste`), statt über
    `key_seq()` auf `⌘+Leertaste` (Spotlight) umgebogen zu werden.
- **Tests & Doku:**
  - Tkinter-Callback-Exception in `tests/test_gui_more.py` behoben (`winfo_ismapped()`).
  - Neue Checkliste `REGELN_LOKALE_KI.md` für die lokale KI ergänzt; Build-Prompts auf `2.4.1`
    aktualisiert.

## 2.4.0 – 13.12.2026

### Neu

- **Code-Vorschläge beim Tippen:** Ein kleines Fenster schlägt Schlüsselwörter der jeweiligen
  Sprache, fertige Bausteine (Snippets) und Wörter aus dem Dokument vor.
  - Es öffnet automatisch nach 2 Zeichen (kurz verzögert, damit es nicht beim
    Zwischendurchtippen dazwischenkommt) oder sofort per **Strg+Leertaste**; **Tab** oder
    **Enter** übernimmt den markierten Vorschlag, **Esc** schließt, **↑/↓** wählen aus.
  - Snippets werden mit Cursor-Ziel eingefügt (z. B. `for` → `for …:` mit dem Cursor am
    Richtplatz), das getippte Präfix wird dabei ersetzt, nicht angehängt.
  - **JSON:** Zusätzlich werden Schlüssel vorgeschlagen, die im selben Dokument schon
    vorkommen (zuerst, in der Reihenfolge ihres Auftretens).
  - Ein/aus: Schalter **„Vorschläge“** in der Statusleiste neben „Rahmen“ (gespeichert wie
    alle Einstellungen; „Einstellungen zurücksetzen“ schaltet ihn ein).
  - Das Fenster folgt dem gewählten Farbschema und schließt von selbst, wenn der Cursor
    wegspringt oder der Fokus das Programm verlässt.
- **Auto-Schließen:** Klammern und Anführungszeichen schließen sich beim Eintippen selbst;
  der Cursor bleibt in der Mitte, das Schließzeichen noch einmal eintippen springt darüber
  weg (statt doppelt). Eine markierte Auswahl wird eingeschlossen und bleibt markiert.
  - **HTML:** Nach dem Tag-Namen ergänzt `>` das Endtag (bei `<br>`, `<img>` & Co. nicht)
    und rückt den Cursor davor ein; eingerückt wird passend zur Zeile.
  - Ein Apostroph in Wortmitte (`don't`) bleibt einfach stehen – nur am Wortanfang entsteht
    ein Paar.

### Geändert

- Die Schlüsselwort-Listen stammen jetzt aus einer gemeinsamen Quelle (`keywords.py`):
  Syntaxfärbung und Vorschläge verwenden dieselben Wörter.
- 48 neue Tests (`test_completer.py`, `test_autoclose.py`, `test_gui_completion.py` –
  Tippen wird per `event_generate` simuliert).

## 2.3.0 – 12.12.2026

### Neu

- **Rechtschreibprüfung (Windows)** mit der eingebauten Windows-Prüfung (ISpellChecker, ab
  Windows 8), angebunden über `ctypes` – keine Zusatzbibliothek.
  - Deutsch, Englisch oder **„Deutsch + Englisch“** (ein Wort gilt nur als falsch, wenn es in
    beiden Sprachen falsch ist).
  - Rote Unterstreichung; Rechtsklick auf das Wort: Vorschläge (ein Rückgängig-Schritt),
    „zum Wörterbuch hinzufügen“, „Ignorieren (bis zum Beenden)“.
  - Nur der sichtbare Bereich, verzögert nach dem Tippen, zeilenweise mit Zwischenspeicher.
    Text/Markdown komplett, Code-Dateien nur Kommentare und Strings; Links, Mail-Adressen,
    Escape-Folgen, Platzhalter, Wörter mit Ziffern/Unterstrich und camelCase werden übersprungen.
  - Schnell schalten: **„ABC ✓ DE“** in der Statusleiste neben „Rahmen“ (Klick = ein/aus,
    Rechtsklick = Sprache), **F7**, *Extras → Rechtschreibprüfung / Rechtschreib-Sprache*,
    Einstellungsdialog. Gespeichert; „Einstellungen zurücksetzen“ schaltet sie aus.
  - **Sicherheit:** Selbsttest in einem eigenen Prozess beim ersten Einschalten und nach jedem
    Update (FederCode startet sich mit `--spell-selftest`); stürzt er ab oder schlägt fehl,
    bleibt die Prüfung aus und die Statusleiste nennt den Grund. Jeder Fehler während der
    Prüfung schaltet sie aus und landet in `crash.log`. Die COM-Methodennummern sind mit ihrer
    Quelle (Windows-Header `spellcheck.h`) dokumentiert und werden mit nachgebauten
    COM-Objekten getestet.
  - macOS/Linux: ausgeblendet.
- **Diktat per Mikrofon (Windows):** „Diktat“ in der Statusleiste oder **F9**.
  - Standard: Windows-Spracheingabe (Win+H wird per `SendInput` gesendet, nachdem Strg/
    Umschalt/Alt losgelassen sind).
  - Alternativ (*Extras → Diktat-Methode*): klassische Windows-Spracherkennung (System.Speech
    in einem PowerShell-Prozess), fügt erkannten Text an der Cursorposition ein
    („● Hört zu …“), Deutsch oder Englisch; braucht ein Spracherkennungs-Paket.
  - macOS: Hinweis auf das System-Diktat (zweimal Fn).
- Prüfliste für den Test von Hand unter Windows (README und Hilfe).

### Geändert

- Meldungen in der Statusleiste bleiben jetzt 8 Sekunden stehen, statt sofort von der
  Format-Info überschrieben zu werden.
- 46 neue Tests (`test_spell.py`, `test_spell_com.py`, `test_speech.py`, Emoji-Prüfung der
  Hilfetexte in `test_help.py` – ein Emoji im Hilfetext brachte die Tk-Suche zum Absturz).

## 2.2.1 – 12.12.2026

### Behoben

- **Absturz der EXE bei Strg+V (Einfügen).** Gemeldet von Basti mit dem Traceback
  `editor_widget.py, line 82, in _proxy → _tkinter.TclError: text doesn't contain any
  characters tagged with "sel"`, ausgelöst aus `mainloop()`.
  *Ursache:* Tks eingebautes Einfügen macht unter Windows (nicht unter Linux/X11, deshalb fiel
  es in den Tests nie auf) zuerst `catch {$w delete sel.first sel.last}` – ohne markierten Text
  schlägt das Löschen fehl, und das ist dort **gewollt**, `catch` schluckt den Fehler. Unser
  Vermittler (`_proxy`, seit 2.0.0, meldet Änderungen für Färbung/Statusleiste) war aber ein
  **Python-Befehl** im Text-Widget. Fehler aus einem Python-Befehl, den Tcl aufruft, merkt sich
  Python zusätzlich und wirft sie aus `mainloop()` – `catch` half nichts mehr, `mainloop()`
  brach ab, und die EXE ohne Konsole beendete sich ohne Meldung. Es betraf jedes Einfügen ohne
  Auswahl (mit Auswahl klappte es), ebenso Tks Standard-Ausschneiden/Kopieren ohne Auswahl.
  *Fix:* Der Vermittler ist jetzt ein kleines **Tcl-Programm** (`::federcode_proxy`), das
  Ergebnis, Fehler und Fehlercode unverändert durchreicht; Python wird nur nach erfolgreichen
  Änderungen benachrichtigt, und Fehler in diesem Rückruf werden gemeldet statt `mainloop()` zu
  beenden.
- **Strg+A** markierte unter Linux nicht alles (Tk-Standard dort: Zeilenanfang) – jetzt überall
  „Alles markieren“.

### Neu

- **Eigene Handler für Einfügen/Kopieren/Ausschneiden** (`clipboard_actions.py`): fangen Fehler ab und
  melden sie in der Statusleiste (leere Zwischenablage, Bild/Dateien statt Text, Zwischenablage
  von anderem Programm belegt); Zeilenenden aus der Windows-Zwischenablage (CRLF) werden zu LF;
  Schreibschutz wird respektiert; „Auswahl ersetzen + Einfügen“ ist **ein** Rückgängig-Schritt.
- **Rechtsklick-Menü** im Text: Ausschneiden, Kopieren, Einfügen, Alles markieren.
- **Sicherheitsnetz gegen stilles Beenden** (`crash_guard.py`): unerwartete Fehler werden in
  `crash.log` geschrieben (Windows `%APPDATA%\FederCode\crash.log`, sonst neben
  `settings.json`) und in einem Meldungsfenster angezeigt; FederCode läuft weiter. Gilt für
  Tk-Rückrufe, Fehler aus `mainloop()`, Threads und `sys.excepthook`. Das Meldungsfenster
  erscheint höchstens 3-mal pro Sitzung; die Logdatei wird bei 512 KB rotiert.

### Geändert

- Tests: 26 neue Tests (`tests/test_paste.py`), darunter die genaue Windows-Abfolge des
  Einfügens innerhalb von `mainloop()`; der Test schlägt mit 2.2.0 fehl.
- Hilfe-Prompts für die lokale KI bereinigt und umbenannt: `PROMPT_kurz_Update_2.2.1.md`.

## 2.2.0 – 10.12.2026

### Behoben

- **Dark Mode: Der Rahmen um die aktive Zeile war unsichtbar.**
  *Ursache:* Seit 2.0.0 wurde der Rahmen als Tk-Text-Tag mit `relief="solid"` gezeichnet.
  Bei solchen Tag-Rahmen lässt sich die Rahmenfarbe **nicht einstellen**; Tk leitet sie aus
  der Hintergrundfarbe ab und nimmt dafür einen sehr dunklen Ton – schwarz auf dunkelgrau
  ist praktisch unsichtbar (im hellen Design fiel es nicht auf). Die eingestellte Rahmenfarbe
  `active_border` konnte so nie wirksam werden.
  *Fix:* Der Rahmen wird jetzt aus vier 1-Pixel-Linien in der Themenfarbe gezeichnet
  (`federcode_app/line_frame.py`), im Dark Mode ein kräftiges Blau (`#3aa0f0`). Er folgt dem
  Cursor, dem Scrollen und der Fenstergröße und umschließt bei Zeilenumbruch alle
  Bildschirmzeilen der logischen Zeile.
- **Weitere Dark-Mode-Farben mit zu wenig Kontrast** (alle geprüft und angehoben): aktive
  Zeile, Trennlinie der Zeilennummern, Auswahl, passende Klammer, Fundstellen,
  Leerzeichen am Zeilenende, Vergleichsfarben. Neuer Test `tests/test_theme_contrast.py`
  rechnet das WCAG-Kontrastverhältnis aller Farbpaare in beiden Designs nach und schlägt
  bei zu schwachen Werten fehl.
- `menus.py`: Unter Windows/Linux stand im Menü „Ansicht“ ein doppelter Trennstrich.

### Neu

- **Hilfe-Fenster** (Hilfe → Hilfe anzeigen oder **F1**): erklärt Dateien, Kodierung,
  Bearbeiten, Suchen/Ersetzen, Ansicht, Syntax, Vergleich, HTML-Vorschau, Einstellungen,
  Statusleiste, alle Tastenkürzel (auf dem Mac mit ⌘/⇧) und Fehlerbehebung. Mit
  Abschnittsliste, Scrollen und **Suche** (Enter/Umschalt+Enter/F3, Strg+F, Esc schließt).
- **Änderungsprotokoll im Programm** (Hilfe → Änderungsprotokoll): Kurzfassung aller Versionen
  in der gewählten Sprache. Es liegt als Python-Modul (`changelog_data.py`) im Programm und
  ist deshalb automatisch in der EXE und in der Mac-App enthalten.
  `tests/test_help.py` prüft, dass es zu `CHANGELOG.md` passt.
- **Sprache Deutsch (Standard) / English** für die ganze Oberfläche: Menüs, Dialoge,
  Meldungen, Statusleiste, Suchleiste, Vergleichsfenster, Hilfe, Änderungsprotokoll.
  Einstellung: Einstellungen → Sprache. **Umschalten wirkt sofort**, kein Neustart; gespeichert
  in `settings.json` (`language`). Aufbau: `i18n.py` (`tr()`), Wörterbücher `i18n_en*.py`;
  `tests/test_i18n.py` stellt sicher, dass **jeder** Text eine englische Übersetzung hat.
  Tastenkürzel heißen auf Englisch Ctrl/Shift.
- **Einstellungen zurücksetzen** (Einstellungen-Fenster: „Auf Standard zurücksetzen …“, und
  Ansicht → Einstellungen zurücksetzen …) mit Sicherheitsfrage. Zurückgesetzt wird alles
  (Design, Schrift, Sprache → Deutsch, Schalter, Vergleichs-/Vorschau-Optionen);
  **„Zuletzt geöffnet“ und Fensterlage bleiben** erhalten.

### Geändert

- F1 öffnet die Hilfe; die Tastenkürzel-Übersicht kennt F1.
- Tests: 2.2.0 hat deutlich mehr automatische Tests (Übersetzungen, Hilfe, Änderungsprotokoll,
  Kontrast, Sprachwechsel, Zurücksetzen, Rahmen).

## 2.1.1 – 10.12.2026

### Behoben

- **Build brach ab, weil 5 GUI-Tests fehlschlugen** (`tests/test_gui_diff.py`, gemeldet auf
  Windows mit Python 3.14.6): *Das Programm war nicht kaputt, die Tests waren nicht
  fokus-fest.* Ursache: Die Tests simulierten Tastendrücke (F5, F7, Umschalt+F7, Strg+L,
  F12, Strg+Umschalt+P) mit `event_generate`. Tk leitet Tastenereignisse an das Widget
  mit dem **Tastaturfokus** um; hat das Programm keinen Fokus (unter Windows z. B. weil
  die Konsole des Builds oder ein anderes Fenster im Vordergrund ist), wird der
  Tastendruck **stillschweigend verworfen**. Folgen, je Test:
  - `test_both_layouts_and_setting_remembered`: Strg+L kam nicht an, Layout blieb
    „stacked“ statt „side“.
  - `test_scroll_together_and_navigation`: F7 kam nicht an, Position 0 statt 2.
  - `test_menu_editor_vs_file_and_refresh`: F5 kam nicht an, der Vergleich wurde nicht
    aktualisiert, `identical` blieb False.
  - `test_saved_file_and_reload_on_save` und `test_never_saved_text_and_close_stops_server`:
    F12 / Strg+Umschalt+P kamen nicht an, der Browser wurde nie „geöffnet“.
  Auf Linux (ohne Fenstermanager) hat der Fokus immer geklappt, deshalb liefen alle 148
  Tests dort durch. Nachgestellt und bestätigt: Xvfb + Fenstermanager + ein anderes
  Fenster, das den Fokus hält, ergibt exakt diese 5 Fehler mit denselben Meldungen.
- **Tests:** neuer Helfer `GuiTestCase.press()` erzwingt den Fokus (`focus_force`), prüft
  ihn und schickt erst dann die Taste; gelingt das nicht, schlägt der Test mit klarer
  Meldung fehl (statt einen verlorenen Tastendruck als Programmfehler auszugeben).
- **Vergleichsfenster:** holt sich beim Öffnen den Tastaturfokus (`focus_force`), damit
  F7 / F5 / Strg+L sofort wirken, auch wenn vorher ein anderes Fenster aktiv war.
- Geprüft und als Ursache ausgeschlossen: echte Benutzer-Einstellungen (die Tests
  setzen `APPDATA` auf einen Temp-Ordner), CRLF-Dateien (der Vergleich normalisiert
  Zeilenenden, mit Test geprüft), Tk-Version (Python 3.14.6 für Windows bringt Tk 8.6).

### Geändert

- `build_exe.bat`: führt die Tests weiterhin aus, listet fehlgeschlagene Tests **namentlich**
  auf und schreibt das Protokoll nach `build\test_protokoll.txt`. Neue Option
  `build_exe.bat --ohne-tests` baut ohne Tests (mit deutlicher Warnung); `--hilfe` zeigt
  die Hilfe.
- Neu: `run_tests.bat` (Tests ohne Bauen; auch einzelne Module, z. B.
  `run_tests.bat tests.test_gui_diff -v`).

## 2.1.0 – 10.12.2026

### Neu

- **Dateien vergleichen** (*Extras → Dateien vergleichen …*): Editor-Inhalt gegen eine
  Datei oder zwei beliebige Dateien. Umschaltbar **nebeneinander / untereinander**
  (Knopf im Vergleichsfenster, Strg+L; die letzte Wahl wird in den Einstellungen
  gemerkt). Hinzugefügt / entfernt / geändert farbig, Wort- und Zeichenunterschiede in
  geänderten Zeilen, gemeinsames Scrollen, F7 / Umschalt+F7 zum nächsten/vorherigen
  Unterschied mit Zähler, *Leerzeichen ignorieren*, *Groß/klein ignorieren*,
  *Aktualisieren* (F5). Nur Anzeige. Logik in `diff_logic.py` (difflib, ohne GUI).
- **Vorschau im Browser** (Strg+Umschalt+P oder F12): lokaler Webserver nur auf
  127.0.0.1 mit zufälligem freien Port für den Ordner der Datei (CSS/JS/Bilder mit
  relativen Pfaden funktionieren). Eingefügtes Mini-Skript fragt `/__fc_version` ab und
  lädt die Seite nach jedem Speichern neu (Scrollposition bleibt). Option
  *Vorschau: auch ungespeicherte Änderungen zeigen* (Standard: aus). Ungespeicherte
  Datei: Rückfrage „speichern“ oder „Vorschau aus dem Editor“. Server stoppt beim
  Beenden. Logik in `preview_server.py` (ohne GUI).
- **macOS-Unterstützung:** ⌘ statt Strg für alle Kürzel und Menütexte, App-Menü mit
  *Über*, *Einstellungen …* (⌘,) und *Beenden* (⌘Q), Dateien aus Dock/Finder
  („Öffnen mit“) über `::tk::mac::OpenDocument`, Hinweis im Hilfe-Menü, Schrift
  SF Mono/Menlo, Einstellungen unter `~/Library/Application Support/FederCode/`.
  Drag & Drop per ctypes nur noch auf Windows, DPI-Code nur auf Windows.
- **Mac-Bau:** `packaging/FederCode_mac.spec` (FederCode.app mit Info.plist und
  Dokumenttypen für Textdateien), `mac_info_plist.py`, `make_icns.sh` (sips/iconutil),
  `build_mac.sh` (Tests, App, DMG per hdiutil, optional create-dmg), `icon.png`
  (1024 px) und `PROMPT_fuer_lokale_KI_macOS_App_und_DMG.md`.
- Neue Module: `diff_logic.py`, `diff_window.py`, `diff_open.py`, `preview_server.py`,
  `preview_actions.py`, `platform_keys.py`, `mac_integration.py`.
- Tests: Vergleichslogik, Vorschau-Server (inkl. Live-Neuladen-Skript in Node.js),
  Tastenkürzel je System, Mac-Bauteile, Versionsnummern, GUI-Tests für das
  Vergleichsfenster in beiden Layouts und für die Vorschau.
- Versionsnummer überall 2.1.0; `tests/test_version.py` prüft, dass alle Stellen gleich
  sind. Der MSI-UpgradeCode bleibt gleich, damit 2.1.0 die 2.0.0 ersetzt.

### Behoben

- **Leerer Start war schon „geändert“:** In 2.0.0 zeigte ein frisch gestartetes,
  leeres Fenster `*Neu` im Titel und fragte beim Schließen nach dem Speichern.
  *Ursache:* Beim Start schreibt das Textfeld kurz ein Test-Emoji (Zählweise von Tk
  prüfen) und löscht es wieder – das setzte den Geändert-Merker. Jetzt wird der Merker
  danach zurückgesetzt (Test: `test_fresh_start_is_not_dirty`).

### Geändert

- Linux: Einstellungen jetzt unter `~/.config/FederCode/` (vorher `~/FederCode/`).
- `make_icon.py` erzeugt zusätzlich `icon.png` (für das Mac-Symbol).

## 2.0.0 – 10.12.2026 (gegenüber 1.4.1)

### Behobene Fehler (mit Ursache)

**1. Ersetzen ersetzte „nicht immer richtig“**
Nachgestellt mit 1.4.1 und dem Text `die Katze und die Maus und die Kuh`:
- *Ursache A – falscher Treffer:* „Weitersuchen“ (F3) hat den Treffer nicht markiert,
  sondern nur den Cursor **hinter** den Treffer gesetzt. „Ersetzen“ fand dann keine
  Auswahl und suchte ab dem Cursor – und ersetzte damit den **nächsten** Treffer statt
  des gerade gezeigten. Ergebnis nach F3 + Ersetzen: `die Katze und DER Maus …`.
  Danach sprang die Suche wieder weiter, so dass jeder zweite Treffer übersprungen wirkte.
- *Ursache B – Wortteile:* Es gab keine Option „nur ganze Wörter“. Aus
  `dieser die diese` wurde bei „die → DER“ `DERser DER DERse`.
- *Ursache C – Rückgängig:* „Alle ersetzen“ bestand aus vielen einzelnen Schritten;
  Strg+Z nahm nur die letzte Ersetzung zurück.
- *Fix:* Suchen markiert jetzt den Treffer; „Ersetzen“ ersetzt **genau die markierte
  Stelle**, wenn sie zum Suchtext passt (sonst markiert der erste Klick nur). Neue Optionen
  *Wort*, *Regex* (mit verständlicher Fehlermeldung, `\1` im Ersatztext), *Auswahl*,
  Rückwärtssuche (Umschalt+F3). „Alle ersetzen“ ist ein einziger Rückgängig-Schritt.
  Die Logik steckt jetzt GUI-frei in `search.py` und ist mit Tests abgesichert
  (`tests/test_search.py`, `tests/test_gui.py`).

**2. Beim Scrollen fehlte Text und tauchte wieder auf (große Dateien)**
- *Ursache:* Das Textfeld lag in einer Canvas und wurde auf die **volle Dokumenthöhe**
  aufgezogen (`_sync_text_height`). Bei einer HTML-Datei mit 25.000 Zeilen war das
  Textfeld **425.110 Pixel** hoch. Fensterkoordinaten sind unter Windows und X11 aber auf
  16 Bit (±32.767 Pixel) begrenzt – darüber wird das eingebettete Fenster falsch oder gar
  nicht gezeichnet. Nachgestellt unter Linux/Xvfb: Bei 10 % Scrollposition war der
  Textbereich leer, und die Zeilennummern zeigten 501 … statt ca. 2501 …
  (siehe `screenshots/v1.4.1_scrollfehler_10prozent.png`). Zusätzlich wurde die Höhe in
  *logischen* Zeilen berechnet – mit Zeilenumbruch wurde unten Text abgeschnitten.
  Und bei jedem Tastendruck wurde der ganze Text mehrfach neu gelesen und komplett neu
  eingefärbt.
- *Fix:* Normales Textfeld mit eigenem Scrollen (`yscrollcommand`) + eigener
  Zeilennummern-Leiste, die nur die sichtbaren Zeilen zeichnet (`dlineinfo`) +
  waagerechter Scrollbalken ohne Zeilenumbruch. Färbung, Klammern und Statusleiste
  laufen verzögert (60–600 ms) und bei großen Dateien nur für den sichtbaren Bereich
  ± 300 Zeilen; nach dem Scrollen wird nachgefärbt. Test: 25.000-Zeilen-HTML wird an
  vielen Stellen gescrollt und geprüft, dass jede sichtbare Zeile lückenlos angezeigt
  wird, der Text stimmt, die Zeilennummern passen und gefärbt ist.

**3. Ungespeicherte Änderungen wurden nie erkannt (neu gefunden)**
- *Ursache:* `_on_modified` setzte nach jeder Änderung sofort `edit_modified(False)`.
  Das löst in Tk ein zweites „Modified“-Ereignis aus, und dabei wurde der Zustand
  gleich wieder auf „nicht geändert“ gestellt. Folge: kein `*` im Titel und **keine
  Rückfrage** bei Neu, Öffnen oder Beenden – ungespeicherte Änderungen konnten
  verloren gehen. (In der ersten Durchsicht hatte ich noch geschrieben, dass dort
  gefragt wird – das stimmte nur im Code, nicht im Ablauf.)
- *Fix:* Der Geändert-Zustand wird nur noch beim Laden/Speichern zurückgesetzt.

**4. Drag & Drop ersetzte den Text ohne Nachfrage** – jetzt gleiche Rückfrage wie
beim Öffnen. Außerdem: Rückgabetyp der Fensterprozedur ist auf 64-Bit-Windows jetzt
64 Bit (vorher 32 Bit, `c_long`), lange Pfade über 260 Zeichen werden vollständig gelesen.

**5. Speichern konnte die Datei zerstören** – vorher wurde die Datei zuerst geleert
und dann geschrieben; ein Fehler mittendrin (z. B. Zeichen passt nicht in ANSI →
`UnicodeEncodeError`, der nicht einmal abgefangen wurde) hinterließ eine leere oder
halbe Datei. Jetzt: Zwischendatei → `fsync` → optional `.bak` → `os.replace`.
Bei nicht darstellbaren Zeichen wird angeboten, als UTF-8 zu speichern.

**6. Zeilenenden wurden gemischt** – CRLF-Dateien wurden mit unsichtbaren `\r` im
Textfeld geladen; neu getippte Zeilen bekamen nur `\n`. Ergebnis beim Speichern: eine
Datei mit gemischten Zeilenenden (und `\r` störte Suche/Spaltenzählung). Jetzt wird
intern nur `\n` benutzt, das Original-Zeilenende erkannt, angezeigt und beim Speichern
einheitlich wiederhergestellt.

**7. Falsche Färbung bei Überlappungen** – Regeln wurden nacheinander über den ganzen
Text gelegt, die Tk-Tag-Reihenfolge entschied. Dadurch wurde z. B. in JavaScript
`"http://…"` ab `//` als Kommentar gefärbt und `if` in einem String als Schlüsselwort.
Jetzt ein Lexer, der von links nach rechts liest (Strings/Kommentare zuerst).

### Neu

- Aufteilung in 23 kleine Dateien im Ordner `federcode_app/` (alle ≤ 300 Zeilen, jede
  Datei mit Kopfkommentar zu Zweck und Schnittstelle); dünne Startdatei `federcode.py`.
- Sprachen neu: XML/SVG (eigene Regeln), YAML, INI/CFG, TOML, SQL, PowerShell, Batch,
  Shell, PHP (mit HTML), C#, Log-Dateien, Registry (.reg); C/C++ mit C++-Wörtern und
  Präprozessor; Markdown mit Codeblöcken, Listen, Checkboxen, Tabellen, Links/URLs;
  HTML mit Attributen, `<script>` als JavaScript und `<style>` als CSS; JSON mit Kommentaren.
- Spracherkennung auch über den Inhalt (`#!`, `<?xml`, `<!DOCTYPE html>`, JSON,
  `@echo off`, `<?php`, Registry-Kopf, Log-Zeitstempel) und besondere Dateinamen.
- Klammern: Strings/Kommentare werden ignoriert, Klammer ohne Partner rot, HTML/XML-Tag-
  Paare, Strg+M springt zum Gegenstück, „Klammern prüfen“.
- Kodierung wählbar beim Speichern, UTF-16 (mit/ohne BOM) wird erkannt,
  „Neu laden als …“, Zeilenende umschaltbar, beides in der Statusleiste anklickbar.
- Gehe zu Zeile (Strg+G), Kommentar umschalten (Strg+/), Zeile duplizieren (Strg+D),
  Tab/Umschalt+Tab für Auswahl, Auto-Einrückung nur noch bei Code (nicht nach „Hinweis:“).
- Zuletzt geöffnete Dateien, Fensterposition + maximiert merken, Zoom mit Strg++/-/0,
  Leerzeichen am Zeilenende anzeigen, Datei-von-außen-geändert-Erkennung,
  Schreibschutz-Ansicht (automatisch ab 20 MB), Hinweis bei Binärdateien,
  Klick auf Zeilennummer markiert die Zeile, Tastenkürzel-Übersicht im Hilfe-Menü,
  scharfe Schrift bei Windows-Skalierung (DPI), Ersatzschrift falls Consolas fehlt.
- Oberfläche, Kommentare und Meldungen mit echten Umlauten (Öffnen, Schließen, prüfen …).
- Tests: 83 automatische Tests (`tests/`), davon 22 mit echtem Fenster.
- Packaging: `packaging/FederCode.spec` (Ein-Datei/Ordner), `version_info.txt`,
  `FederCode.wxs` (MSI mit WiX v5), `build_exe.bat`, `build_msi.bat`.

### Entfernt / geändert

- Rahmen um die aktive Zeile wird jetzt direkt vom Textfeld gezeichnet (dünne Linie)
  statt mit vier eingeblendeten Zusatz-Widgets.
- `__pycache__`, `.ruff_cache`, `stack_out.txt` und Bau-Reste gehören nicht mehr in den
  Quellordner (`.gitignore` liegt bei).
- Einstellungen aus 1.4.1 (`%APPDATA%\FederCode\settings.json`) werden weiter gelesen;
  die alte Fenstergröße wird einmalig nicht übernommen (neues Format).
