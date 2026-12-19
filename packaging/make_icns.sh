#!/bin/bash
# ------------------------------------------------------------------
#  make_icns.sh – erzeugt packaging/FederCode.icns (App-Symbol für macOS).
#  Nur auf dem Mac (benutzt die Mac-Werkzeuge sips und iconutil).
#  Quelle: icon.png (1024 px) im Projektordner. Fehlt sie, wird sie mit
#  make_icon.py erzeugt (braucht Pillow) oder notfalls aus icon.ico gewonnen.
# ------------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")/.."

SRC="icon.png"
if [ ! -f "$SRC" ]; then
  if python3 -c "import PIL" 2>/dev/null; then
    python3 make_icon.py --nur-png
  else
    echo "icon.png fehlt – nehme icon.ico (nur 256 px, etwas unscharf)."
    sips -s format png icon.ico --out "$SRC" >/dev/null
  fi
fi

SET="packaging/FederCode.iconset"
rm -rf "$SET"
mkdir "$SET"
for s in 16 32 128 256 512; do
  sips -z "$s" "$s" "$SRC" --out "$SET/icon_${s}x${s}.png" >/dev/null
  d=$((s * 2))
  sips -z "$d" "$d" "$SRC" --out "$SET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$SET" -o packaging/FederCode.icns
rm -rf "$SET"
echo "Fertig: packaging/FederCode.icns"
