# Kurz-Prompt für die lokale KI: FederCode 2.4.1 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.4.1** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in `REGELN_LOKALE_KI.md`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.4.1.exe` / `dist\FederCode-2.4.1.msi`.
4. Danach mit mir die „Prüfliste Windows“ aus der README.md durchgehen (besonders Punkte 8–10:
   Code-Vorschläge direkt unter dem Cursor, verschachtelte Klammern `((`, AltGr `{`/`[`,
   Schalter „Vorschläge“ schaltet auch Auto-Schließen ab) und notieren, was klappt und was nicht.

Neu in 2.4.1 (Bugfix-Update): verschachtelte Klammern & QWERTZ-AltGr beim Auto-Schließen,
Schalter „Vorschläge“ schaltet auch Auto-Close ab, Popup an der Cursor-Spalte mit Randklemmen
und Zoom-Schrift, Cache mit Sprachwechsel-Erkennung, Bash-`if`-Snippet & Snippet-Einrückung,
CSS-/PowerShell-Bindestriche und `Strg+Leertaste` auf macOS.

=== PROMPT ENDE ===
