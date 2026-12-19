# Kurz-Prompt für die lokale KI: FederCode 2.2.1 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.2.1** (Python 3 + tkinter, nur Standardbibliothek).
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.2.1.exe` / `dist\FederCode-2.2.1.msi`.
   (Mac: `./packaging/build_mac.sh`.)

Neu in 2.2.1 (nur zur Orientierung): Absturz beim Einfügen mit Strg+V in der EXE behoben
(`federcode_app/editor_widget.py`), Fehlerprotokoll `crash.log` im Ordner der Einstellungen
(`%APPDATA%\FederCode\`), eigene Handler für Einfügen/Kopieren/Ausschneiden, Rechtsklick-Menü.

=== PROMPT ENDE ===
