# -*- coding: utf-8 -*-
"""Versionsnummer überall gleich? (Regel: jede Änderung zählt die Version hoch.)"""
import ast
import os
import re
import unittest

from federcode_app import VERSION

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class TestVersion(unittest.TestCase):
    def test_format(self):
        self.assertRegex(VERSION, r"^\d+\.\d+\.\d+$")

    def test_windows_files(self):
        nums = tuple(int(x) for x in VERSION.split(".")) + (0,)
        info = read("packaging", "version_info.txt")
        self.assertIn(f"filevers={nums}".replace(" ", ""), info.replace(" ", ""))
        self.assertIn(f"prodvers={nums}".replace(" ", ""), info.replace(" ", ""))
        self.assertIn(f"'ProductVersion', '{VERSION}'", info)
        self.assertIn(f"FederCode-{VERSION}.exe", info)
        ast.parse(read("packaging", "version_info.txt"))
        wxs = read("packaging", "FederCode.wxs")
        self.assertIn(f'Version="{VERSION}"', wxs)
        self.assertIn('UpgradeCode="13cd64ab-d163-4b2e-9e90-1d30c3fb9293"', wxs)  # nie ändern!
        self.assertIn(f"FederCode-{VERSION}.exe", wxs)
        for bat in ("build_exe.bat", "build_msi.bat"):
            self.assertIn(VERSION, read("packaging", bat), bat)
            self.assertFalse(re.search(r"FederCode-(?!%s)\d+\.\d+\.\d+" % re.escape(VERSION),
                                       read("packaging", bat)), bat)

    def test_specs_and_docs(self):
        for spec in ("FederCode.spec", "FederCode_mac.spec"):
            self.assertIn(f'VERSION = "{VERSION}"', read("packaging", spec), spec)
        self.assertIn(f'VERSION="{VERSION}"', read("packaging", "build_mac.sh"))
        self.assertIn(f"**{VERSION}**", read("README.md"))
        first = re.search(r"^## (\S+)", read("CHANGELOG.md"), re.M).group(1)
        self.assertEqual(first, VERSION, "CHANGELOG: neueste Version zuerst")


if __name__ == "__main__":
    unittest.main()
