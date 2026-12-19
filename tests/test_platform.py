# -*- coding: utf-8 -*-
"""Tests für platform_keys.py (Windows/Mac/Linux-Unterschiede, ohne GUI)."""
import unittest
from pathlib import Path

from federcode_app import platform_keys as pk
from federcode_app.dialogs import shortcut_rows
from federcode_app.main import start_file_from_argv


class TestKeySequences(unittest.TestCase):
    def test_mac_uses_command(self):
        self.assertEqual(pk.key_seq("<Control-s>", "darwin"), "<Command-s>")
        self.assertEqual(pk.key_seq("<Control-Shift-P>", "darwin"), "<Command-Shift-P>")
        self.assertEqual(pk.key_seq("<Control-MouseWheel>", "darwin"), "<Command-MouseWheel>")

    def test_windows_linux_unchanged(self):
        for plat in ("win32", "linux"):
            self.assertEqual(pk.key_seq("<Control-s>", plat), "<Control-s>")
        self.assertEqual(pk.key_seq("<F12>", "darwin"), "<F12>")
        self.assertEqual(pk.key_seq("<Shift-Tab>", "darwin"), "<Shift-Tab>")


class TestAccelerators(unittest.TestCase):
    def test_mac_menu_texts(self):
        cases = {"Strg+O": "Command-O", "Strg+Umschalt+S": "Command-Shift-S",
                 "Strg++": "Command-+", "Strg+-": "Command--", "Strg+/": "Command-/",
                 "Umschalt+F3": "Shift-F3", "F3": "F3", "": "", "Strg+Umschalt+P": "Command-Shift-P"}
        for label, expected in cases.items():
            self.assertEqual(pk.accel(label, "darwin"), expected, label)

    def test_windows_unchanged(self):
        self.assertEqual(pk.accel("Strg+Umschalt+S", "win32"), "Strg+Umschalt+S")

    def test_help_list_on_mac(self):
        rows = dict(shortcut_rows(mac=True))
        self.assertIn("⌘N / ⌘O / ⌘S", rows)
        self.assertIn("⌘⇧P oder F12", rows)
        self.assertFalse(any("Strg" in k for k in rows))
        self.assertIn("⌃Leertaste", rows)       # nicht ⌘Leertaste (Spotlight)
        self.assertNotIn("⌘Leertaste", rows)
        self.assertIn("Strg+N / Strg+O / Strg+S", dict(shortcut_rows(mac=False)))


class TestFonts(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(pk.default_font("win32"), "Consolas")
        self.assertEqual(pk.default_font("darwin"), "Menlo")
        self.assertEqual(pk.default_font_size("darwin"), 13)
        self.assertIn("SF Mono", pk.font_candidates("darwin"))

    def test_pick_font(self):
        self.assertEqual(pk.pick_font("Consolas", ["Menlo", "Consolas"], "darwin"), "Consolas")
        self.assertEqual(pk.pick_font("Consolas", ["Menlo", "Helvetica"], "darwin"), "Menlo")
        self.assertEqual(pk.pick_font("Consolas", ["SF Mono", "Menlo"], "darwin"), "SF Mono")
        self.assertIsNone(pk.pick_font("Consolas", ["Arial"], "darwin"))


class TestConfigDir(unittest.TestCase):
    def test_paths(self):
        home = Path("/Users/basti")
        self.assertEqual(pk.config_dir("darwin", {}, home),
                         home / "Library" / "Application Support")
        self.assertEqual(pk.config_dir("linux", {}, home), home / ".config")
        self.assertEqual(pk.config_dir("win32", {"APPDATA": r"C:\AppData"}, home),
                         Path(r"C:\AppData"))


class TestArgv(unittest.TestCase):
    def test_start_file(self):
        self.assertEqual(start_file_from_argv(["prog", "a.txt"]), "a.txt")
        self.assertEqual(start_file_from_argv(["prog", "-psn_0_12345", "b.txt"]), "b.txt")
        self.assertIsNone(start_file_from_argv(["prog"]))


if __name__ == "__main__":
    unittest.main()
