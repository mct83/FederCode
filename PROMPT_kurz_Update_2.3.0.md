# Kurz-Prompt für die lokale KI: FederCode 2.3.0 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.3.0** (Python 3 + tkinter, nur Standardbibliothek).
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.3.0.exe` / `dist\FederCode-2.3.0.msi`.
   (Mac: `./packaging/build_mac.sh`.)
4. Danach mit mir die „Prüfliste Windows“ aus der README.md durchgehen (Rechtschreibprüfung,
   Diktat) und notieren, was klappt und was nicht.

Neu in 2.3.0 (nur zur Orientierung): Windows-Rechtschreibprüfung Deutsch/Englisch
(`federcode_app/spell_*.py`, Statusleiste „ABC“, F7) und Diktat per Mikrofon
(`federcode_app/speech_*.py`, Statusleiste „Diktat“, F9). Die EXE startet sich für den
Selbsttest der Rechtschreibprüfung kurz selbst mit `--spell-selftest` – das ist gewollt.

=== PROMPT ENDE ===
