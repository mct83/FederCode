# Kurz-Prompt für die lokale KI: Update auf FederCode 2.2.0

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.2.0** (Python 3 + tkinter, nur Standardbibliothek).
Antworte auf Deutsch, kurz, Schritt für Schritt.

**Wichtig:** Die Dateien aus der ZIP habe ich (Basti) **schon selbst ersetzt**. Du ersetzt,
kopierst, entpackst, löschst oder überschreibst **keine** Dateien und schlägst das auch nicht vor.

Deine Aufgabe nur:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und mir sagen, **was ich
   in welcher Datei ändern soll** (ich ändere es selbst).
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.2.0.exe` / `dist\FederCode-2.2.0.msi`.
   (Mac: `./packaging/build_mac.sh`.)

Neu in 2.2.0 (nur zur Orientierung): Dark-Mode-Rahmen um die aktive Zeile jetzt sichtbar,
Hilfe-Fenster (F1), Änderungsprotokoll im Programm, Sprache Deutsch/English, Button
„Einstellungen zurücksetzen“. Neue Dateien: `i18n*.py`, `help_*.py`, `changelog_data.py`,
`line_frame.py`, `language_actions.py`.

=== PROMPT ENDE ===
