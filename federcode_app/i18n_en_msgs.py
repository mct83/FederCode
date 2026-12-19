# -*- coding: utf-8 -*-
"""
i18n_en_msgs.py – englische Texte, Teil 2: Dialoge, Meldungen, Vergleichsfenster, Einstellungen.

Schlüssel = deutscher Originaltext aus dem Quelltext, Wert = Englisch (Platzhalter gleich).
Teil 1 (Menüs, Statusleiste, Suchleiste): i18n_en_ui.py. Zusammengefasst in i18n_en.py.
"""

EN_MSGS = {
    # ---- Einstellungen / Über / Zurücksetzen
    "Einstellungen": "Settings", "Design:": "Theme:", "Sprache:": "Language:",
    "Schriftart:": "Font:", "Schriftgröße:": "Font size:",
    "Tabulatorbreite (Zeichen):": "Tab width (characters):",
    "Zeilenende für neue Dateien:": "Line ending for new files:", "Dunkel": "Dark", "Hell": "Light",
    "Rahmen um die aktive Zeile": "Frame around the active line",
    "Tab-Taste fügt Leerzeichen ein": "Tab key inserts spaces",
    "Code-Vorschläge beim Tippen": "Code suggestions while typing",
    "Beim Speichern Sicherung „.bak“ anlegen": "Create a “.bak” backup when saving",
    "Bitte ganze Zahlen eingeben.": "Please enter whole numbers.", "OK": "OK", "Abbrechen": "Cancel",
    "Auf Standard zurücksetzen …": "Reset to defaults …",
    "Einstellungen zurücksetzen": "Reset settings",
    "Alle Einstellungen auf die Standardwerte zurücksetzen?\n\nDas betrifft Design, Schrift, "
    "Sprache (wird wieder Deutsch), Anzeige-Schalter, Vergleich, Vorschau, "
    "Rechtschreibprüfung und Diktat. "
    "„Zuletzt geöffnet“ und die Fensterlage bleiben erhalten.":
    "Reset all settings to their defaults?\n\nThis affects theme, font, language (goes back to "
    "German), display switches, comparison, preview, "
    "spell checking and dictation. “Recent files” and the window "
    "position are kept.",
    "Über {name}": "About {name}",
    "{name} {version}\nvon {author}\n\nLeichter Editor für Text, Markdown, JSON, CSV, HTML/XML, "
    "Code und Skripte.\nPython + tkinter, keine Zusatzbibliotheken.":
    "{name} {version}\nby {author}\n\nLightweight editor for text, Markdown, JSON, CSV, HTML/XML, "
    "code and scripts.\nPython + tkinter, no extra libraries.",
    # ---- Datei öffnen / speichern
    "Alle Dateien": "All files", "Text & Markup": "Text & markup",
    "Daten & Konfiguration": "Data & configuration", "Code & Skripte": "Code & scripts",
    "neu.txt": "new.txt", "Datei öffnen": "Open file", "Neuer Text": "New text",
    "Änderungen speichern?": "Save changes?",
    "„{name}“ wurde geändert. Jetzt speichern?": "“{name}” has been modified. Save now?",
    "Fehler": "Error", "Datei konnte nicht geöffnet werden:\n{err}": "The file could not be opened:\n{err}",
    "Binärdatei?": "Binary file?",
    "Die Datei enthält NUL-Zeichen und ist vermutlich keine Textdatei. Trotzdem öffnen?":
    "The file contains NUL characters and is probably not a text file. Open it anyway?",
    "Achtung: gemischte Zeilenenden – gespeichert wird {newline}":
    "Note: mixed line endings – the file will be saved with {newline}",
    "Große Datei: nur lesend geöffnet (Ansicht → Schreibschutz)":
    "Large file: opened read-only (View → Read-only)",
    "Fehler beim Speichern": "Error while saving",
    "Die Datei wurde NICHT gespeichert:\n{err}\n\nDie bisherige Datei ist unverändert.":
    "The file was NOT saved:\n{err}\n\nThe existing file is unchanged.",
    "Zeichen passt nicht zur Kodierung": "Character does not fit the encoding",
    "Das Zeichen „{ch}“ (Zeile {line}, Spalte {col}) kann in {label} nicht gespeichert werden."
    "\n\nStattdessen als UTF-8 speichern?":
    "The character “{ch}” (line {line}, column {col}) cannot be saved in {label}."
    "\n\nSave as UTF-8 instead?",
    "Datei geändert": "File changed",
    "„{name}“ wurde außerhalb von FederCode geändert. Neu laden?":
    "“{name}” was changed outside FederCode. Reload it?",
    "\n\nACHTUNG: Deine ungespeicherten Änderungen gehen dabei verloren.":
    "\n\nWARNING: your unsaved changes will be lost.",
    # ---- Bearbeiten / Extras
    "Gehe zu Zeile": "Go to line",
    "Zeile (1–{total}), optional mit Spalte, z. B. 120:5": "Line (1–{total}), optionally with column, e.g. 120:5",
    "Bitte eine Zahl eingeben, z. B. 120 oder 120:5.": "Please enter a number, e.g. 120 or 120:5.",
    "Für diese Dateiart gibt es keine Kommentarzeichen.": "There are no comment characters for this file type.",
    "Kein passendes Gegenstück gefunden.": "No matching counterpart found.",
    "Klammern prüfen": "Check brackets",
    "Alle Klammern (), [], {} passen zusammen.": "All brackets (), [], {} match.",
    "{n} Klammer(n) ohne Gegenstück. Die erste steht in Zeile {line} (rot markiert).":
    "{n} bracket(s) without a counterpart. The first one is in line {line} (marked red).",
    "Ungültiges JSON": "Invalid JSON", "Der Text ist leer.": "The text is empty.",
    "{msg}\nZeile {line}, Spalte {col}": "{msg}\nline {line}, column {col}",
    # ---- Vorschau
    "Vorschau": "Preview", "Vorschau beendet": "Preview stopped",
    "Der Vorschau-Server ließ sich nicht starten:\n{err}": "The preview server could not be started:\n{err}",
    "Vorschau: {url}  (lädt nach dem Speichern neu)": "Preview: {url}  (reloads after saving)",
    "Der Text wurde noch nicht gespeichert.\n\nJa = jetzt speichern (dann funktionieren auch relative "
    "Pfade zu CSS, JavaScript und Bildern)\nNein = Vorschau direkt aus dem Editor":
    "The text has not been saved yet.\n\nYes = save now (then relative paths to CSS, JavaScript "
    "and images work too)\nNo = preview straight from the editor",
    "„{name}“ hat ungespeicherte Änderungen.\n\nJa = speichern und Vorschau zeigen\nNein = Vorschau "
    "mit dem ungespeicherten Inhalt aus dem Editor":
    "“{name}” has unsaved changes.\n\nYes = save and show the preview\nNo = preview with the "
    "unsaved content from the editor",
    # ---- Dateivergleich
    "Dateien vergleichen": "Compare files", "{name} (Editor)": "{name} (editor)",
    "„{name}“ (Inhalt im Editor) mit einer anderen Datei vergleichen?\n\nJa = Editor-Inhalt mit einer "
    "Datei vergleichen\nNein = zwei beliebige Dateien auswählen":
    "Compare “{name}” (content in the editor) with another file?\n\nYes = compare the editor "
    "content with a file\nNo = choose any two files",
    "Vergleichen mit …": "Compare with …", "Erste Datei (links bzw. oben)": "First file (left or top)",
    "Zweite Datei (rechts bzw. unten)": "Second file (right or bottom)",
    "Datei konnte nicht gelesen werden:\n{err}": "The file could not be read:\n{err}",
    "Untereinander anzeigen": "Show stacked", "Nebeneinander anzeigen": "Show side by side",
    "Vergleich: {a} ↔ {b}": "Comparison: {a} ↔ {b}",
    "  (nur Zeilenende verschieden: {a} ↔ {b})": "  (only the line endings differ: {a} ↔ {b})",
    "Leerzeichen ignorieren": "Ignore whitespace", "Groß/klein ignorieren": "Ignore case",
    "Unterschied {n} von {total}": "Difference {n} of {total}",
    "◀ Vorheriger": "◀ Previous", "Nächster ▶": "Next ▶", "Aktualisieren (F5)": "Refresh (F5)",
    "Fehler beim Neuladen: {err}": "Error while reloading: {err}", "  (Editor-Inhalt)": "  (editor content)",
    "Keine Unterschiede": "No differences", "Unterschied": "difference", "Unterschiede": "differences",
    "{count} {word} – Zeilen: {changed} geändert, {added} hinzugefügt, {removed} entfernt":
    "{count} {word} – lines: {changed} changed, {added} added, {removed} removed",
}

EN_MSGS.update({
    "FederCode – Hilfe": "FederCode – Help",
    "FederCode – Änderungsprotokoll (Version {version})": "FederCode – Changelog (version {version})",
})

EN_MSGS.update({
    "FederCode – Unerwarteter Fehler": "FederCode – Unexpected error",
    "Ein unerwarteter Fehler ist aufgetreten. FederCode läuft weiter, bitte speichere deine "
    "Arbeit bald.\n\n{error}\n\nDetails stehen in:\n{path}":
        "An unexpected error occurred. FederCode keeps running, please save your work soon."
        "\n\n{error}\n\nDetails are in:\n{path}",
    "(konnte nicht geschrieben werden)": "(could not be written)",
    "Kopieren nicht möglich: {err}": "Copy not possible: {err}",
    "Schreibgeschützt – Einfügen nicht möglich.": "Read-only – cannot paste.",
    "Die Zwischenablage enthält keinen Text.": "The clipboard contains no text.",
    "Einfügen nicht möglich: {err}": "Paste not possible: {err}",
})

EN_MSGS.update({
    "Ungültiges XML": "Invalid XML",
    "JSON formatiert": "JSON formatted", "JSON minifiziert": "JSON minified",
    "JSON ist gültig.": "JSON is valid.",
    "XML formatiert": "XML formatted", "XML minifiziert": "XML minified",
    "XML ist gültig.": "XML is valid.",
    "Zeile {line}, Spalte {col}: {msg}": "Line {line}, column {col}: {msg}",
    "Die Markdown-Vorschau ist ausgeschaltet.\n"
    "Aktiviere sie unter Extras → Markdown-Vorschau aktivieren.":
        "Markdown preview is turned off.\n"
        "Enable it under Tools → Enable Markdown preview.",
    # 2.6.0: Einstellungen-Reiter, Export/Import, Lesezeichen, Text-Werkzeuge, Statistik
    "Allgemein": "General",
    "Editor": "Editor",
    "Tabs & Dateien": "Tabs & Files",
    "Vorschau & Vergleich": "Preview & Compare",
    "Sprache & Diktat": "Language & Dictation",
    "Schriftvorschau:": "Font preview:",
    "Tabulatorbreite:": "Tab width:",
    "Zeilennummern anzeigen": "Show line numbers",
    "Rahmen um aktive Zeile": "Border around active line",
    "Tab-Leiste oben anzeigen": "Show tab bar at top",
    "Sitzung beim Start wiederherstellen": "Restore session on startup",
    "Live-Markdown-Vorschau aktivieren": "Enable live Markdown preview",
    "Vorschau auch bei ungespeicherten Änderungen aktualisieren": "Update preview on unsaved changes",
    "Leerzeichen im Vergleich ignorieren": "Ignore whitespace in diff",
    "Groß-/Kleinschreibung im Vergleich ignorieren": "Ignore case in diff",
    "Vergleichs-Layout:": "Compare layout:",
    "Nebeneinander": "Side by side",
    "Untereinander": "Stacked",
    "Rechtschreibprüfung aktivieren": "Enable spell check",
    "Rechtschreib-Sprache:": "Spell-check language:",
    "Diktat-Methode:": "Dictation method:",
    "Diktat-Sprache:": "Dictation language:",
    "Rechtschreibprüfung und Diktat nutzen die Windows-Systemdienste.\nAuf macOS steht das eingebaute System-Diktat (Bearbeiten → Diktat starten) bereit.":
        "Spell check and dictation use Windows system services.\nOn macOS, built-in system dictation (Edit → Start Dictation) is available.",
    "Rechtschreibprüfung und Diktat sind nur unter Windows verfügbar.":
        "Spell check and dictation are only available on Windows.",
    "Exportieren …": "Export …",
    "Importieren …": "Import …",
    "Übernehmen": "Apply",
    "Einstellungen exportieren": "Export settings",
    "Einstellungen importieren": "Import settings",
    "Einstellungen wurden exportiert.": "Settings have been exported.",
    "Einstellungen wurden importiert.": "Settings have been imported.",
    "Export fehlgeschlagen:\n{err}": "Export failed:\n{err}",
    "Import fehlgeschlagen:\n{err}": "Import failed:\n{err}",
    "JSON-Dateien": "JSON files",
    "Lesezeichen gesetzt (Zeile {line})": "Bookmark set (line {line})",
    "Lesezeichen entfernt (Zeile {line})": "Bookmark removed (line {line})",
    "Keine Lesezeichen gesetzt": "No bookmarks set",
    "Alle Lesezeichen entfernt": "All bookmarks cleared",
    "In GROSSBUCHSTABEN umgewandelt": "Converted to UPPERCASE",
    "In kleinbuchstaben umgewandelt": "Converted to lowercase",
    "In Titel-Schreibweise umgewandelt": "Converted to Title Case",
    "Leerzeilen entfernt": "Blank lines removed",
    "Zeilen sortiert (A → Z)": "Lines sorted (A → Z)",
    "Zeilen sortiert (Z → A)": "Lines sorted (Z → A)",
    "Doppelte Zeilen entfernt": "Duplicate lines removed",
    "Als Base64 kodiert": "Encoded as Base64",
    "Aus Base64 dekodiert": "Decoded from Base64",
    "URL-kodiert": "URL-encoded",
    "URL-dekodiert": "URL-decoded",
    "Schreibgeschützt – Text nicht geändert": "Read-only – text not modified",
    "Keine Änderung nötig": "No change needed",
    "Umwandlung fehlgeschlagen:\n{err}": "Conversion failed:\n{err}",
    "Wort- & Textstatistik": "Word & Text Statistics",
    "Kennzahl": "Metric",
    "Dokument": "Document",
    "Wörter": "Words",
    "Zeichen (mit Leerzeichen)": "Characters (with spaces)",
    "Zeichen (ohne Leerzeichen)": "Characters (without spaces)",
    "Zeilen": "Lines",
    "Nicht-leere Zeilen": "Non-empty lines",
    "Absätze": "Paragraphs",
    "Lesezeit (~200 Wörter/Min.)": "Reading time (~200 words/min)",
    "0 Sek.": "0 sec",
    "{s} Sek.": "{s} sec",
    "{m} Min.": "{m} min",
    "{m} Min. {s} Sek.": "{m} min {s} sec",
    "Schließen": "Close",
})
