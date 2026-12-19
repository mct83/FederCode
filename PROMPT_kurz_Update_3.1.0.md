# Kurzer Prompt für deine lokale KI (FederCode 3.1.0)

Diesen Text in deinen KI-Chat kopieren, sobald der Projektordner **FederCode 3.1.0** geöffnet ist:

```text
Wir arbeiten an meinem Python-Editor **FederCode 3.1.0** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in `REGELN_LOKALE_KI.md`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Hinweis: FederCode 3.1.0 enthält bereits alle Änderungen seit 2.4.0 (2.4.1 Bugfixes,
2.5.0 Tabs/JSON-XML/Markdown-Vorschau, 2.6.0 5-Reiter-Einstellungen/Themes/Lesezeichen/
Text-Werkzeuge/Statistik, 3.0.0 KI-Assistent/MCP/Web-Links/Lexikon/Plug-ins/Palette/
Snippets/Datei-Überwachung/Auto-Backup/Emojis sowie neu in 3.1.0 Diktat → KI-Feinschliff).
Du musst die Zwischenversionen nicht kennen – der aktuelle Projektordner ist der vollständige Stand.

Deine Aufgabe:
1. Tests starten: `py smoke_test.py` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder `run_tests.bat`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit `packaging\build_exe.bat` (EXE) und danach
   `packaging\build_msi.bat` (MSI). Ergebnis: `dist\FederCode-3.1.0.exe` / `dist\FederCode-3.1.0.msi`.
4. Danach mit mir testen (alle Neuerungen seit 2.5.0 inkl. 3.1.0):
   - **Diktat → KI-Feinschliff (NEU in 3.1.0):** `Strg+Umschalt+D` (oder *Extras → KI-Assistent →
     Diktat verfeinern …* / Rechtsklick / Befehlspalette `Strg+K`). Alle 5 Modi testen
     (Bereinigter Fließtext, Strukturierte Notiz, To-do-/Checkliste, E-Mail-Entwurf,
     Protokoll/Zusammenfassung) sowie unter *Einstellungen → Sprache & Diktat* den Schalter
     „Nach Diktat automatisch KI-Feinschliff öffnen“ und den Standard-Modus.
   - **Tab-Leiste & Sitzung:** *Ansicht → Tab-Leiste*, `Strg+T` / `Strg+W` / `Strg+Tab`, Mittelklick
     zum Schließen, Sitzungswiederherstellung beim Neustart.
   - **JSON- & XML-Werkzeuge:** *Extras → JSON / XML* (Formatieren `Strg+Alt+J` / `Strg+Alt+X`,
     Komprimieren, Prüfen mit Sprung zur Fehlerzeile).
   - **Markdown-Live-Vorschau:** `F12` (oder `Strg+Umschalt+P`).
   - **Einstellungen & Themes:** 7 Reiter inkl. **Übernehmen** und JSON-Export/-Import;
     *Ansicht → Design* (Dunkel, Hell, Nord, Sepia (Warm), Hoher Kontrast).
   - **Lesezeichen:** `Strg+F2` setzen/entfernen, `F2` / `Umschalt+F2` springen.
   - **Text-Werkzeuge & Statistik:** *Extras → Text-Werkzeuge* (Groß/Klein/Titel, Sortieren,
     Duplikate, Base64 & URL); Klick auf den Zähler unten rechts zeigt die Textstatistik.
   - **KI-Assistent & MCP-Server:** *Einstellungen → KI & MCP* (Profile Strata/LM Studio, Hermes Agent,
     Grok, OpenAI/ChatGPT, Claude, Gemini, Benutzerdefiniert – frei anpassbar, „Profil zurücksetzen“,
     „Alle Profile zurücksetzen“, „Verbindung testen“, „MCP-Konfiguration …“); im Editor
     *Extras → KI-Assistent* & Rechtsklick (`Strg+Alt+I` Freier Prompt).
   - **Web-Links & Browser:** Links per `Strg+Klick` oder Rechtsklick öffnen; Browser unter
     *Einstellungen → Web & Plugins* wählen.
   - **Lexikon:** Wort markieren + `Strg+Alt+L` (oder Rechtsklick).
   - **Plug-ins:** *Einstellungen → Web & Plugins → Beispiel-Plug-in anlegen*, dann *Extras → Plug-ins*.
   - **Befehlspalette:** `Strg+K` und z. B. „Diktat“, „Nord“ oder „Emoji“ tippen.
   - **Eigene Textbausteine:** *Extras → Textbausteine verwalten …* oder Kürzel + `Strg+Alt+B`.
   - **Datei-Überwachung & Auto-Backup:** *Einstellungen → Tabs & Dateien* (beide einzeln ein-/ausschaltbar).
   - **Emoji-Auswahl:** `Strg+Umschalt+E`, DE/EN-Suche.
   - **Ausführliche Hilfe (DE/EN):** `F1` öffnen und die 3.0.0-/3.1.0-Kapitel prüfen.
```
