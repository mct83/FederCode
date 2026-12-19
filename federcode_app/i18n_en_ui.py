# -*- coding: utf-8 -*-
"""
i18n_en_ui.py – englische Texte, Teil 1: Menüs, Statusleiste, Suchleiste, Tastenkürzel-Liste.

Schlüssel = deutscher Originaltext aus dem Quelltext (tr("…") / N_("…")), Wert = Englisch.
Platzhalter {name} müssen auf beiden Seiten gleich sein (tests/test_i18n.py prüft das).
Teil 2 (Dialoge/Meldungen): i18n_en_msgs.py. Zusammengefasst in i18n_en.py.
"""

EN_UI = {
    # ---- Menüleiste
    "Datei": "File", "Bearbeiten": "Edit", "Ansicht": "View", "Extras": "Tools",
    "Hilfe": "Help", "Neu": "New", "Öffnen …": "Open …", "Zuletzt geöffnet": "Recent files",
    "Speichern": "Save", "Speichern unter …": "Save as …", "Kodierung": "Encoding",
    "Kodierung beim Speichern:": "Encoding when saving:", "Neu laden als …": "Reload as …",
    "UTF-8 mit BOM": "UTF-8 with BOM", "Zeilenende": "Line ending",
    "CRLF – Windows": "CRLF – Windows", "LF – Linux/macOS": "LF – Linux/macOS",
    "CR – altes Mac-Format": "CR – old Mac format", "Beenden": "Exit",
    "(leer)": "(empty)", "Liste leeren": "Clear list",
    "Rückgängig": "Undo", "Wiederholen": "Redo", "Ausschneiden": "Cut", "Kopieren": "Copy",
    "Einfügen": "Paste", "Alles markieren": "Select all", "Suchen …": "Find …",
    "Ersetzen …": "Replace …", "Weitersuchen": "Find next", "Rückwärts suchen": "Find previous",
    "Gehe zu Zeile …": "Go to line …", "Zur passenden Klammer / zum Tag": "Jump to matching bracket / tag",
    "Kommentar ein/aus": "Toggle comment", "Zeile duplizieren": "Duplicate line",
    "Einrücken": "Indent", "Ausrücken": "Unindent",
    "Zeilenumbruch": "Word wrap", "Zeilennummern": "Line numbers",
    "Aktive Zeile hervorheben": "Highlight active line", "Syntax-Hervorhebung": "Syntax highlighting",
    "Leerzeichen am Zeilenende zeigen": "Show trailing whitespace", "Dark Mode": "Dark mode",
    "Schreibschutz (nur lesen)": "Read-only", "Schrift größer": "Larger font",
    "Schrift kleiner": "Smaller font", "Schrift normal": "Reset font size",
    "Einstellungen …": "Settings …", "Einstellungen zurücksetzen …": "Reset settings …",
    "JSON formatieren / prüfen": "Format / validate JSON", "Klammern prüfen": "Check brackets",
    "Dateien vergleichen …": "Compare files …", "Vorschau im Browser": "Preview in browser",
    "Vorschau: auch ungespeicherte Änderungen zeigen": "Preview: also show unsaved changes",
    "Vorschau beenden": "Stop preview", "Hilfe anzeigen": "Show help",
    "Änderungsprotokoll": "Changelog", "Über FederCode": "About FederCode",
    "Dateien öffnen auf dem Mac …": "Opening files on the Mac …", "Dateien öffnen": "Opening files",
    "Dateien in FederCode öffnen (Mac):\n\n• Datei auf das FederCode-Symbol im Dock ziehen\n"
    "• im Finder: Rechtsklick → „Öffnen mit“ → FederCode\n• oder ⌘O im Programm\n\n"
    "Direktes Hineinziehen ins Fenster ist auf dem Mac ohne Zusatzbibliothek nicht möglich.":
    "Opening files in FederCode (Mac):\n\n• Drag a file onto the FederCode icon in the Dock\n"
    "• In Finder: right-click → “Open With” → FederCode\n• or press ⌘O in the program\n\n"
    "Dragging a file directly into the window is not possible on the Mac without an "
    "extra library.",
    # ---- Statusleiste
    "Rahmen": "Frame", "Vorschläge": "Suggestions", "geändert": "modified", "gespeichert": "saved",
    "  [nur lesen]": "  [read-only]", "Keine Färbung": "No highlighting",
    "  |  Auswahl: {n}": "  |  Selection: {n}",
    "Zeilen: {lines}  |  Wörter: {words}  |  Zeichen: {chars}":
    "Lines: {lines}  |  Words: {words}  |  Characters: {chars}",
    "Zeilen: {lines}  |  Zeichen: {chars}": "Lines: {lines}  |  Characters: {chars}",
    "Ln {line}, Sp {col}": "Ln {line}, Col {col}",
    "CSV: {rows} Zeilen, {cols} Spalten": "CSV: {rows} rows, {cols} columns",
    "Markdown: {n} Überschriften": "Markdown: {n} headings", "{lang}: {n} Tags": "{lang}: {n} tags",
    "JSON: gültig": "JSON: valid", "JSON: Fehler in Zeile {line}": "JSON: error in line {line}",
    # ---- Suchleiste
    "Suchen:": "Find:", "Ersetzen:": "Replace:", "Aa": "Aa", "Wort": "Word", "Regex": "Regex",
    "Auswahl": "Selection", "▲": "▲", "▼ Weiter (F3)": "▼ Next (F3)", "Ersetzen": "Replace",
    "Alle ersetzen": "Replace all", "✕": "✕", "{n} Treffer": "{n} matches",
    "Kein Treffer": "No match", "Treffer markiert": "Match selected", "{n} ersetzt": "{n} replaced",
    "Bitte einen Suchtext eingeben.": "Please enter a search text.",
    "Ungültiger regulärer Ausdruck: {msg} (Position {pos})":
    "Invalid regular expression: {msg} (position {pos})",
    "Ungültiger Ersatztext: {err}": "Invalid replacement text: {err}",
    # ---- Tastenkürzel-Liste (Schlüssel = deutscher Text)
    "F1": "F1", "Hilfe-Fenster (alle Funktionen erklärt)": "Help window (all features explained)",
    "Strg+N / Strg+O / Strg+S": "Ctrl+N / Ctrl+O / Ctrl+S", "Neu / Öffnen / Speichern": "New / Open / Save",
    "Strg+Umschalt+S": "Ctrl+Shift+S", "Speichern unter": "Save as",
    "Strg+F / Strg+H": "Ctrl+F / Ctrl+H", "Suchen / Ersetzen": "Find / Replace",
    "F3 / Umschalt+F3": "F3 / Shift+F3", "Weitersuchen / rückwärts suchen": "Find next / find previous",
    "Strg+G": "Ctrl+G", "Gehe zu Zeile (auch 120:5 für Spalte)": "Go to line (also 120:5 for column)",
    "Strg+M": "Ctrl+M", "Zur passenden Klammer bzw. zum passenden HTML/XML-Tag":
    "Jump to the matching bracket or HTML/XML tag",
    "Strg+/": "Ctrl+/", "Kommentar ein/aus (Zeile oder Auswahl)": "Toggle comment (line or selection)",
    "Strg+D": "Ctrl+D", "Tab / Umschalt+Tab": "Tab / Shift+Tab",
    "Strg+Leertaste": "Ctrl+Space",
    "Code-Vorschläge zeigen (Tab/Enter übernimmt)": "Show code suggestions (Tab/Enter accepts)",
    "Auswahl ein-/ausrücken": "Indent / unindent selection",
    "Strg+Z / Strg+Y": "Ctrl+Z / Ctrl+Y", "Rückgängig / Wiederholen": "Undo / Redo",
    "Strg+Mausrad, Strg++ / Strg+-": "Ctrl+mouse wheel, Ctrl++ / Ctrl+-",
    "Schrift größer / kleiner": "Larger / smaller font", "Strg+0": "Ctrl+0",
    "Schriftgröße zurücksetzen": "Reset font size", "Klick auf Zeilennummer": "Click a line number",
    "ganze Zeile markieren": "select the whole line",
    "Klick auf Kodierung/Zeilenende": "Click encoding / line ending",
    "(Statusleiste) umstellen": "(status bar) to change it",
    "Strg+Umschalt+P oder F12": "Ctrl+Shift+P or F12",
    "Vorschau im Browser (lädt nach dem Speichern neu)": "Preview in browser (reloads after saving)",
    "Extras → Dateien vergleichen": "Tools → Compare files", "Vergleichsfenster öffnen": "Open the comparison window",
    "F7 / Umschalt+F7": "F7 / Shift+F7",
    "(Vergleich) nächster / vorheriger Unterschied": "(comparison) next / previous difference",
    "Strg+L / F5 / Esc": "Ctrl+L / F5 / Esc",
    "(Vergleich) Layout umschalten / aktualisieren / schließen":
    "(comparison) switch layout / refresh / close",
    "Tastenkürzel": "Keyboard shortcuts",
}

EN_UI.update({
    # ---- 2.5.0: Tabs, JSON/XML, Markdown-Vorschau
    "Unbenannt": "Untitled", "Neuer Tab": "New tab", "Tab schließen": "Close tab",
    "Tab-Leiste anzeigen": "Show tab bar",
    "JSON / XML": "JSON / XML",
    "JSON formatieren": "Format JSON", "JSON minifizieren": "Minify JSON",
    "JSON prüfen": "Validate JSON", "XML formatieren": "Format XML",
    "XML minifizieren": "Minify XML", "XML prüfen": "Validate XML",
    "Markdown-Vorschau aktivieren": "Enable Markdown preview",
    "Strg+T / Strg+W": "Ctrl+T / Ctrl+W",
    "Neuer Tab / Tab schließen": "New tab / close tab",
    "Strg+Tab / Strg+Umschalt+Tab": "Ctrl+Tab / Ctrl+Shift+Tab",
    "Nächster / vorheriger Tab": "Next / previous tab",
    "Strg+Alt+J / Strg+Alt+X": "Ctrl+Alt+J / Ctrl+Alt+X",
    "JSON / XML formatieren": "Format JSON / XML",
    "Vorschau im Browser (HTML & Markdown, Live-Neuladen)":
        "Preview in browser (HTML & Markdown, live reload)",
    # 2.6.0: Lesezeichen, Themes, Text-Werkzeuge, Statistik
    "Strg+F2": "Ctrl+F2",
    "Lesezeichen setzen / entfernen": "Toggle bookmark",
    "F2 / Umschalt+F2": "F2 / Shift+F2",
    "Nächstes / vorheriges Lesezeichen": "Next / previous bookmark",
    "Klick auf Zähler (Statusleiste)": "Click counter (status bar)",
    "Wort- & Textstatistik öffnen": "Open word & text statistics",
    "Lesezeichen": "Bookmarks",
    "Setzen / Entfernen": "Toggle bookmark",
    "Nächstes Lesezeichen": "Next bookmark",
    "Vorheriges Lesezeichen": "Previous bookmark",
    "Alle entfernen": "Clear all",
    "Design": "Theme",
    "Nord": "Nord",
    "Sepia (Warm)": "Sepia (Warm)",
    "Hoher Kontrast": "High Contrast",
    "Text-Werkzeuge": "Text Tools",
    "GROSSBUCHSTABEN": "UPPERCASE",
    "kleinbuchstaben": "lowercase",
    "Titel-Schreibweise": "Title Case",
    "Leerzeilen entfernen": "Remove blank lines",
    "Zeilen sortieren (A → Z)": "Sort lines (A → Z)",
    "Zeilen sortieren (Z → A)": "Sort lines (Z → A)",
    "Doppelte Zeilen entfernen": "Remove duplicate lines",
    "Base64 kodieren": "Base64 encode",
    "Base64 dekodieren": "Base64 decode",
    "URL kodieren": "URL encode",
    "URL dekodieren": "URL decode",
    "Textstatistik …": "Text Statistics …",
})
