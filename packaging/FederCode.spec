# -*- mode: python ; coding: utf-8 -*-
# PyInstaller-Bauplan für FederCode 3.6.0
#
# Aufruf (aus dem Projektordner, also eine Ebene über packaging\):
#     pyinstaller --noconfirm --clean packaging\FederCode.spec
# Ergebnis:
#     ONEFILE = True  -> dist\FederCode-3.6.0.exe        (eine einzige Datei)
#     ONEFILE = False -> dist\FederCode\FederCode.exe    (Ordner, startet schneller)
# Für das MSI (packaging\FederCode.wxs) wird die Ein-Datei-Variante benutzt.

import os

ONEFILE = True
VERSION = "3.6.0"

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))   # Projektordner
ICON = os.path.join(ROOT, "icon.ico")

a = Analysis(
    [os.path.join(ROOT, "federcode.py")],               # dünne Startdatei
    pathex=[ROOT],                                       # damit federcode_app\ gefunden wird
    binaries=[],
    datas=[(ICON, ".")],                                 # Fenstersymbol in die EXE packen
    hiddenimports=["federcode_app.i18n_en", "federcode_app.i18n_en_ui", "federcode_app.i18n_en_msgs",
                   "federcode_app.help_window", "federcode_app.help_de", "federcode_app.help_en",
                   "federcode_app.changelog_data", "federcode_app.i18n_en_speech",
                   "federcode_app.spell_com", "federcode_app.i18n_en_v3", "federcode_app.help_v3_de", "federcode_app.help_v3_en", "federcode_app.spell_selftest", "federcode_app.i18n_en_v33", "federcode_app.i18n_en_v34", "federcode_app.i18n_en_v35", "federcode_app.help_v33_de", "federcode_app.help_v33_en", "federcode_app.help_v34_de", "federcode_app.help_v34_en", "federcode_app.help_v35_de", "federcode_app.help_v35_en", "federcode_app.settings_tab_v35", "federcode_app.secret_store", "federcode_app.key_migration", "federcode_app.config_store"],   # werden teils erst zur Laufzeit geladen
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["unittest", "pydoc", "test", "tests"],    # Tests gehören nicht in die EXE
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe_options = dict(
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,              # UPX aus: weniger Fehlalarme bei Virenscannern
    console=False,          # Fensterprogramm, keine schwarze Konsole
    disable_windowed_traceback=False,
    icon=[ICON],
    version=os.path.join(SPECPATH, "version_info.txt"),
)

if ONEFILE:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [],
              name=f"FederCode-{VERSION}", runtime_tmpdir=None, **exe_options)
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="FederCode", **exe_options)
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="FederCode")
