# Kurz-Prompt für deine lokale KI: FederCode 3.6.0 (Windows-only) testen & EXE/MSI bauen

Bitte führe im aktuellen Projektordner `FederCode-Version-3.6.0` alle Tests aus, prüfe die neuen 3.6.0-Funktionen unter Windows 11 und baue anschließend die Windows-EXE und den Windows-MSI-Installer.

## 1. Test- & Smoke-Check (zuerst!)
```bat
py -3 -m unittest discover -s tests -t . -v
py -3 smoke_test.py
```
- Erwartet: **100 % grüne Tests** (0 Failures, 0 Errors) und **`SMOKE-TEST OK`**.
- Prüfe zusätzlich, dass keine `.py`-Datei länger als 300 Zeilen ist und im Projektordner keine ungewollte `federcode_settings.json` durch die Tests zurückbleibt.

## 2. Gezielte Windows-11-Checks für alle Neuerungen in 3.6.0 (inkl. 3.5.1-Basis)
1. **Sitzungs-Wiederherstellung standardmäßig AUS:**
   - Programm starten (`py -3 federcode.py`), eine Datei öffnen, schließen und neu starten → FederCode muss mit einem **leeren Tab** starten (nicht die letzte Datei wieder öffnen).
   - Unter *Einstellungen → Allgemein* die Option **„Letzte Sitzung beim Start wiederherstellen“** aktivieren, Datei öffnen, neu starten → jetzt wird die Sitzung wiederhergestellt. Danach wieder auf Aus stellen.
2. **Neuer Reiter „Fenstergrößen“ in den Einstellungen:**
   - *Ansicht → Einstellungen → Fenstergrößen* öffnen: Alle 5 Dialoge (**Einstellungen**, **Hilfe & Änderungsprotokoll**, **Befehlspalette**, **KI-Chat**, **KI-Ergebnis**) mit Breite × Höhe (px), Checkbox **„Geänderte Dialoggrößen beim Schließen automatisch merken“** und Button **„Standardgrößen wiederherstellen“** prüfen.
   - Alle 5 Dialoge kurz öffnen (kein `TclError`, zentriert, großzügige Startmaße). Einen Dialog per Maus vergrößern, schließen, neu öffnen → die neue Größe muss automatisch gemerkt worden sein.
3. **Performance bei großen HTML-Dateien (~156 KB+):**
   - Eine größere HTML-Datei (~150–200 KB, idealerweise auch mit langen/minifizierten Zeilen) öffnen, scrollen, tippen und Cursor bewegen → muss spürbar flüssig reagieren ohne Ruckeln oder Einfrieren.
4. **3.5.1-Regression-Check:**
   - Unter *Einstellungen → KI & MCP* kurz *API-Schlüssel exportieren (PC-Umzug) …* anklicken → Passwort-Dialog öffnet sauber ohne `TclError`.

## 3. Windows-EXE & MSI-Installer bauen (Windows-only, kein macOS!)
```bat
packaging\build_exe.bat
packaging\build_msi.bat
```
- Prüfe, dass `dist\FederCode-3.6.0.exe` und `dist\FederCode-3.6.0.msi` erzeugt werden.
- Starte `dist\FederCode-3.6.0.exe` kurz zur Verifikation (Fenstertitel `Neu - FederCode 3.6.0 by Sebastian Teschner`, legt `federcode_settings.json` neben der EXE an).
- Prüfe das MSI mit `wix msi validate dist\FederCode-3.6.0.msi` (falls verfügbar) und stelle sicher, dass `UpgradeCode="13cd64ab-d163-4b2e-9e90-1d30c3fb9293"` sowie die `Users`-Ordnerberechtigung in `INSTALLFOLDER` intakt sind.

## 4. Abschlussbericht
Erstelle am Ende einen kompakten Bericht mit:
- Testanzahl & Ergebnis (`unittest` + `smoke_test.py`)
- Ergebnis aller 3.6.0-Feature-Checks unter Windows 11
- Dateigrößen & Prüfstatus von `dist\FederCode-3.6.0.exe` und `dist\FederCode-3.6.0.msi`
- Eventuelle Funde oder Fehler (falls vorhanden, mit Datei & Zeile)
