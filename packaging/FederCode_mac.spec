# -*- mode: python ; coding: utf-8 -*-
# PyInstaller-Bauplan für FederCode 3.3.0 als macOS-App (FederCode.app)
#
# NUR AUF DEM MAC bauen (PyInstaller kann keine Mac-Apps auf Windows/Linux bauen).
# Am einfachsten:  ./packaging/build_mac.sh
# Oder von Hand (aus dem Projektordner):
#     ./packaging/make_icns.sh                       # einmalig: FederCode.icns
#     pyinstaller --noconfirm --clean packaging/FederCode_mac.spec
# Ergebnis: dist/FederCode.app
#
# Prozessor (Umgebungsvariable FEDERCODE_ARCH, leer = wie das benutzte Python):
#     arm64      – Apple Silicon (M1, M2, M3 …)
#     x86_64     – Intel-Macs
#     universal2 – beides in einer App (braucht das „universal2“-Python von python.org)
# Signieren (optional): FEDERCODE_SIGN_ID="Developer ID Application: Name (TEAMID)"

import os
import sys

VERSION = "3.3.0"

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))   # Projektordner
sys.path.insert(0, SPECPATH)
from mac_info_plist import info_plist  # noqa: E402

ICNS = os.path.join(SPECPATH, "FederCode.icns")         # von make_icns.sh erzeugt
TARGET_ARCH = os.environ.get("FEDERCODE_ARCH") or None
SIGN_ID = os.environ.get("FEDERCODE_SIGN_ID") or None

a = Analysis(
    [os.path.join(ROOT, "federcode.py")],
    pathex=[ROOT],
    binaries=[],
    datas=[(os.path.join(ROOT, "icon.ico"), ".")],
    hiddenimports=["federcode_app.i18n_en", "federcode_app.i18n_en_ui", "federcode_app.i18n_en_msgs",
                   "federcode_app.help_window", "federcode_app.help_de", "federcode_app.help_en",
                   "federcode_app.changelog_data", "federcode_app.i18n_en_speech",
                   "federcode_app.spell_com", "federcode_app.i18n_en_v3", "federcode_app.help_v3_de", "federcode_app.help_v3_en", "federcode_app.spell_selftest"],   # werden teils erst zur Laufzeit geladen
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["unittest", "pydoc", "test", "tests"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="FederCode",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,     # Dateien aus Finder/Dock kommen über Tk (::tk::mac::OpenDocument)
    target_arch=TARGET_ARCH,
    codesign_identity=SIGN_ID,
    entitlements_file=None,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="FederCode")

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="FederCode.app",
        icon=ICNS if os.path.isfile(ICNS) else None,
        bundle_identifier="de.teschner.federcode",
        version=VERSION,
        info_plist=info_plist(VERSION),
    )
else:
    print("Hinweis: Kein macOS – FederCode.app wird nur auf dem Mac erzeugt "
          "(hier entstand nur der Ordner dist/FederCode).")
