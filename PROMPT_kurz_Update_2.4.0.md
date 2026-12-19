# Kurz-Prompt für die lokale KI: FederCode 2.4.0 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.4.0** (Python 3 + tkinter, nur Standardbibliothek).
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.4.0.exe` / `dist\FederCode-2.4.0.msi`.
4. Danach mit mir die „Prüfliste Windows“ aus der README.md durchgehen (Punkte 8–10:
   Code-Vorschläge, Auto-Schließen, Schalter „Vorschläge“) und notieren, was klappt und was nicht.

Neu in 2.4.0 (nur zur Orientierung): Code-Vorschläge beim Tippen
(`federcode_app/completion_*.py`, `completer.py`: Sprachwörter, Snippets, Dokumentwörter,
JSON-Schlüssel; Statusleiste „Vorschläge“, Strg+Leertaste) und Auto-Schließen von Klammern,
Anführungszeichen und HTML-Endtags (`federcode_app/autoclose.py`).

=== PROMPT ENDE ===