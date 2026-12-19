# -*- coding: utf-8 -*-
"""Unit- und GUI-Tests für JSON- und XML-Werkzeuge (2.5.0)."""

import unittest
from unittest import mock

from federcode_app import format_tools
from tests.gui_base import GuiTestCase


class TestFormatToolsLogic(unittest.TestCase):
    def test_json_format_minify_validate_umlauts(self):
        raw = '{"stadt": "Köln", "werte": [1, 2]}'
        fmt = format_tools.format_json(raw)
        self.assertTrue(fmt.ok)
        self.assertIn('"Köln"', fmt.text)
        self.assertTrue(fmt.text.endswith("\n"))
        self.assertIn('\n  "stadt":', fmt.text)

        mini = format_tools.minify_json(fmt.text)
        self.assertTrue(mini.ok)
        self.assertEqual(mini.text, '{"stadt":"Köln","werte":[1,2]}')

        val = format_tools.validate_json(mini.text)
        self.assertTrue(val.ok)

    def test_json_error_reports_line_and_col(self):
        bad = '{\n  "a": 1,\n  "b": ]\n}'
        res = format_tools.validate_json(bad)
        self.assertFalse(res.ok)
        self.assertEqual(res.line, 3)
        self.assertGreaterEqual(res.col, 8)

    def test_xml_format_preserves_declaration_and_minifies(self):
        raw = '<?xml version="1.0" encoding="utf-8"?><root><item>Hallo Welt</item><n>1</n></root>'
        fmt = format_tools.format_xml(raw)
        self.assertTrue(fmt.ok)
        self.assertTrue(fmt.text.startswith('<?xml version="1.0" encoding="utf-8"?>\n'))
        self.assertIn("  <item>Hallo Welt</item>", fmt.text)

        mini = format_tools.minify_xml(fmt.text)
        self.assertTrue(mini.ok)
        self.assertEqual(mini.text, raw)
        self.assertTrue(format_tools.validate_xml(fmt.text).ok)

    def test_xml_error_reports_line_and_col(self):
        bad = "<root>\n  <a>text</b>\n</root>"
        res = format_tools.validate_xml(bad)
        self.assertFalse(res.ok)
        self.assertEqual(res.line, 2)
        self.assertGreaterEqual(res.col, 1)


class TestFormatActionsGui(GuiTestCase):
    def test_format_minify_and_single_step_undo_json(self):
        orig = '{"a":1,"b":"Äpfel"}'
        self.text.insert("1.0", orig)
        self.text.edit_reset()
        self.app.format_json()
        self.assertIn('\n  "a": 1,', self.content())
        self.app.undo()
        self.assertEqual(self.content(), orig)

        self.app.format_json()
        self.app.minify_json()
        self.assertEqual(self.content(), orig)

    def test_format_xml_and_read_only_protection(self):
        orig = "<r><a>1</a></r>"
        self.text.insert("1.0", orig)
        self.app.set_read_only(True)
        self.app.format_xml()
        self.assertEqual(self.content(), orig)   # Schreibschutz respektiert

        self.app.set_read_only(False)
        self.app.format_xml()
        self.assertIn("  <a>1</a>", self.content())

    def test_invalid_json_and_xml_jump_cursor_to_error(self):
        self.text.insert("1.0", '{\n  "a": 1,\n  "b": ]\n}')
        with mock.patch("tkinter.messagebox.showerror") as err:
            self.app.validate_json()
        err.assert_called_once()
        self.assertTrue(self.text.index("insert").startswith("3."))

        self.text.delete("1.0", "end")
        self.text.insert("1.0", "<root>\n  <a>x</b>\n</root>")
        with mock.patch("tkinter.messagebox.showerror") as err:
            self.app.validate_xml()
        err.assert_called_once()
        self.assertTrue(self.text.index("insert").startswith("2."))

    def test_valid_json_and_xml_show_confirmation(self):
        self.text.insert("1.0", '{"ok": true}')
        with mock.patch("tkinter.messagebox.showinfo") as info:
            self.app.validate_json()
        info.assert_called_once()

        self.text.delete("1.0", "end")
        self.text.insert("1.0", "<ok/>")
        with mock.patch("tkinter.messagebox.showinfo") as info:
            self.app.validate_xml()
        info.assert_called_once()
