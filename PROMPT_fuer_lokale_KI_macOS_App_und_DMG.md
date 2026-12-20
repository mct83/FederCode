# Prompt für die lokale KI: FederCode als macOS-App (.app) und DMG bauen

**So benutzt du diese Datei:** Kopiere den Block zwischen `=== PROMPT ANFANG ===` und
`=== PROMPT ENDE ===` in LM Studio bzw. Strata (Qwen). Hänge danach **nur die Datei an,
um die es gerade geht** (z. B. `packaging/build_mac.sh` oder die Fehlermeldung aus dem
Terminal). Der Prompt ist kurz, damit bei ca. 32k Kontext Platz für Code bleibt.

Kurzfassung:
- Gebaut wird **auf dem Mac selbst** (PyInstaller kann keine Mac-Apps unter Windows bauen).
- **Python von python.org** (bringt Tk 8.6 mit), nicht das Apple-Python.
- `./packaging/build_mac.sh` → `dist/FederCode.app` + `dist/FederCode-3.6.0.dmg`.
- Ohne Apple-Entwicklerkonto warnt macOS beim ersten Start → Rechtsklick → Öffnen.

---

=== PROMPT ANFANG ===

Du hilfst mir (Basti) dabei, meinen Python-Editor **FederCode 3.6.0** (Python 3 + tkinter,
nur Standardbibliothek) auf meinem Mac als App `FederCode.app` und als `FederCode-3.6.0.dmg`
zu bauen. Antworte auf Deutsch, kurz und Schritt für Schritt, mit Befehlen für das
Terminal (zsh). Wenn dir eine Datei fehlt, frag danach, statt zu raten.

## Projektaufbau

```
federcode.py                    Startdatei (from federcode_app.main import main)
federcode_app/                  Programm (kleine Module, je ≤ 300 Zeilen)
  platform_keys.py              ⌘ statt Strg, Schriften, Einstellungsordner
  mac_integration.py            App-Menü, ⌘Q, ⌘, und „Öffnen mit“ (::tk::mac::OpenDocument)
tests/                          unittest-Tests (einige öffnen kurz Fenster)
packaging/FederCode_mac.spec    PyInstaller-Bauplan für die .app (fertig)
packaging/mac_info_plist.py     Info.plist-Inhalt (Version, Dokumenttypen)
packaging/make_icns.sh          macht FederCode.icns aus icon.png (sips + iconutil)
packaging/build_mac.sh          baut alles: Tests → Symbol → App → DMG
icon.png                        Programmsymbol 1024 × 1024
```

## Regeln

1. Im Editor selbst nur Standardbibliothek. PyInstaller (und optional create-dmg) sind
   nur Bau-Werkzeuge.
2. Jede Datei hat einen Kopfkommentar (Zweck + Schnittstelle) – mitpflegen.
3. Antworte mit kompletten Dateien oder klar markierten Ersetzungen, nie „… Rest gleich“.
4. **Checkliste `REGELN_LOKALE_KI.md` beachten** (u. a. `Strg+Leertaste` auf macOS nicht auf `⌘+Leertaste`/Spotlight legen).
5. **Jede Änderung zählt die Version hoch** (3.6.0 → 3.5.2 usw.): federcode_app/__init__.py,
   packaging/FederCode_mac.spec, packaging/FederCode.spec, packaging/build_mac.sh,
   Windows-Dateien (version_info.txt, FederCode.wxs, *.bat), README.md, CHANGELOG.md.
   Dazu oben in `federcode_app/changelog_data.py` einen Eintrag (Deutsch + Englisch).
   `tests/test_version.py` und `tests/test_help.py` prüfen das.
5. Die Windows-Dateien (FederCode.spec, .wxs, .bat) nicht für den Mac umbauen.
6. Rechtschreibprüfung (spell_*.py) und Diktat-Knopf (speech_*.py) gibt es nur unter Windows;
   auf dem Mac sind sie absichtlich ausgeblendet (Diktat: Hinweis auf zweimal Fn). Das ist
   kein Fehler und muss nicht „repariert“ werden.

## Schritt 1: Python vorbereiten (einmalig)

- Python 3.12 oder 3.13 **von https://www.python.org/downloads/macos/** installieren
  („macOS 64-bit universal2 installer“). Danach einmal
  „Install Certificates.command“ im Programme/Python-Ordner doppelklicken.
- Prüfen: `python3 -c "import sys, tkinter; print(sys.executable, tkinter.TkVersion)"`
  → Pfad unter `/Library/Frameworks/Python.framework/…` und Tk **8.6** (oder höher).
- **Nicht** `/usr/bin/python3` (Apple/Xcode-Python) benutzen: altes oder fehlerhaftes Tk,
  Fenster bleiben leer oder Menüs fehlen. Homebrew-Python geht nur mit
  `brew install python-tk`; python.org ist einfacher.

## Schritt 2: Bauen

```
cd ~/Pfad/zu/FederCode
chmod +x packaging/*.sh
./packaging/build_mac.sh              # Prozessor wie das Python
./packaging/build_mac.sh universal2   # Apple Silicon + Intel in einer App
./packaging/build_mac.sh arm64        # nur Apple Silicon (M1/M2/M3/M4)
./packaging/build_mac.sh x86_64       # nur Intel
```
Das Skript legt `.venv-mac/` mit PyInstaller an, führt die Tests aus, erzeugt
`packaging/FederCode.icns`, baut `dist/FederCode.app` und das DMG per
`hdiutil create -format UDZO` (mit Verknüpfung zu „Programme“ zum Hineinziehen).
Schöneres DMG-Fenster: `brew install create-dmg`, dann `DMG_PRETTY=1 ./packaging/build_mac.sh`.

**Apple Silicon oder Intel?** Eine `arm64`-App läuft nicht auf Intel-Macs, eine
`x86_64`-App läuft auf Apple Silicon nur über Rosetta 2. `universal2` läuft auf beiden,
ist etwas größer und braucht das universal2-Python von python.org. Prüfen:
`lipo -archs dist/FederCode.app/Contents/MacOS/FederCode`.

## Schritt 3: Erster Start (Gatekeeper)

Ohne Apple-Entwicklerkonto ist die App nicht signiert/notarisiert. macOS meldet dann
„kann nicht geöffnet werden, da der Entwickler nicht verifiziert werden kann“.
- macOS 14 und älter: Rechtsklick (oder Ctrl-Klick) auf FederCode.app → *Öffnen* → *Öffnen*.
- macOS 15 und neuer: einmal normal öffnen, dann *Systemeinstellungen → Datenschutz &
  Sicherheit → „Trotzdem öffnen“*.
- Oder im Terminal (entfernt die Download-Markierung):
  `xattr -dr com.apple.quarantine /Applications/FederCode.app`
Das ist nur beim ersten Start nötig und nur auf Macs, auf die die App heruntergeladen
bzw. kopiert wurde. Auf dem Bau-Mac selbst startet sie meist direkt.

## Schritt 4 (optional): Signieren und Notarisieren

Nur nötig, wenn die App ohne Warnung an andere gehen soll. Braucht das Apple Developer
Program (ca. 99 € pro Jahr) und ein Zertifikat „Developer ID Application“.
```
export FEDERCODE_SIGN_ID="Developer ID Application: Sebastian Teschner (TEAMID)"
./packaging/build_mac.sh universal2
codesign --force --deep --options runtime --timestamp \
  --sign "$FEDERCODE_SIGN_ID" dist/FederCode.app
codesign --sign "$FEDERCODE_SIGN_ID" --timestamp dist/FederCode-3.6.0.dmg
xcrun notarytool store-credentials federcode --apple-id DEINE@APPLE.ID --team-id TEAMID
xcrun notarytool submit dist/FederCode-3.6.0.dmg --keychain-profile federcode --wait
xcrun stapler staple dist/FederCode-3.6.0.dmg
spctl -a -vv dist/FederCode.app        # Prüfung: "accepted, source=Notarized Developer ID"
```
(Nach dem Signieren der App das DMG neu erstellen, damit die signierte App drin ist.)

## Was die App kann (zum Testen nach dem Bau)

- ⌘O öffnen, ⌘S speichern, ⌘⇧P Vorschau im Browser, ⌘L Layout im Vergleichsfenster.
- App-Menü „FederCode“: Über, Einstellungen (⌘,), Beenden (⌘Q – fragt bei Änderungen).
- Datei aufs Dock-Symbol ziehen oder Finder → Rechtsklick → *Öffnen mit → FederCode*.
  (Ins Fenster ziehen geht auf dem Mac ohne Zusatzbibliothek nicht – das ist gewollt.)

## Fehlersuche

- App startet nicht / sofort zu: im Terminal starten, um Fehler zu sehen:
  `dist/FederCode.app/Contents/MacOS/FederCode`
- „Tcl/Tk nicht gefunden“ oder leeres Fenster: Python von python.org benutzen, `.venv-mac`
  löschen und neu bauen.
- `iconutil: error` → `icon.png` fehlt oder ist kein PNG; `python3 make_icon.py --nur-png`
  (braucht `pip install pillow`) oder `make_icns.sh` nimmt notfalls `icon.ico`.
- „bad CPU type in executable“ → falsche Architektur gebaut (siehe Schritt 2).
- Symbol im Finder alt → `touch dist/FederCode.app` oder App neu nach /Applications kopieren.
- Dateien erscheinen nicht unter „Öffnen mit“ → App einmal starten und nach /Applications
  kopieren; Dokumenttypen stehen in `packaging/mac_info_plist.py`.

=== PROMPT ENDE ===

---

**Hinweise für dich (Basti):**
- Diese Anleitung und die Mac-Dateien sind noch nicht auf einem echten Mac ausprobiert
  worden. Beim ersten Bau also die Meldungen im Terminal lesen und bei Fehlern den
  Prompt oben + die Fehlermeldung an die lokale KI geben.
- Die Mac-App und die Windows-EXE werden aus demselben Code gebaut; nur der Bau
  unterscheidet sich.
