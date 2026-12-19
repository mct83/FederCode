# -*- coding: utf-8 -*-
"""Bau-Dateien in packaging/ prüfen (ohne wirklich zu bauen)."""
import ast
import os
import plistlib
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "packaging")
sys.path.insert(0, PKG)

from mac_info_plist import DOC_EXTENSIONS, info_plist  # noqa: E402


class TestPackaging(unittest.TestCase):
    def test_specs_are_python(self):
        for spec in ("FederCode.spec", "FederCode_mac.spec"):
            with open(os.path.join(PKG, spec), encoding="utf-8") as f:
                ast.parse(f.read(), spec)

    def test_specs_list_runtime_loaded_modules(self):
        """2.2.0: Englisch/Hilfe/Änderungsprotokoll werden teils erst zur Laufzeit geladen."""
        for spec in ("FederCode.spec", "FederCode_mac.spec"):
            with open(os.path.join(PKG, spec), encoding="utf-8") as f:
                text = f.read()
            for module in ("i18n_en", "i18n_en_ui", "i18n_en_msgs", "help_window", "help_de",
                           "help_en", "changelog_data", "i18n_en_speech", "spell_com",
                           "spell_selftest"):
                self.assertIn(f"federcode_app.{module}", text, f"{spec}: {module}")
                self.assertTrue(os.path.exists(os.path.join(ROOT, "federcode_app", module + ".py")))

    def test_mac_plist(self):
        plist = info_plist("9.8.7")
        data = plistlib.loads(plistlib.dumps(plist))      # gültige plist
        self.assertEqual(data["CFBundleShortVersionString"], "9.8.7")
        self.assertTrue(data["NSHighResolutionCapable"])
        roles = {d["CFBundleTypeRole"] for d in data["CFBundleDocumentTypes"]}
        self.assertEqual(roles, {"Editor"})
        for ext in ("txt", "html", "md", "json", "py"):
            self.assertIn(ext, DOC_EXTENSIONS)

    def test_wxs_is_xml(self):
        ET.parse(os.path.join(PKG, "FederCode.wxs"))

    def test_windows_batch_files_crlf(self):
        for path in (os.path.join(PKG, "build_exe.bat"), os.path.join(PKG, "build_msi.bat"),
                     os.path.join(ROOT, "run_tests.bat")):
            with open(path, "rb") as f:
                data = f.read()
            self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), path)

    def test_build_exe_options_and_ascii(self):
        """Test-Optionen vorhanden; .bat rein ASCII (kein Ärger mit Codepages)."""
        with open(os.path.join(PKG, "build_exe.bat"), "rb") as f:
            exe = f.read()
        self.assertIn(b"--ohne-tests", exe)
        self.assertIn(b"WARNUNG", exe)
        self.assertIn(b"test_protokoll.txt", exe)
        for path in (os.path.join(PKG, "build_exe.bat"), os.path.join(ROOT, "run_tests.bat")):
            with open(path, "rb") as f:
                f.read().decode("ascii")

    def test_mac_shell_scripts(self):
        for name in ("build_mac.sh", "make_icns.sh"):
            path = os.path.join(PKG, name)
            with open(path, "rb") as f:
                data = f.read()
            self.assertTrue(data.startswith(b"#!/bin/bash\n"), name)
            self.assertNotIn(b"\r\n", data, name)          # Mac braucht LF
            if shutil.which("bash"):
                try:
                    subprocess.run(["bash", "-n", path], check=True)   # Syntax prüfen
                except OSError:
                    pass   # bash nicht startbar (z. B. Windows-Paketpfad): Check überspringen

    def test_icon_png_for_mac(self):
        with open(os.path.join(ROOT, "icon.png"), "rb") as f:
            head = f.read(24)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        width = int.from_bytes(head[16:20], "big")
        self.assertGreaterEqual(width, 512)


if __name__ == "__main__":
    unittest.main()
