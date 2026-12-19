Wir arbeiten an meinem Python-Editor **FederCode 3.4.0** (Python 3 + tkinter, nur Standardbibliothek).
Beachte bei allen Änderungen die Checkliste in \`REGELN_LOKALE_KI.md\`.
Antworte auf Deutsch, kurz, Schritt für Schritt.

Hinweis: FederCode 3.4.0 enthält bereits alle Änderungen seit 2.4.0 (2.4.1 Bugfixes,
2.5.0 Tabs/JSON-XML/Markdown-Vorschau, 2.6.0 5-Reiter-Einstellungen/Themes/Lesezeichen/
Text-Werkzeuge/Statistik, 3.0.0 KI-Assistent/MCP/Web-Links/Lexikon/Plug-ins/Palette/
Snippets/Datei-Überwachung/Auto-Backup/Emojis, 3.1.0 Diktat → KI-Feinschliff,
3.2.0 Drucken & direkter PDF-Export, 3.3.0 CSV-/Tabellen-Helfer/Vorlagen/Diff-Tabs/
Generatoren/Regex-Tester/Anonymisierer/Webhook-HA/Code-Folding/Externe Werkzeuge sowie
neu in 3.4.0 alle Windows-Fixes und neuen UX-Funktionen).
Du musst die Zwischenversionen nicht kennen – der aktuelle Projektordner ist der vollständige Stand.

Deine Aufgabe:
1. Tests starten: \`py smoke_test.py\` (muss „SMOKE-TEST OK“ zeigen, ohne Tkinter-Callback-Fehler) – oder \`run_tests.bat\`.
2. Wenn etwas rot ist: die Fehlermeldung vorlesen, die Ursache erklären und sagen, was in welcher
   Datei zu ändern ist.
3. Wenn alles grün ist: bauen mit \`packaging\build_exe.bat\` (EXE) und danach
   \`packaging\build_msi.bat\` (MSI). Ergebnis: \`dist\FederCode-3.4.0.exe\` / \`dist\FederCode-3.4.0.msi\`.
4. Danach mit mir testen (alle Neuerungen aus 3.4.0 + wichtige Kernfunktionen):
   - **Größere, mittig zentrierte Fenster (NEU in 3.4.0):** *Einstellungen* (860×680, ab 2. Öffnen
     sofort dank Font-Cache), *Hilfe* (\`F1\`, 980×720), *MCP-Konfiguration* (840×620) und *KI-Fenster*
     öffnen mittig auf dem Bildschirm und lassen sich frei vergrößern; \`Escape\` schließt zuverlässig.
   - **Echter Tab-Modus (NEU in 3.4.0):** Unter *Ansicht → Tab-Modus aktivieren* (und *Einstellungen →
     Tabs & Dateien*): Bei aktivem Tab-Modus öffnen \`Strg+N\` und \`Strg+O\` echte neue Tabs (statt den
     ersten Tab zu ersetzen); bei ausgeschaltetem Tab-Modus reiner Einzelfenster-Modus ohne Tab-Leiste.
   - **KI-Chat & „Immer im Vordergrund“ (NEU in 3.4.0):** \`Strg+Alt+C\` (oder *Extras → KI-Assistent →
     KI-Chat öffnen …*) → mehrere Rückfragen im Verlauf senden, Editor-Kontext-Option testen,
     **„Immer im Vordergrund“** unten links umschalten und Antwort per Klick ins Hauptfenster übernehmen
     (*Gesamten Text ersetzen*, *Markierung ersetzen*, *Am Cursor einfügen*, *Als Diff vergleichen*).
   - **Klickbare Code-Folding-Pfeile (NEU in 3.4.0):** Python- oder JSON-Datei öffnen → kleine Pfeile
     (\`▾\` / \`▸\`) direkt im Zeilennummern-Rand anklicken zum Falten/Entfalten; unter
     *Einstellungen → Editor* separat abschaltbar.
   - **Windows-System-Design & Titelleiste (NEU in 3.4.0):** Unter *Ansicht → Design* bzw.
     *Einstellungen → Allgemein* „Windows-System (Auto)“ wählen und prüfen, dass sich die
     Windows-Titelleiste automatisch an dunkle und helle Designs anpasst.
   - **Rechtsklick → Onlinesuche (NEU in 3.4.0):** Wort markieren → Rechtsklick → *Onlinesuche (Google)*;
     Suchmaschine unter *Einstellungen → Web & Plugins* (Google, DuckDuckGo, Bing, Ecosia, Startpage,
     Benutzerdefiniert) umschalten.
   - **Hilfe direkt bei Plug-ins & Externen Werkzeugen (NEU in 3.4.0):** *Plug-in-Hilfe & Anleitung*
     unter *Einstellungen → Web & Plugins* sowie *Hilfe & Beispiele* im Dialog *Externe Werkzeuge verwalten …*
     prüfen (inkl. Windows-Argument-Fix für z. B. \`py -3 -c "print(42)"\`).
   - **Weitere Kernfunktionen:** Drucken (\`Strg+P\`) & PDF-Export, Diff (Tabs & Zwischenablage),
     Diktat → KI-Feinschliff (\`Strg+Umschalt+D\`), Befehlspalette (\`Strg+K\`), DE/EN-Wechsel & Hilfe (\`F1\`).
