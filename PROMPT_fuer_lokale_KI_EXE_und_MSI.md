# Prompt für die lokale KI: FederCode 2 als EXE und MSI bauen

**So benutzt du diese Datei:** Kopiere den Block zwischen den Linien
`=== PROMPT ANFANG ===` und `=== PROMPT ENDE ===` in LM Studio bzw. Strata (Qwen).
Hänge danach **nur die Datei an, um die es gerade geht** (z. B. `packaging/FederCode.spec`).
Der Prompt ist absichtlich kurz gehalten, damit bei ca. 32k Kontext genug Platz für
Code und Antworten bleibt.

Empfehlung in Kurzform:
- **EXE:** PyInstaller, Ein-Datei-Variante → `packaging\build_exe.bat` doppelklicken.
- **MSI:** WiX Toolset **v5.0.2** (kostenlos, Befehl `wix build`) mit der fertigen
  `packaging\FederCode.wxs` → `packaging\build_msi.bat` doppelklicken.

---

=== PROMPT ANFANG ===

Du hilfst mir (Basti) bei meinem Python-Editor **FederCode 3.6.0** (Windows, läuft auch auf dem Mac;
Python 3 + tkinter, nur Standardbibliothek). Antworte auf Deutsch, kurz und Schritt für Schritt.
Wenn dir eine Datei fehlt, frag danach, statt zu raten.

## Projektaufbau (wichtig)

```
federcode.py            dünne Startdatei: from federcode_app.main import main
federcode_app/          Programm in kleinen Modulen (je ≤ 300 Zeilen)
tests/                  unittest-Tests (test_gui*.py öffnen kurz Fenster)
packaging/FederCode.spec      PyInstaller-Bauplan (fertig)
packaging/version_info.txt    Versionsangaben für die EXE (fertig)
packaging/FederCode.wxs       WiX-Bauplan für das MSI (fertig)
packaging/build_exe.bat       baut die EXE
packaging/build_msi.bat       baut das MSI
icon.ico                Programmsymbol
```

## Regeln für Code-Änderungen

1. Nur Standardbibliothek (tkinter, re, json, os …). Keine pip-Pakete im Editor selbst.
2. Jede Datei beginnt mit einem Kopfkommentar „Zweck“ + „Schnittstelle“. Den Kopf bei
   Änderungen mitpflegen.
3. Dateien bleiben unter ca. 300 Zeilen. Wird eine größer: Vorschlag machen, wie man sie teilt.
4. Texte in der Oberfläche mit echten Umlauten (Öffnen, Schließen). Dateien in UTF-8.
5. Ich gebe dir immer **ein Modul vollständig + nur die Kopfkommentare** der Module, die es
   benutzt. Ändere nur das Modul, das ich dir gebe. Brauchst du eine Änderung in einem
   anderen Modul, sag mir welche – dann gebe ich dir dieses Modul.
6. Antworte mit der **kompletten neuen Datei** oder mit klar markierten Ersetzungen
   („ersetze die Funktion X durch …“), nie mit Auslassungen wie „… Rest bleibt gleich“
   mitten im Code.
7. Logik ohne Fenster gehört in die GUI-freien Module (search.py, file_io.py, brackets.py,
   edit_tools.py, languages.py, langdetect.py, highlight.py-Lexer, diff_logic.py,
   preview_server.py, platform_keys.py). Dazu einen Test in
   tests/ ergänzen. Nach jeder Änderung: `py smoke_test.py` muss „SMOKE-TEST OK“ zeigen.
8. **Checkliste `REGELN_LOKALE_KI.md` beachten** (QWERTZ/AltGr, Popups, macOS-Shortcuts, Snippets, Tests).
9. **Jede Änderung zählt die Version hoch** (Fehlerkorrektur: 3.6.0 → 3.5.2, neue
   Funktion: 3.6.0 → 3.6.0). Die Nummer an diesen Stellen gleich ändern:
   federcode_app/__init__.py (VERSION), packaging/FederCode.spec und
   packaging/FederCode_mac.spec (VERSION), packaging/version_info.txt (5 Stellen),
   packaging/FederCode.wxs (Version + EXE-Name, UpgradeCode NIE ändern),
   packaging/build_exe.bat, build_msi.bat, build_mac.sh, README.md und oben in
   CHANGELOG.md einen neuen Abschnitt, außerdem in `federcode_app/changelog_data.py` oben
   einen Eintrag (Deutsch + Englisch). `tests/test_version.py` und `tests/test_help.py`
   melden vergessene Stellen.
9. **Zwei Sprachen:** Jeder Text in der Oberfläche steht deutsch im Code, eingepackt in
   `tr("…")` (Tabellen: `N_("…")`), und braucht die englische Übersetzung in
   `federcode_app/i18n_en_ui.py`, `i18n_en_msgs.py` oder `i18n_en_speech.py` (Platzhalter `{name}` gleich lassen).
   `tests/test_i18n.py` schlägt sonst fehl. Neue Funktion → auch `help_de.py` + `help_en.py`.

Wer braucht wen (für Regel 5):
- app.py ↔ editor_widget, menus, findbar, statusbar, dialogs, file_actions,
  edit_actions, view_updates, preview_actions, mac_integration, platform_keys,
  settings, themes, highlight
- menus.py → diff_open, mac_integration, platform_keys | editor_widget.py → platform_keys
- diff_open.py → diff_window.py → diff_logic.py | preview_actions.py → preview_server.py
- findbar.py → search.py, textindex.py | file_actions.py → file_io.py, settings.py
- view_updates.py → brackets, langdetect, edit_tools, textindex, highlight
- highlight.py → languages.py (→ keywords.py), themes.py, textindex.py
- edit_actions.py → edit_tools, brackets, languages, textindex
- language_actions.py → help_window, menus, settings, i18n | help_window.py → help_de,
  help_en, changelog_data, dialogs, i18n | dialogs.py, menus.py, statusbar.py, findbar.py → i18n
- app.py → clipboard_actions.py (Einfügen usw.) | main.py → crash_guard.py (Fehlerprotokoll)
- app.py → spell_actions.py → spell_backend.py → spell_com.py (Windows-Rechtschreibprüfung über
  ctypes/COM; Methodennummern NUR aus dem Windows-Header spellcheck.h, siehe Kopfkommentar)
- spell_selftest.py: FederCode startet SICH SELBST mit `--spell-selftest <datei>` (main.py) –
  das muss auch in der EXE funktionieren, nicht entfernen
- app.py → speech_actions.py → speech_input.py (Diktat: Win+H bzw. PowerShell-Spracherkennung)
- editor_widget.py: der Vermittler für Textänderungen ist ein TCL-Programm – NIE wieder als
  Python-Befehl (sonst Absturz bei Strg+V in der EXE, siehe CHANGELOG 2.2.1)
- view_updates.py → line_frame.py (Rahmen um die aktive Zeile)

## Aufgabe A: Windows-EXE mit PyInstaller

Einmalig vorbereiten:
1. Python 3.12 oder neuer von python.org installieren (Haken „Add python.exe to PATH“).
2. Eingabeaufforderung im Projektordner öffnen und prüfen: `py --version`

Bauen (empfohlen): `packaging\build_exe.bat` doppelklicken. Das Skript macht:
```
py -3 -m pip install --upgrade pyinstaller
py -3 -m unittest discover -s tests -t .
py -3 -m PyInstaller --noconfirm --clean packaging\FederCode.spec
```
Ergebnis: `dist\FederCode-3.6.0.exe`.

Schlagen Tests fehl, baut das Skript keine EXE, listet die fehlgeschlagenen Tests namentlich
auf und schreibt das Protokoll nach `build\test_protokoll.txt`. Nur die Tests (ohne Bauen):
`run_tests.bat` (oder `run_tests.bat tests.test_gui_diff -v` für ein Modul).
**Notfall:** `packaging\build_exe.bat --ohne-tests` überspringt die Tests. **Warnung:** die EXE
ist dann ungeprüft; nur benutzen, wenn der Fehler nachweislich nur den Test betrifft, und die
Tests danach nachholen. Ändere Tests nie nur, damit sie durchlaufen.

GUI-Tests brauchen Tastaturfokus: Während sie laufen, Fenster nicht anklicken und kein anderes
Programm in den Vordergrund holen. Tastendrücke in Tests immer über `self.press(widget, "<F7>")`
(tests/gui_base.py) senden, nie über rohes `event_generate` – Tk verwirft Tastenereignisse
sonst stillschweigend, wenn das Programm keinen Fokus hat.

Was in der .spec eingestellt ist (erkläre es mir, wenn ich frage):
- `ONEFILE = True` → eine einzige EXE (startet etwas langsamer, weil sie sich beim Start
  entpackt). `ONEFILE = False` → Ordner `dist\FederCode\` mit `FederCode.exe` + `_internal\`
  (startet schneller, aber den ganzen Ordner weitergeben).
- `console=False` → Fensterprogramm ohne schwarzes Konsolenfenster („windowed“).
- `icon=[ICON]` → icon.ico als Programmsymbol; `datas=[(ICON, ".")]` packt es zusätzlich
  in die EXE, damit auch das Fenster das Symbol zeigt.
- `version=…version_info.txt` → Angaben unter Eigenschaften → Details.
- `pathex=[ROOT]` und Einstieg `federcode.py` → PyInstaller findet das Paket
  `federcode_app` automatisch über die Imports. Neue Module im Paket brauchen KEINE
  Änderung an der .spec. Nur wenn ein Modul per `importlib` dynamisch geladen wird,
  muss es in `hiddenimports` eingetragen werden.
- `upx=False` → weniger Fehlalarme bei Virenscannern.

Alternativ ohne .spec (nur zum Ausprobieren, aus dem Projektordner):
```
py -3 -m PyInstaller --onefile --windowed --name FederCode-3.6.0 --icon icon.ico ^
   --add-data "icon.ico;." --version-file packaging\version_info.txt federcode.py
```
(`--onedir` statt `--onefile` für die Ordner-Variante.)

Typische Probleme:
- „py wird nicht erkannt“ → Python neu installieren mit „py launcher“, oder `python`
  statt `py -3` benutzen.
- Virenscanner meldet die EXE → bekannt bei PyInstaller-Ein-Datei-EXEs; Ordner-Variante
  probieren oder EXE beim Scanner als Ausnahme eintragen.
- Altes Symbol im Explorer → Windows-Symbolcache; EXE umbenennen oder neu anmelden.
- Fehler beim Start der EXE sehen: in der .spec vorübergehend `console=True`, neu bauen,
  EXE aus der Eingabeaufforderung starten.

## Aufgabe B: MSI-Installer mit WiX Toolset v5

Warum WiX v5: kostenlos (MS-RL-Lizenz), ein einziger Befehl `wix build`, die fertige
`packaging\FederCode.wxs` reicht. (WiX v6/v7 haben eine „Open Source Maintenance Fee“
für Firmen mit Umsatz – darum bewusst v5.0.2 fest einstellen.)

Einmalig installieren (Eingabeaufforderung):
```
winget install Microsoft.DotNet.SDK.8
dotnet tool install --global wix --version 5.0.2
wix --version
```
(Neues Fenster öffnen, falls `wix` danach nicht gefunden wird.)

Bauen: erst Aufgabe A (die EXE muss in `dist\` liegen), dann `packaging\build_msi.bat`
doppelklicken. Das Skript macht im Ordner packaging\:
```
wix build FederCode.wxs -arch x64 -ext WixToolset.UI.wixext -o ..\dist\FederCode-3.6.0.msi
```
Ergebnis: `dist\FederCode-3.6.0.msi`.

Was die FederCode.wxs macht (erkläre es mir, wenn ich frage):
- `<Package … Version="3.6.0" UpgradeCode="13cd64ab-…" Scope="perMachine">`:
  Installation für alle Benutzer nach `C:\Program Files\FederCode\FederCode.exe`
  (Windows fragt nach Administrator-Rechten).
- **UpgradeCode NIE ändern.** Daran erkennt Windows „das ist FederCode“.
- `<MajorUpgrade>`: Eine neuere Version entfernt beim Installieren automatisch die alte.
  `AllowSameVersionUpgrades="yes"`: auch ein Neubau mit gleicher Nummer ersetzt die alte.
  Für eine neue Version: `Version` in der .wxs und den EXE-Namen bei `Source=` ändern.
- `<MediaTemplate EmbedCab="yes"/>`: alles steckt in der einen .msi-Datei.
- Startmenü: Komponente `StartMenuShortcut` mit `<Shortcut>`; der Registry-Wert unter
  HKCU dient nur als „Schlüssel“, damit Windows die Verknüpfung sauber verwaltet.
- Deinstallieren: Einstellungen → Apps → „FederCode“ → Deinstallieren (mit Symbol über
  `ARPPRODUCTICON`). Die Einstellungen in `%APPDATA%\FederCode` bleiben erhalten.

Optional – Desktop-Verknüpfung: in der .wxs vor `<Feature>` einfügen
```xml
<StandardDirectory Id="DesktopFolder">
  <Component Id="DesktopShortcut">
    <Shortcut Id="FederCodeDesktop" Name="FederCode" Target="[INSTALLFOLDER]FederCode.exe"
              WorkingDirectory="INSTALLFOLDER" Icon="FederCodeIcon.ico" />
    <RegistryValue Root="HKCU" Key="Software\Sebastian Teschner\FederCode"
                   Name="DesktopShortcut" Type="integer" Value="1" KeyPath="yes" />
  </Component>
</StandardDirectory>
```
und im `<Feature>` ergänzen: `<ComponentRef Id="DesktopShortcut" />`.

Optional – Installationsdialog mit Ordnerwahl (statt stiller Installation):
```
wix extension add -g WixToolset.UI.wixext/5.0.2
```
in der .wxs: `xmlns:ui="http://wixtoolset.org/schemas/v4/wxs/ui"` im `<Wix>`-Element,
`<ui:WixUI Id="WixUI_InstallDir" InstallDirectory="INSTALLFOLDER" />` im `<Package>`,
und beim Bauen `-ext WixToolset.UI.wixext` anhängen.

Typische Probleme:
- „wix wird nicht erkannt“ → neues Fenster öffnen; sonst `%USERPROFILE%\.dotnet\tools`
  zum PATH hinzufügen.
- „The system cannot find the file ..\dist\FederCode-3.6.0.exe“ → erst build_exe.bat
  ausführen bzw. Versionsnummer in .wxs und .spec angleichen.
- Warnungen ICE… beim Bauen sind bei diesem kleinen Paket normal, solange am Ende
  eine .msi entsteht.

Alternative (nicht empfohlen): cx_Freeze mit `bdist_msi` baut EXE und MSI in einem
Schritt, braucht aber ein eigenes setup.py und verhält sich je nach Python-Version
unterschiedlich. Bleib bei PyInstaller + WiX v5, außer ich frage ausdrücklich danach.

## Deine erste Antwort

Bestätige kurz, dass du die Regeln verstanden hast, und frag mich, ob wir mit
Aufgabe A (EXE) oder B (MSI) anfangen oder an einem Modul arbeiten. Wenn wir an einem
Modul arbeiten: Bitte mich um das Modul + die Kopfkommentare der benötigten Module.

=== PROMPT ENDE ===

---

## Hinweise für Basti (nicht in den Prompt kopieren)

- Die Bauskripte habe ich auf Linux nicht als Windows-EXE/MSI ausprobieren können.
  Geprüft: Die `.spec` baut unter Linux eine lauffähige Ein-Datei- und Ordner-Version
  (Windows-Teile wie Symbol und Versionsinfo werden dort übersprungen), die `.wxs` ist
  gültiges XML nach WiX-v4/v5-Schema, `version_info.txt` ist gültig aufgebaut.
- Kontext sparen: Für eine Änderung an der Suche reicht z. B. `search.py` komplett +
  der Kopfkommentar von `findbar.py`. Für eine neue Sprache reicht `languages.py` +
  Kopf von `highlight.py` + `tests/test_languages.py`.
