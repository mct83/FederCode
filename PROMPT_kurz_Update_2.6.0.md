# Kurz-Prompt für die lokale KI: FederCode 2.6.0 prüfen und bauen

Zum Einfügen in LM Studio / Strata (Qwen). Alles zwischen den Linien kopieren.

---

=== PROMPT ANFANG ===

Wir arbeiten an meinem Python-Editor **FederCode 2.6.0** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in `REGELN_LOKALE_KI.md`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-2.6.0.exe` / `dist\FederCode-2.6.0.msi`.
4. Danach mit mir testen (inkl. der Neuerungen ab 2.5.0):
   - **Tab-Leiste & Sitzung:** *Ansicht → Tab-Leiste* ein-/ausblenden, `Strg+T` / `Strg+W` / `Strg+Tab`,
     Mittelklick zum Schließen und Sitzungswiederherstellung beim Neustart.
   - **JSON- & XML-Werkzeuge:** *Extras → JSON / XML* (Formatieren `Strg+Alt+J` / `Strg+Alt+X`,
     Komprimieren, Prüfen mit Sprung zur Fehlerzeile).
   - **Markdown-Live-Vorschau:** `F12` (oder `Strg+Umschalt+P`) öffnet die Browser-Vorschau mit Live-Reload.
   - **Einstellungen-Upgrade:** 5 Reiter (*Allgemein* inkl. Live-Schriftvorschau, *Editor*,
     *Tabs & Dateien* inkl. Sitzungswiederherstellung, *Vorschau & Vergleich*, *Sprache & Diktat*),
     **Übernehmen** ohne Schließen sowie **Exportieren / Importieren** als JSON.
   - **Farb-Themes:** *Ansicht → Design* (*Dunkel*, *Hell*, *Nord*, *Sepia (Warm)*, *Hoher Kontrast*).
   - **Lesezeichen:** `Strg+F2` zum Setzen/Entfernen (Marker in Zeilennummern-Spalte),
     `F2` / `Umschalt+F2` zum Springen, Wechsel zwischen Tabs.
   - **Text-Werkzeuge:** *Extras → Text-Werkzeuge* (Groß/Klein/Titel, Leerzeilen/Duplikate,
     Sortieren A→Z / Z→A, Base64 & URL, 1-Schritt-`Strg+Z`).
   - **Wort- & Textstatistik:** Klick auf den Zähler unten rechts in der Statusleiste (Dokument + Auswahl).

=== PROMPT ENDE ===
