# Kurz-Prompt für deine lokale KI: FederCode 3.5.0 (Windows-only) testen & EXE/MSI bauen

Bitte führe im Ordner `D:\GROK\Coda\FederCode-Version-3.5.0` alle Tests aus, prüfe die neuen 3.5.0-Funktionen unter Windows 11 und baue anschließend die Windows-EXE und den Windows-MSI-Installer.

## 1. Test- & Smoke-Check (zuerst!)
```bat
cd /d D:\GROK\Coda\FederCode-Version-3.5.0
py -3 -m unittest discover -s tests -t . -v
py -3 smoke_test.py
```
- Erwartet: **100 % grüne Tests** (0 Failures, 0 Errors) und **`SMOKE-TEST OK`**.
- Prüfe zusätzlich, dass keine `.py`-Datei länger als 300 Zeilen ist und im Projektordner keine ungewollte `federcode_settings.json` durch die Tests zurückbleibt.

## 2. Gezielte Windows-11-Checks für alle 7 Neuerungen in 3.5.0
1. **Einstellungen zentriert:** Programm starten (`py -3 federcode.py`), *Ansicht → Einstellungen* öffnen → Fenster muss sofort sauber **mittig über dem Hauptfenster** erscheinen (nicht oben links bei `(0, 0)`).
2. **Größere Befehlspalette (`Strg+K`):** Muss deutlich größer (`780×560`, min. `640×420`, vergrößerbar, zentriert) öffnen; Befehle & Shortcuts gut lesbar.
3. **Größeres Hilfe-Fenster (`F1`):** Muss groß (`1120×820`, max. 90 % Bildschirmgröße, zentriert, vergrößerbar) öffnen; 3.5.0-Abschnitte in DE & EN prüfen.
4. **Persistente `federcode_settings.json` & eigener Speicherpfad:**
   - Nach Ändern einer Einstellung liegt `federcode_settings.json` neben der EXE / im Programmordner.
   - Unter *Einstellungen → Allgemein → Speicherort der Konfiguration* einen eigenen Ordner wählen, *Übernehmen* klicken, prüfen dass `federcode_settings.json` dort angelegt wird, anschließend *Standard wiederherstellen*.
5. **Windows-DPAPI-Verschlüsselung:** Unter *Einstellungen → KI & MCP* einen Test-API-Key (und optional MCP-API-Key) eintragen und speichern → in `federcode_settings.json` darf **kein Klartext** stehen, sondern `dpapi:v1:…`. Nach Neustart wird der Key korrekt wieder entschlüsselt.
6. **API-Schlüssel-Export/-Import (PC-Umzug):** Unter *Einstellungen → KI & MCP* per *API-Schlüssel exportieren (PC-Umzug) …* eine `.fckeys`-Datei mit Passwort erstellen, prüfen dass kein Klartext darin steht, dann mit falschem Passwort (Fehlermeldung erwartet) und korrektem Passwort (*API-Schlüssel importieren …*) testen.
7. **Englischer MCP- & KI-System-Prompt + Antwortsprache (DE/EN):** Unter *Einstellungen → KI & MCP* prüfen, dass der Standard-System-Prompt auf Englisch steht und die **KI-Antwortsprache** zwischen *Deutsch* und *Englisch* umschaltbar ist. Auch `federcode_mcp.py` (`initialize` / `get_app_info`) kurz prüfen.

## 3. Windows-EXE & MSI-Installer bauen (Windows-only, kein macOS!)
```bat
cd /d D:\GROK\Coda\FederCode-Version-3.5.0
packaging\build_exe.bat
packaging\build_msi.bat
```
- Prüfe, dass `dist\FederCode-3.5.0.exe` und `dist\FederCode-3.5.0.msi` erzeugt werden.
- Starte `dist\FederCode-3.5.0.exe` kurz zur Verifikation (Fenstertitel `Neu - FederCode 3.5.0 by Sebastian Teschner`, legt `federcode_settings.json` neben der EXE an).
- Prüfe das MSI mit `wix msi validate dist\FederCode-3.5.0.msi` (falls verfügbar) und stelle sicher, dass `UpgradeCode="13cd64ab-d163-4b2e-9e90-1d30c3fb9293"` sowie die `Users`-Ordnerberechtigung in `INSTALLFOLDER` intakt sind.

## 4. Abschlussbericht
Erstelle am Ende einen kompakten Bericht mit:
- Testanzahl & Ergebnis (`unittest` + `smoke_test.py`)
- Ergebnis aller 7 Feature-Checks unter Windows 11
- Dateigrößen & Prüfstatus von `dist\FederCode-3.5.0.exe` und `dist\FederCode-3.5.0.msi`
- Eventuelle Funde oder Fehler (falls vorhanden, mit Datei & Zeile)
