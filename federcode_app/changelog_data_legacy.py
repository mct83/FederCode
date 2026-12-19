# -*- coding: utf-8 -*-
"""
changelog_data_legacy.py – Ältere Versions-Einträge (bis 2.4.1) für changelog_data.py.

Zweck:     Lagert ältere Änderungsprotokoll-Einträge aus, damit changelog_data.py
           auch mit neuen 3.x-Versionen kompakt unter 300 Zeilen bleibt.
Schnittstelle:
    LEGACY_ENTRIES – Liste von (version, datum, [(art, deutsch, englisch), …]).
Benutzt von: changelog_data.py.
"""

LEGACY_ENTRIES = [
    ("2.4.1", "19.12.2026", [
        ("fix", "Auto-Schließen: Verschachtelte Klammern ((, [[, {{ funktionieren jetzt "
                "sauber; auf deutschen Windows-Tastaturen (QWERTZ) klappt AltGr für { [ ] } "
                "(und Option auf macOS).",
         "Auto-close: nested brackets ((, [[, {{ now work properly; AltGr for { [ ] } "
         "works on German Windows keyboards (and Option on macOS)."),
        ("fix", "Schalter „Vorschläge“ in der Statusleiste schaltet jetzt wie in der Hilfe "
                "beschrieben auch das Auto-Schließen und HTML-Endtags komplett ab.",
         "The “Suggestions” switch in the status bar now also turns off auto-close and "
         "HTML end tags completely, matching the help text."),
        ("fix", "Vorschlags-Fenster sitzt jetzt direkt unter der Cursor-Spalte statt am "
                "Zeilenanfang, klemmt am rechten und unteren Bildschirmrand, folgt dem Zoom "
                "und aktualisiert JSON-Schlüssel sofort nach manuellem Sprachwechsel.",
         "The suggestion popup now aligns with the cursor column instead of the line start, "
         "clamps to the right and bottom screen edges, follows zoom, and updates JSON keys "
         "immediately after a manual language switch."),
        ("fix", "Snippets: Tippfehler im Bash-if-Snippet (]]] → ]]) behoben, mehrzeilige "
                "Snippets übernehmen die Zeileneinrückung; Bindestriche in CSS-Eigenschaften "
                "und PowerShell-Operatoren (-eq) werden beim Tippen gefunden; auf macOS bleibt "
                "Strg+Leertaste (statt ⌘+Leertaste/Spotlight).",
         "Snippets: fixed typo in the Bash if snippet (]]] → ]]), multi-line snippets keep "
         "the current line indentation; hyphens in CSS properties and PowerShell operators "
         "(-eq) match while typing; macOS keeps Ctrl+Space (instead of ⌘+Space/Spotlight)."),
    ]),
    ("2.4.0", "13.12.2026", [
        ("neu", "Code-Vorschläge beim Tippen: Schlüsselwörter der Sprache, fertige Bausteine "
                "(Snippets mit Cursor-Ziel) und Wörter aus dem Dokument; Tab/Enter übernimmt, "
                "Esc schließt, ↑/↓ wählen; Strg+Leertaste zeigt sie sofort. Schalter "
                "„Vorschläge“ in der Statusleiste (neben „Rahmen“).",
         "Code suggestions while typing: language keywords, ready-made snippets (with cursor "
         "target) and words from the document; Tab/Enter accepts, Esc closes, ↑/↓ select; "
         "Ctrl+Space shows them immediately. “Suggestions” switch in the status bar "
         "(next to “Frame”)."),
        ("neu", "JSON: Schlüssel, die im selben Dokument schon vorkommen, werden vorgeschlagen "
                "(zuerst, in der Reihenfolge ihres Auftretens).",
         "JSON: keys that already appear in the same document are suggested (first, in order "
         "of their appearance)."),
        ("neu", "Auto-Schließen: Klammern und Anführungszeichen schließen sich selbst (Cursor "
                "in der Mitte, erneutes Tippen des Schließzeichens springt darüber weg); "
                "HTML ergänzt das Endtag, Cursor davor; Apostroph in Wortmitte bleibt stehen.",
         "Auto-close: brackets and quotes close themselves (cursor in the middle, retyping the "
         "closer skips over it); HTML adds the end tag, cursor before it; an apostrophe inside "
         "a word stays as it is."),
        ("chg", "Schlüsselwort-Listen kommen jetzt aus einer gemeinsamen Quelle – Färbung und "
                "Vorschläge verwenden dieselben Wörter; 48 neue Tests.",
         "Keyword lists now come from one shared source – coloring and suggestions use the same "
         "words; 48 new tests."),
    ]),
    ("2.3.0", "12.12.2026", [
        ("neu", "Rechtschreibprüfung (Windows): Deutsch, Englisch oder Deutsch + Englisch, rote "
                "Unterstreichung, Vorschläge per Rechtsklick, zum Wörterbuch hinzufügen, ignorieren.",
         "Spell checking (Windows): German, English or German + English, red underline, "
         "suggestions by right-click, add to dictionary, ignore."),
        ("neu", "Schalter „ABC“ in der Statusleiste neben „Rahmen“ (Klick = ein/aus, Rechtsklick = "
                "Sprache), F7, Menü Extras. Code-Dateien: nur Kommentare und Strings.",
         "“ABC” switch in the status bar next to “Frame” (click = on/off, right-click = language), "
         "F7, Extras menu. Code files: only comments and strings."),
        ("neu", "Selbsttest in eigenem Prozess vor der ersten Benutzung; bei Fehlern bleibt die "
                "Prüfung aus.",
         "Self-test in a separate process before first use; on errors spell checking stays off."),
        ("neu", "Diktat per Mikrofon (Windows): „Diktat“ in der Statusleiste oder F9 – "
                "Windows-Spracheingabe (Win+H) oder klassische Spracherkennung.",
         "Dictation by microphone (Windows): “Dictate” in the status bar or F9 – Windows voice "
         "typing (Win+H) or classic speech recognition."),
        ("neu", "Mac: Hinweis auf das Diktat von macOS (zweimal Fn).",
         "Mac: hint to macOS dictation (press Fn twice)."),
        ("chg", "Meldungen in der Statusleiste bleiben 8 Sekunden stehen.",
         "Status bar messages stay visible for 8 seconds."),
    ]),
    ("2.2.1", "12.12.2026", [
        ("fix", "Absturz der EXE beim Einfügen mit Strg+V ohne markierten Text (Fehler im internen "
                "Vermittler des Textfelds: ein gewollter Tk-Fehler beendete das Programm).",
         "EXE crashed on Ctrl+V when no text was selected (bug in the text widget's internal "
         "proxy: an intended Tk error ended the program)."),
        ("fix", "Strg+A markiert jetzt überall den ganzen Text.",
         "Ctrl+A now selects all text on every platform."),
        ("neu", "Eigenes Einfügen/Kopieren/Ausschneiden mit Fehlermeldung in der Statusleiste, "
                "Zeilenenden werden vereinheitlicht, Einfügen über eine Auswahl ist ein Rückgängig-Schritt.",
         "Own paste/copy/cut with error messages in the status bar, line endings are normalised, "
         "pasting over a selection is one undo step."),
        ("neu", "Rechtsklick-Menü im Text (Ausschneiden, Kopieren, Einfügen, Alles markieren).",
         "Right-click menu in the text (Cut, Copy, Paste, Select all)."),
        ("neu", "Fehlerprotokoll crash.log (im Ordner der Einstellungen) und Meldungsfenster statt "
                "stillem Beenden.",
         "Error log crash.log (in the settings folder) and a message box instead of silently "
         "closing."),
    ]),
    ("2.2.0", "10.12.2026", [
        ("fix", "Dark Mode: Rahmen um die aktive Zeile war unsichtbar (Tk zeichnet Tag-Rahmen "
                "schwarz) – jetzt eigener Rahmen in kräftigem Blau; Zeilennummern-Trennlinie, "
                "aktive Zeile, Auswahl, Fundstellen und Vergleichsfarben deutlich besser sichtbar.",
         "Dark mode: the frame around the active line was invisible (Tk draws tag borders "
         "black) – it is now drawn in a strong blue; line-number separator, active line, "
         "selection, search hits and comparison colours are much easier to see."),
        ("neu", "Hilfe-Fenster mit allen Funktionen, durchsuchbar (Hilfe → Hilfe anzeigen oder F1).",
         "Help window explaining every feature, searchable (Help → Show help or F1)."),
        ("neu", "Änderungsprotokoll im Programm (Hilfe → Änderungsprotokoll).",
         "Changelog inside the program (Help → Changelog)."),
        ("neu", "Oberfläche auf Deutsch (Standard) oder Englisch; Umschalten wirkt sofort "
                "(Einstellungen → Sprache).",
         "User interface in German (default) or English; switching takes effect immediately "
         "(Settings → Language)."),
        ("neu", "Einstellungen zurücksetzen (Einstellungen-Fenster und Menü Ansicht) mit Rückfrage; "
                "„Zuletzt geöffnet“ und Fensterlage bleiben.",
         "Reset settings (settings window and View menu) with a confirmation; “Recent files” "
         "and the window position are kept."),
    ]),
    ("2.1.1", "10.12.2026", [
        ("fix", "Fünf GUI-Tests schlugen unter Windows fehl, weil simulierte Tastendrücke ohne "
                "Fensterfokus verloren gehen – Tests erzwingen jetzt den Fokus; Vergleichsfenster "
                "holt sich beim Öffnen den Fokus.",
         "Five GUI tests failed on Windows because simulated key presses are lost without window "
         "focus – tests now force the focus; the comparison window takes the focus when opened."),
        ("chg", "build_exe.bat nennt fehlgeschlagene Tests namentlich und kennt --ohne-tests; "
                "neu: run_tests.bat.",
         "build_exe.bat lists failed tests by name and knows --ohne-tests (skip tests); "
         "new: run_tests.bat."),
    ]),
    ("2.1.0", "10.12.2026", [
        ("neu", "Dateien vergleichen: nebeneinander oder untereinander, farbig mit Wort-Markierung, "
                "gemeinsames Scrollen, F7/Umschalt+F7, Leerzeichen/Groß-klein ignorieren.",
         "Compare files: side by side or stacked, coloured with word highlights, synchronised "
         "scrolling, F7/Shift+F7, ignore whitespace/case."),
        ("neu", "Vorschau im Browser (Strg+Umschalt+P, F12) mit automatischem Neuladen nach dem "
                "Speichern; lokaler Server nur auf 127.0.0.1.",
         "Preview in the browser (Ctrl+Shift+P, F12) with automatic reload after saving; local "
         "server on 127.0.0.1 only."),
        ("neu", "macOS: ⌘-Kürzel, App-Menü, „Öffnen mit“, Bau-Skripte für .app und .dmg.",
         "macOS: ⌘ shortcuts, app menu, “Open With”, build scripts for .app and .dmg."),
        ("fix", "Ein leerer Neustart galt fälschlich als „geändert“ (*Neu).",
         "A fresh empty start was wrongly treated as “modified” (*New)."),
    ]),
    ("2.0.0", "10.12.2026", [
        ("fix", "Ersetzen ersetzte nicht den gezeigten Treffer; neue Optionen Wort, Regex, Auswahl, "
                "Rückwärtssuche; „Alle ersetzen“ ist ein Rückgängig-Schritt.",
         "Replace did not replace the match shown; new options Word, Regex, Selection, backward "
         "search; “Replace all” is a single undo step."),
        ("fix", "Beim Scrollen großer Dateien fehlte Text (Fensterhöhe über 32.767 Pixel) – neuer "
                "Editor mit eigenem Scrollen und Zeilennummern nur für sichtbare Zeilen.",
         "Text went missing while scrolling large files (window height over 32,767 pixels) – new "
         "editor with its own scrolling and line numbers for visible lines only."),
        ("fix", "Ungespeicherte Änderungen wurden nie erkannt; Drag & Drop ersetzte den Text ohne "
                "Nachfrage; Speichern konnte die Datei zerstören; Zeilenenden wurden gemischt; "
                "falsche Färbung bei Überlappungen.",
         "Unsaved changes were never detected; drag & drop replaced the text without asking; "
         "saving could destroy the file; line endings got mixed; wrong colouring of overlaps."),
        ("neu", "Aufteilung in kleine Module, viele neue Sprachen, Spracherkennung, Klammerprüfung, "
                "Kodierungen (UTF-8/16, ANSI), Zeilenenden, Zuletzt geöffnet, Zoom, Schreibschutz, "
                "automatische Tests.",
         "Split into small modules, many new languages, language detection, bracket checking, "
         "encodings (UTF-8/16, ANSI), line endings, recent files, zoom, read-only mode, "
         "automated tests."),
    ]),
]
