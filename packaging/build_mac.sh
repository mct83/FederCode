#!/bin/bash
# ------------------------------------------------------------------
#  build_mac.sh – baut FederCode.app und ein DMG zum Weitergeben.
#  NUR auf dem Mac ausführen, im Terminal:
#      chmod +x packaging/*.sh        (einmalig)
#      ./packaging/build_mac.sh                 # Prozessor wie das Python
#      ./packaging/build_mac.sh universal2      # Apple Silicon + Intel
#      ./packaging/build_mac.sh arm64           # nur Apple Silicon
#  Voraussetzung: Python 3.10+ von python.org (bringt Tk 8.6 mit) –
#  NICHT das Apple-Python /usr/bin/python3.
#  Ergebnis: dist/FederCode.app und dist/FederCode-3.5.0.dmg
#  Schöneres DMG (Fenster mit Pfeil): brew install create-dmg, dann
#      DMG_PRETTY=1 ./packaging/build_mac.sh
# ------------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="3.5.0"
ARCH="${1:-}"
PY="${PYTHON:-python3}"

[ "$(uname)" = "Darwin" ] || { echo "Dieses Skript läuft nur auf macOS."; exit 1; }
if [ "$(command -v "$PY")" = "/usr/bin/python3" ]; then
  echo "WARNUNG: /usr/bin/python3 ist das Apple-Python (altes Tk). Bitte Python von"
  echo "python.org installieren oder PYTHON=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 setzen."
fi
"$PY" - <<'PYCHECK'
import sys, tkinter
print(f"Python {sys.version.split()[0]}, Tk {tkinter.TkVersion}")
if tkinter.TkVersion < 8.6:
    sys.exit("Tk ist zu alt (mindestens 8.6 nötig) – bitte Python von python.org nehmen.")
PYCHECK

echo "[1/5] Bau-Umgebung (.venv-mac) mit PyInstaller …"
[ -d .venv-mac ] || "$PY" -m venv .venv-mac
.venv-mac/bin/python -m pip install --upgrade pip pyinstaller >/dev/null

echo "[2/5] Tests …"
.venv-mac/bin/python -m unittest discover -s tests -t .

echo "[3/5] App-Symbol …"
./packaging/make_icns.sh

echo "[4/5] FederCode.app bauen …"
FEDERCODE_ARCH="$ARCH" .venv-mac/bin/python -m PyInstaller --noconfirm --clean packaging/FederCode_mac.spec

echo "[5/5] DMG erstellen …"
DMG="dist/FederCode-$VERSION.dmg"
rm -f "$DMG"
if [ "${DMG_PRETTY:-0}" = "1" ] && command -v create-dmg >/dev/null; then
  create-dmg --volname "FederCode $VERSION" --window-size 540 320 --icon-size 100 \
    --icon "FederCode.app" 140 150 --app-drop-link 400 150 "$DMG" dist/FederCode.app
else
  STAGE="dist/dmg-inhalt"
  rm -rf "$STAGE" && mkdir -p "$STAGE"
  cp -R dist/FederCode.app "$STAGE/"
  ln -s /Applications "$STAGE/Programme"
  hdiutil create -volname "FederCode $VERSION" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
  rm -rf "$STAGE"
fi
echo
echo "Fertig: dist/FederCode.app und $DMG"
echo "Erster Start ohne Apple-Entwicklerkonto: Rechtsklick auf FederCode.app → Öffnen."
