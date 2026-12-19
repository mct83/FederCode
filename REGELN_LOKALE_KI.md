# Regeln & Checkliste für die lokale KI (FederCode)

Kompakter Leitfaden für Änderungen an FederCode (Python 3 + tkinter, ~32k Kontext).
Vor jedem Feature und vor jedem Release kurz abhaken:

## Grundregeln
- **Nur Standardbibliothek (`stdlib`)** im App-Code (`federcode_app/`).
- **Modullänge ≤ ~300 Zeilen**; bei Bedarf sauber in reine Logik und GUI-Anbindung teilen.
- **Header-Kommentar** in jedem Modul mit `Zweck:` und `Schnittstelle:`.
- **Zweisprachig (DE/EN):** jeden neuen UI-Text in `i18n_en_ui.py` / `i18n_en_msgs.py`, Hilfe in `help_de.py` + `help_en.py` und Changelog in `changelog_data.py` + `CHANGELOG.md` pflegen.
- **Unantastbar:** Tcl-Proxy `::federcode_proxy` in `editor_widget.py` und WiX-`UpgradeCode` `13cd64ab-d163-4b2e-9e90-1d30c3fb9293` in `packaging/FederCode.wxs`.
- **Version bei jeder Änderung hochzählen** (Fix = Patch, Feature = Minor) – inklusive `PROMPT_fuer_lokale_KI_EXE_und_MSI.md` und `PROMPT_fuer_lokale_KI_macOS_App_und_DMG.md` (dabei WiX-Flag `-ext WixToolset.UI.wixext` erhalten).

## Typische Stolperfallen (aus dem 2.4.0-Review)
1. **Deutsche QWERTZ-Tastatur / AltGr & macOS-Option:**
   Bei `<Key>`-Bindings **nicht** pauschal `event.state & (Ctrl | Alt)` blockieren! Unter Windows setzt **AltGr** (`{`, `[`, `]`, `}`) `Ctrl + Alt` gleichzeitig; auf macOS setzt **Option** das Alt-Bit. Nur reines `Ctrl` (ohne Alt) und `Meta/Win/Cmd` blockieren (`autoclose.is_shortcut_state`).
2. **Auto-Schließen – Öffner vs. Schließer:**
   Überspringen (`skip`) gilt nur für echte Schließzeichen (`)`, `]`, `}`) oder identische Anführungszeichen (`ch == closer`), **niemals** für einen Öffner `(`, `[`, `{` vor `)`, `]`, `}` – sonst sind verschachtelte Klammern `((`, `[[`, `{{` unmöglich.
3. **Schalter müssen vollständig wirken:**
   Wenn ein Schalter (z. B. Statusleiste „Vorschläge“) laut Hilfe „alles abschaltet“, muss **jede** zugehörige Funktion (Popup, `Strg+Leertaste`, Auto-Close, HTML-Endtags) diesen Schalter prüfen.
4. **Popup-Positionierung & Bildschirmränder:**
   Für die Cursor-Spalte immer `text.bbox("insert")` nutzen (nur als Fallback `dlineinfo("insert")`, denn `dlineinfo` liefert den linken Zeilenanfang). Immer gegen **rechten UND unteren** Bildschirmrand klemmen – sowohl beim Öffnen als auch bei `reposition()`.
5. **Caches vollständig schlüsseln:**
   Jede Einflussgröße gehört in den Cache-Schlüssel – z. B. `(version, lang)` statt nur `version`, damit ein manueller Sprachwechsel (z. B. auf JSON) sofort greift.
6. **macOS-Systemkürzel nicht kollidieren lassen:**
   `<Control-space>` **nicht** durch `key_seq()` schicken – auf macOS wird daraus `<Command-space>` (= Spotlight, vom System abgefangen). In `dialogs.py` entsprechend `⌃Leertaste`/`⌃Space` statt `⌘` anzeigen.
7. **Snippets prüfen & einrücken:**
   Snippet-Syntax sorgfältig kontrollieren (z. B. Bash `[[ ... ]]`, nicht `]]]`). Mehrzeilige Snippets müssen die führende Einrückung der aktuellen Zeile für alle Folgezeilen übernehmen.
8. **Schriftgröße / Zoom überall nachführen:**
   Wenn `apply_font()` / `zoom()` läuft, müssen auch Hilfsfenster und Popups (z. B. `comp_popup.set_font(self.editor_font)`) die neue Schrift erhalten.
9. **GUI-Tests sauber halten (0 Tkinter-Tracebacks):**
   Dauerhaft vorhandene, versteckte `tk.Toplevel`-Fenster (wie `CompletionPopup`) bei `root.winfo_children()` immer mit `w.winfo_ismapped()` filtern. Nach `py smoke_test.py` prüfen, dass neben `OK` auch **keine** `Exception in Tkinter callback` im Log steht.
