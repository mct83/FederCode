# Kurz-Prompt für die lokale KI: FederCode 2.5.0 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.5.0** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in `REGELN_LOKALE_KI.md`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.5.0.exe` / `dist\FederCode-2.5.0.msi`.
4. Danach mit mir testen:
   - **Tabs & Sitzung:** `Strg+T` / `Strg+W` / `Strg+Tab`, *Ansicht → Tab-Leiste anzeigen* aus/an,
     Neustart stellt offene Dateien und Einstellung wieder her.
   - **JSON / XML:** *Extras → JSON / XML* (Formatieren `Strg+Alt+J` / `Strg+Alt+X`, Minifizieren,
     Prüfen inkl. Cursor-Sprung bei Fehler und 1-Schritt-`Strg+Z`).
   - **Live-Markdown-Vorschau:** `.md`-Datei mit `F12` im Browser öffnen (Dark/Light-Design,
     Live-Neuladen), über *Extras → Markdown-Vorschau aktivieren* ein-/ausschalten (bleibt beim Neustart erhalten).

=== PROMPT ENDE ===
