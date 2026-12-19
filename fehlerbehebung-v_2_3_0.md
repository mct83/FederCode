# Fehlerbehebung FederCode 2.3.0 – Übergabe-Dokument

> Zweck: Vollständige Info für ein anderes KI-Modell (oder Menschen), um den
> Zustand nach dem Fehlerfix vom 12.12.2026 nachvollziehen zu können.
> Projekt: **FederCode**, Python-Editor (Windows + macOS), Python 3 + tkinter,
> **nur Standardbibliothek**, Version **2.3.0**.

---

## 1. Projekt-Kontext (Regeln, die gelten)

- Sprache der Antworten: **Deutsch**, kurz, Schritt für Schritt.
- Code-Regeln:
  1. Nur Standardbibliothek (tkinter, re, json, os, subprocess, ctypes …). Keine pip-Pakete im Editor.
  2. Jede Datei beginnt mit Kopfkommentar „Zweck" + „Schnittstelle"; Kopf bei Änderungen mitpflegen.
  3. Dateien bleiben unter ca. 300 Zeilen.
  4. Echte Umlaute in UI-Texten, Dateien in UTF-8.
  5. Nur das Modul ändern, das der Nutzer nennt; Abhängige Module nur über Kopfkommentare kennen; Änderungen an anderen Modulen ansagen.
  6. Antworten mit kompletter neuer Datei oder klar markierten Ersetzungen, nie „… Rest bleibt gleich".
  7. GUI-freie Logik in logik-Module + Test in `tests/`; danach `py smoke_test.py` muss „SMOKE-TEST OK" zeigen.
  8. Jede Änderung zählt die Version hoch (Fix: Patch 2.3.0→2.3.1, Feature: 2.3.0→2.4.0) an allen Stellen:
     `federcode_app/__init__.py`, `packaging/FederCode.spec`, `packaging/FederCode_mac.spec`,
     `packaging/version_info.txt` (5 Stellen), `packaging/FederCode.wxs` (Version + EXE-Name,
     **UpgradeCode `13cd64ab-d163-4b2e-9e90-1d30c3fb9293` NIE ändern**), `build_exe.bat`,
     `build_msi.bat`, `build_mac.sh`, `README.md`, `CHANGELOG.md`, `federcode_app/changelog_data.py`.
     `tests/test_version.py` und `tests/test_help.py` melden vergessene Stellen.
  9. Zwei Sprachen: UI-Texte deutsch im Code in `tr("…")` (Tabellen `N_("…")`) + englische
     Übersetzung in `federcode_app/i18n_en_ui.py` / `i18n_en_msgs.py` (Platzhalter `{name}` gleich lassen);
     neue Funktionen auch in `help_de.py` + `help_en.py`. `tests/test_i18n.py` prüft das.
- Test-Konventionen:
  - GUI-Tests brauchen Tastaturfokus: während der Tests nicht in andere Fenster klicken.
  - Tastendrücke in Tests immer über `self.press(widget, "<F7>")` aus `tests/gui_base.py`
    (erzwingt + prüft Fokus), **nie** rohes `event_generate` (Tk verwirft Events ohne Fokus still).
  - Tests nie schwächer stellen, nur damit sie laufen.
- Neu in 2.3.0 (nur zur Orientierung): Windows-Rechtschreibprüfung Deutsch/Englisch
  (`federcode_app/spell_*.py`, Statusleiste „ABC", F7) und Diktat per Mikrofon
  (`federcode_app/speech_*.py`, Statusleiste „Diktat", F9). Die EXE startet sich für den
  Selbsttest der Rechtschreibprüfung ggf. kurz selbst mit `--spell-selftest` – gewollt.
- Wichtig für `editor_widget.py`: Der Vermittler für Textänderungen ist ein **TCL-Programm** –
  nie wieder als Python-Befehl anfassen (sonst Absturz bei Strg+V in der EXE, siehe CHANGELOG 2.2.1).

---

## 2. Der Fehler

### Symptom
Beim Start der Tests (`py smoke_test.py`) schlug **genau ein Test** fehl:

```
FAIL: test_sapi_reader (tests.test_speech.TestSpeechInput.test_sapi_reader)
  File "D:\Programme\Strata\Workspace\FederCode Version 2\tests\test_speech.py",
        line 60, in test_sapi_reader
    self.assertEqual(events[:3], [("ready", ""), ("text", "Hallo Welt"), ("text", "Grüße")])
AssertionError: Lists differ:
  [('ready', ''), ('text', 'Hallo Welt'), ('text', 'Gr\ufffd\ufffde')]   <- Ist-Wert
  [('ready', ''), ('text', 'Hallo Welt'), ('text', 'Grüße')]             <- Soll-Wert
```

Alle übrigen 267 Tests grün, 3 skipped. `SMOKE-TEST FEHLGESCHLAGEN`, Exit-Code 1.

### Ursache (Kettenproblem aus zwei Kodierungen)
1. **Test-Harness:** `fake_recognizer()` in `tests/test_speech.py` erzeugt den Fake-Erkennungsprozess
   (Diktat-Subprozess) so:
   ```python
   return [sys.executable, "-c", code]   # code enthält u. a.: print('TEXT:Grüße', flush=True)
   ```
2. **Produktionscode:** `SapiDictation.start()` in `federcode_app/speech_input.py` (ca. Zeile 128–132)
   liest dessen stdout so:
   ```python
   self.proc = subprocess.Popen(self.command, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                encoding="utf-8", errors="replace", creationflags=flags)
   ```
   → Die **Leseseite deutet die Bytes als UTF-8**.
3. **Das Problem:** Wenn Python auf Windows stdout in eine **Röhre (Pipe)** schreibt (nicht Konsole),
   codiert `print()` mit der **Systems-Codepage** – hier **cp1252** (deutsche Windows-Maske).
   „ü" wird zu Byte `0xFC`, „ß" zu `0xDF`.
4. Beim Lesen erzeugt `errors="replace"` aus den ungültigen UTF-8-Folgen `0xFC`/`0xDF` jeweils ein
   `U+FFFD` (Ersatzzeichen) → aus „Grüße" wird „Gr\ufffd\ufffde".

### Warum der echte Programm-Pfad nie betroffen war
Das echte SAPI-Skript (`SAPI_TEMPLATE` in `speech_input.py`, ausgeführt via PowerShell) setzt selbst:
```powershell
[Console]::OutputEncoding = [Text.Encoding]::UTF8
```
Damit liefert der echte Erkennungsprozess zu 100 % UTF-8-Bytes, passend zur Leseseite.
Nur der **Test-Doppelgänger** (rohes `python -c` ohne Kodierungs-Garantie) fehlte diese Garantie.

---

## 3. Die behobene Änderung (einzige Code-Änderung)

Datei: **`tests/test_speech.py`**, Funktion `fake_recognizer` (Anfang der Datei, ca. Zeile 16).

**Vorher:**
```python
def fake_recognizer(*lines, stay=False):
    code = "import sys, time\n" + "".join(
        f"print({line!r}, flush=True)\n" for line in lines) + ("time.sleep(30)\n" if stay else "")
    return [sys.executable, "-c", code]
```

**Nachher:**
```python
def fake_recognizer(*lines, stay=False):
    code = "import sys, time\n" + "".join(
        f"print({line!r}, flush=True)\n" for line in lines) + ("time.sleep(30)\n" if stay else "")
    # -X utf8: der Echo-Prozess muss wie das echte PowerShell-Skript UTF-8 ausgeben,
    # sonst senden Umlaute auf Windows cp1252-Bytes und SapiDictation liest Müll.
    return [sys.executable, "-X", "utf8", "-c", code]
```

**Wirkung:** `-X utf8` aktiviert den UTF-8-Modus des Subprozesses; sein stdout wird immer als UTF-8
codiert – unabhängig von Systemsprache/Codepage. Damit liefert der Fake dieselbe Garantie wie das
echte PowerShell-Skript, und die unveränderte Leseseite `SapiDictation` (UTF-8) bekommt korrekte Bytes.

**Nicht geändert:** `federcode_app/speech_input.py` und alle Produktionsmodule.
**Keine Tests geschwächt** – die Erwartung „Grüße" bleibt exakt dieselbe.

### Bewusst verworfene Alternativen
- `encoding=locale.getpreferredencoding()` im Produktionscode → würde den **echten** PowerShell-Pfad
  brechen (der liefert UTF-8).
- `PYTHONIOENCODING=utf-8` per `env=`-Dict im `Popen` → funktioniert genauso gut, macht die
  Kommandoliste im Test-Harness aber umständlicher; `-X utf8` hält die Liste einfach.

---

## 4. Verifikation nach dem Fix

| Prüfung | Ergebnis |
|---|---|
| `py -3 -m unittest tests.test_speech -v` | 14 Tests OK (2 skipped) |
| `py smoke_test.py` | **„SMOKE-TEST OK"** – 268 Tests, 3 skipped, Exit-Code 0 |
| `py -3 -m PyInstaller --noconfirm --clean packaging\FederCode.spec` | Exit-Code 0 → `dist\FederCode-2.3.0.exe` (13 MB) |
| `wix build FederCode.wxs -arch x64 -ext WixToolset.UI.wixext -o ..\dist\FederCode-2.3.0.msi` | Exit-Code 0 → `dist\FederCode-2.3.0.msi` (13 MB) |

Versionsprüfung: Alle Packaging-Dateien konsistent auf **2.3.0**
(`federcode_app/__init__.py:16 VERSION = "2.3.0"`, `.wxs Version="2.3.0"` + EXE-Name, beide .bat-Dateien).

---

## 5. Nebenbefund (behoben, kein Testfehler)

Beim Bauen der 2.3.0-Artefakte war aufgefallen: `packaging\FederCode.wxs` und
`packaging\build_msi.bat` hatten ihren **Installations-Dialog** nicht mehr enthalten
(beim Überspielen/Regenerieren auf 2.3.0 verloren gegangen). Wiederhergestellt:

### `packaging\FederCode.wxs` (essenzielle Teile)
```xml
<Wix xmlns="http://wixtoolset.org/schemas/v4/wxs"
     xmlns:ui="http://wixtoolset.org/schemas/v4/wxs/ui">
  <Package Name="FederCode"
           Manufacturer="Sebastian Teschner"
           Version="2.3.0"
           UpgradeCode="13cd64ab-d163-4b2e-9e90-1d30c3fb9293"
           Language="1031"
           Scope="perMachine">

    <MajorUpgrade AllowSameVersionUpgrades="yes"
                  DowngradeErrorMessage="Eine neuere Version von FederCode ist bereits installiert." />
    <MediaTemplate EmbedCab="yes" />

    <Icon Id="FederCodeIcon.ico" SourceFile="..\icon.ico" />
    <Property Id="ARPPRODUCTICON" Value="FederCodeIcon.ico" />

    <ui:WixUI Id="WixUI_FeatureTree" />

    <!-- … FederCodeExe in INSTALLFOLDER, StartMenuShortcut, DesktopShortcut (jeweils
         RegistryValue HKCU als KeyPath) … -->

    <!-- Die drei Einträge erscheinen im Dialog als anwählbare Punkte.
         ConfigurableDirectory erlaubt das Ändern des Installationsordners. -->
    <Feature Id="Main" Title="FederCode" Level="1"
             ConfigurableDirectory="INSTALLFOLDER">
      <ComponentRef Id="FederCodeExe" />
    </Feature>
    <Feature Id="StartMenuFeature" Title="Startmenü-Verknüpfung" Level="1">
      <ComponentRef Id="StartMenuShortcut" />
    </Feature>
    <Feature Id="DesktopFeature" Title="Desktop-Verknüpfung" Level="1">
      <ComponentRef Id="DesktopShortcut" />
    </Feature>
  </Package>
</Wix>
```
Desktop-Verknüpfungs-Komponente (vor den `<Feature>`-Elementen):
```xml
<StandardDirectory Id="DesktopFolder">
  <Component Id="DesktopShortcut">
    <Shortcut Id="FederCodeDesktop" Name="FederCode"
              Target="[INSTALLFOLDER]FederCode.exe"
              WorkingDirectory="INSTALLFOLDER" Icon="FederCodeIcon.ico" />
    <RegistryValue Root="HKCU" Key="Software\Sebastian Teschner\FederCode"
                   Name="DesktopShortcut" Type="integer" Value="1" KeyPath="yes" />
  </Component>
</StandardDirectory>
```

### `packaging\build_msi.bat`
- Bau-Zeile jetzt:
  ```
  wix build FederCode.wxs -arch x64 -ext WixToolset.UI.wixext -o ..\dist\FederCode-2.3.0.msi
  ```
- Kopfkommentar enthält die einmalige Einrichtung:
  ```
  wix extension add -g WixToolset.UI.wixext/5.0.2
  ```

### Was der Installations-Dialog bietet (WixUI_FeatureTree)
1. Willkommensseite
2. Auswahlliste: „FederCode" (Hauptprogramm), „Startmenü-Verknüpfung", „Desktop-Verknüpfung"
   – je an-/abwählbar; Installationsordner über „Ändern" wählbar (Standard
   `C:\Program Files\FederCode\`)
3. Bestätigung, Fortschritt, Abschluss

---

## 6. Umgebung / Werkzeuge (für Reproduktion)

- Windows, deutsche Systemsprache (Anzeigecodepage **1252**) – dadurch trat der Bug auf.
- Python **3.14.6** (`py -3`), PyInstaller **6.22.3**.
- .NET SDK 8.0.428, **WiX Toolset v5.0.2** (`%USERPROFILE%\.dotnet\tools\wix.exe`).
  WiX v5 bewusst gewählt (v6/v7 haben „Open Source Maintenance Fee" für Firmen).
- UI-Erweiterung global installiert unter
  `C:\Users\<User>\.wix\extensions\WixToolset.UI.wixext\5.0.2\wixext5\WixToolset.UI.wixext.dll`
  (einmalig via `wix extension add -g WixToolset.UI.wixext/5.0.2`).
- **WiX-Version an die UI-Erweiterung koppeln:** extensions immer in derselben Major-Version wie `wix`.
- `UpgradeCode` `13cd64ab-d163-4b2e-9e90-1d30c3fb9293` **nie ändern** (Windows erkennt daran
  „das ist FederCode").
- `AllowSameVersionUpgrades="yes"` erlaubt Neubau mit gleicher Versionsnummer (ersetzt die alte Installation).
- `build_exe.bat` / `build_msi.bat` / `run_tests.bat` enthalten `pause` → in PowerShell nicht direkt
  aufrufen (blockiert); stattdessen die Kernbefehle direkt ausführen.

---

## 7. Bekannte Dead Ends (nicht erneut „fixen")

- **Tk-Tag-Rahmen ist nicht färbbar** (Tk 8.6, pixelgemessen): `borderwidth` + `relief="solid"` auf
  Text-Tags zeichnet immer **#000000**, unabhängig von Foreground. Nur `relief="raised"` ergibt
  Systemgrau. Dark-Mode-Sichtbarkeit der aktiven Zeile läuft daher über `active_bg`
  (`view_updates.py → apply_active_line_style()` / `line_frame.py`), gelöst in 2.2.0.
- **Fokus-Falle bei GUI-Tests:** rohes `event_generate` ohne Fokus → Tk verwirft Events →
  Fix ist der `press()`-Helfer aus `tests/gui_base.py`, kein Programmfehler.
- Altlast in `dist\`: ältere `FederCode-2.1.1.exe` / `FederCode-2.2.0.exe` kann der Nutzer löschen.

---

## 8. Offene Punkte nach diesem Stand

1. **Prüfliste Windows** (nur manuell machbar, noch ausstehend):
   - Rechtschreibprüfung: Statusleiste „ABC" / F7 – Deutsch/Englisch erkannt, Markierung bei Fehlern?
   - Diktat: „Diktat"-Knopf / F9 – Spracheingabe erscheint (Win+H-Panel bzw. SAPI-Modus über
     Extras → Diktat-Methode), gesprochener Text kommt an der Cursorposition an (v. a. Umlaute, Strg+V)?
2. Der MSI-Installations-Dialog wurde gebaut, aber **nicht durchgeklickt** – bitte einmal testen.
3. Mac-Build (`packaging/build_mac.sh`) in dieser Session nicht gebaut/geprüft.