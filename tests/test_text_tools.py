# -*- coding: utf-8 -*-
"""Tests für alle 11 Text-Werkzeuge, Undo, Read-Only und Wort-/Textstatistik."""
import tkinter as tk
import unittest
from unittest import mock

from federcode_app import text_stats, text_tools
from tests.gui_base import GuiTestCase


class TestTextToolsPure(unittest.TestCase):
    def test_case_transforms(self):
        self.assertEqual(text_tools.to_upper("hallo äöü"), "HALLO ÄÖÜ")
        self.assertEqual(text_tools.to_lower("HALLO ÄÖÜ"), "hallo äöü")
        self.assertEqual(text_tools.to_title("hallo welt"), "Hallo Welt")

    def test_line_transforms(self):
        self.assertEqual(text_tools.remove_blank_lines("a\n\n  \nb\n"), "a\nb\n")
        self.assertEqual(text_tools.sort_lines_asc("c\nA\nb"), "A\nb\nc")
        self.assertEqual(text_tools.sort_lines_desc("c\nA\nb"), "c\nb\nA")
        self.assertEqual(text_tools.remove_duplicate_lines("b\na\nb\nc\na"), "b\na\nc")

    def test_base64_and_url(self):
        enc = text_tools.base64_encode("Hallo ÄÖÜ!")
        self.assertEqual(text_tools.base64_decode(enc), "Hallo ÄÖÜ!")
        with self.assertRaises(ValueError):
            text_tools.base64_decode("%%%kein-base64%%%")
        u_enc = text_tools.url_encode("a b/c?x=1&ä")
        self.assertEqual(u_enc, "a%20b%2Fc%3Fx%3D1%26%C3%A4")
        self.assertEqual(text_tools.url_decode(u_enc), "a b/c?x=1&ä")

    def test_text_stats_calculation(self):
        empty = text_stats.compute_text_stats("")
        self.assertEqual(empty["words"], 0)
        self.assertEqual(empty["lines"], 0)
        self.assertEqual(empty["paragraphs"], 0)

        sample = "Hallo Welt\nZweite Zeile\n\nDritter Absatz mit fünf Wörtern"
        st = text_stats.compute_text_stats(sample)
        self.assertEqual(st["words"], 9)
        self.assertEqual(st["lines"], 4)
        self.assertEqual(st["non_empty_lines"], 3)
        self.assertEqual(st["paragraphs"], 2)
        self.assertEqual(st["chars_with_spaces"], len(sample))
        self.assertEqual(st["chars_without_spaces"], len(sample.replace(" ", "").replace("\n", "")))
        self.assertGreater(st["reading_seconds"], 0)
        self.assertEqual(text_stats.format_reading_time(0), "0 Sek.")
        self.assertEqual(text_stats.format_reading_time(45), "45 Sek.")
        self.assertEqual(text_stats.format_reading_time(120), "2 Min.")
        self.assertEqual(text_stats.format_reading_time(150), "2 Min. 30 Sek.")


class TestTextToolsGui(GuiTestCase):
    def test_selection_vs_full_document_and_undo(self):
        self.text.insert("1.0", "hallo welt")
        self.text.edit_separator()
        self.text.tag_add("sel", "1.0", "1.5")
        self.assertTrue(self.app.text_upper())
        self.assertEqual(self.content(), "HALLO welt")

        # 1-Schritt-Undo stellt Original wieder her
        self.app.undo()
        self.assertEqual(self.content(), "hallo welt")

        # Ohne Auswahl wirkt es auf den gesamten Text
        self.text.tag_remove("sel", "1.0", "end")
        self.assertTrue(self.app.text_upper())
        self.assertEqual(self.content(), "HALLO WELT")

    def test_read_only_blocks_transform(self):
        self.text.insert("1.0", "hallo")
        self.app.set_read_only(True)
        self.assertFalse(self.app.text_upper())
        self.assertEqual(self.content(), "hallo")

    def test_invalid_base64_shows_warning(self):
        self.text.insert("1.0", "%%%ungueltig%%%")
        with mock.patch("federcode_app.text_tool_actions.messagebox.showwarning") as warn:
            self.assertFalse(self.app.text_base64_decode())
            warn.assert_called_once()
        self.assertEqual(self.content(), "%%%ungueltig%%%")

    def test_text_stats_dialog_opens_for_doc_and_selection(self):
        self.text.insert("1.0", "Erster Absatz.\n\nZweiter Absatz mit mehr Wörtern.")
        self.text.tag_add("sel", "1.0", "1.14")
        win = self.app.show_text_stats()
        self.pump(60)
        self.assertTrue(isinstance(win, tk.Toplevel) and win.winfo_ismapped())
        win.destroy()
        self.pump(40)


if __name__ == "__main__":
    unittest.main()
