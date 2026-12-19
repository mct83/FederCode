# -*- coding: utf-8 -*-
"""Tests für edit_tools.py, settings.py und textindex.py."""
import os
import tempfile
import unittest
from unittest import mock

from federcode_app import edit_tools as et
from federcode_app import settings
from federcode_app.textindex import LineIndex


class TestEditTools(unittest.TestCase):
    def test_toggle_line_comment(self):
        lines = ["def f():", "    return 1", ""]
        on = et.toggle_comment(lines, "#")
        self.assertEqual(on, ["# def f():", "#     return 1", ""])
        self.assertEqual(et.toggle_comment(on, "#"), lines)
        self.assertEqual(et.toggle_comment(["REM a"], "REM "), ["a"])
        self.assertEqual(et.toggle_comment(["  x", "  y"], "//"), ["  // x", "  // y"])

    def test_toggle_block_comment(self):
        on = et.toggle_comment(["  <p>a</p>"], None, ("<!--", "-->"))
        self.assertEqual(on, ["  <!-- <p>a</p> -->"])
        self.assertEqual(et.toggle_comment(on, None, ("<!--", "-->")), ["  <p>a</p>"])

    def test_indent(self):
        self.assertEqual(et.indent_lines(["a", "", "b"], "    "), ["    a", "", "    b"])
        self.assertEqual(et.dedent_lines(["      a", "\tb", "c"], 4), ["  a", "b", "c"])
        self.assertEqual(et.next_indent("    if x:", "    ", (":",)), "        ")
        self.assertEqual(et.next_indent("  Hinweis:", "    ", ()), "  ")

    def test_json(self):
        self.assertEqual(et.format_json('{"a":[1,2]}', 2), (True, '{\n  "a": [\n    1,\n    2\n  ]\n}'))
        ok, msg = et.format_json('{"a":}')
        self.assertFalse(ok)
        self.assertIn("Zeile 1", msg)

    def test_format_info(self):
        self.assertEqual(et.format_info("a;b\n1;2\n", "csv", ".csv"), "CSV: 2 Zeilen, 2 Spalten")
        self.assertEqual(et.format_info("{}", "json", ".json"), "JSON: gültig")

    def test_goto(self):
        self.assertEqual(et.parse_goto("120"), (120, 1))
        self.assertEqual(et.parse_goto(" 12:5 "), (12, 5))
        self.assertIsNone(et.parse_goto("abc"))


class TestLineIndex(unittest.TestCase):
    def test_basic(self):
        idx = LineIndex("ab\ncd\n\nx")
        self.assertEqual(idx.to_index(0), "1.0")
        self.assertEqual(idx.to_index(4), "2.1")
        self.assertEqual(idx.to_index(7), "4.0")
        self.assertEqual(idx.to_pos(2, 1), 4)

    def test_emoji_tk86(self):
        idx = LineIndex("😀a\nb", astral_units=2)
        self.assertEqual(idx.to_index(1), "1.2")
        self.assertEqual(idx.to_pos(1, 2), 1)
        self.assertEqual(LineIndex("😀a", astral_units=1).to_index(1), "1.1")


class TestSettings(unittest.TestCase):
    def test_roundtrip_and_bad_values(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"APPDATA": d, "FEDERCODE_CONFIG_DIR": d}):
            self.assertEqual(settings.load_settings()["theme"], "dark")
            s = settings.load_settings()
            s["font_size"] = 14
            self.assertTrue(settings.save_settings(s))
            self.assertEqual(settings.load_settings()["font_size"], 14)
            with open(settings.settings_file(), "w", encoding="utf-8") as f:
                f.write('{"font_size": "groß", "wrap": 1, "theme": "light"}')
            s = settings.load_settings()
            self.assertEqual((s["font_size"], s["wrap"], s["theme"]), (11, True, "light"))
            with open(settings.settings_file(), "w", encoding="utf-8") as f:
                f.write("kaputt{")
            self.assertEqual(settings.load_settings()["theme"], "dark")

    def test_recent(self):
        r = settings.add_recent([], "a.txt")
        r = settings.add_recent(r, "b.txt")
        r = settings.add_recent(r, "a.txt")
        self.assertEqual(r, ["a.txt", "b.txt"])
        many = [f"{i}.txt" for i in range(20)]
        self.assertEqual(len(settings.add_recent(many, "neu.txt")), settings.MAX_RECENT)


if __name__ == "__main__":
    unittest.main()
