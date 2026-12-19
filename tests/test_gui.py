# -*- coding: utf-8 -*-
"""GUI-Tests: Grundfunktionen, Ersetzen (Fehler aus 1.4.1), Speichern."""
import os
import time
import unittest
from unittest import mock

from tests.gui_base import EXAMPLES, GuiTestCase, big_html, tk  # noqa: F401
from federcode_app import VERSION


class TestBasics(GuiTestCase):
    def test_fresh_start_is_not_dirty(self):
        # Fehler in 2.0.0: leerer Start zeigte „*Neu“ und fragte beim Schließen
        self.assertFalse(self.app.dirty)
        self.assertFalse(self.root.title().startswith("*"))
        with mock.patch("tkinter.messagebox.askyesnocancel") as ask:
            self.assertTrue(self.app.confirm_discard())
        ask.assert_not_called()

    def test_title_and_themes(self):
        self.assertIn("Sebastian Teschner", self.root.title())
        self.assertIn(VERSION, self.root.title())
        for theme in ("light", "dark"):
            self.app.settings["theme"] = theme
            self.app.apply_all_settings()

    def test_examples_highlighted(self):
        expected = {"beispiel.csv": "syn_delim", "beispiel.json": "syn_key",
                    "beispiel.md": "syn_heading", "beispiel.html": "syn_tag"}
        for name, tag in expected.items():
            self.assertTrue(self.app.open_path(os.path.join(EXAMPLES, name), ask=False))
            self.app.run_highlight()
            self.assertTrue(self.text.tag_ranges(tag), f"{name}: {tag} fehlt")

    def test_dirty_flag_and_confirm(self):
        """1.4.1-Fehler: Geändert-Zustand wurde sofort wieder gelöscht."""
        self.text.insert("1.0", "neu")
        self.pump()
        self.assertTrue(self.app.dirty)
        self.assertTrue(self.root.title().startswith("*"))
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=None) as ask:
            self.assertFalse(self.app.confirm_discard())
            ask.assert_called_once()

    def test_drop_asks_before_replacing(self):
        self.app.set_tabs_enabled(False)
        path = self.write("drop.txt", b"aus dem Explorer")
        self.text.insert("1.0", "ungespeichert")
        self.pump()
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=None) as ask:
            self.app.open_dropped([path])
            ask.assert_called_once()
        self.assertEqual(self.content(), "ungespeichert")
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=False):
            self.app.open_dropped([path])
        self.assertEqual(self.content(), "aus dem Explorer")

    def test_brackets_and_jump(self):
        self.app.on_language_choice("python")
        self.text.insert("1.0", 'x = foo("(", [1, 2])')
        self.text.mark_set("insert", "1.7")
        self.app.update_brackets()
        ranges = [str(r) for r in self.text.tag_ranges("match")]
        self.assertEqual(ranges, ["1.7", "1.8", "1.19", "1.20"])
        self.app.jump_to_match()
        self.assertEqual(self.text.index("insert"), "1.19")
        self.text.insert("end", " )")
        self.text.mark_set("insert", "end-1c")
        self.app.update_brackets()
        self.assertTrue(self.text.tag_ranges("bad_bracket"))

    def test_toggle_comment_and_goto(self):
        self.app.on_language_choice("python")
        self.text.insert("1.0", "a = 1\nb = 2\nc = 3")
        self.text.tag_add("sel", "1.0", "2.3")
        self.app.toggle_comment()
        self.assertEqual(self.content(), "# a = 1\n# b = 2\nc = 3")
        self.app.undo()
        self.assertEqual(self.content(), "a = 1\nb = 2\nc = 3")
        with mock.patch("tkinter.simpledialog.askstring", return_value="3:2"):
            self.app.goto_line()
        self.assertEqual(self.text.index("insert"), "3.1")

    def test_read_only(self):
        self.text.insert("1.0", "fest")
        self.app.set_dirty(False)
        self.app.set_read_only(True)
        self.text.insert("1.0", "X")  # wird von Tk ignoriert
        self.app.on_tab()
        self.assertEqual(self.content(), "fest")


class TestReplace(GuiTestCase):
    def setUp(self):
        super().setUp()
        self.fb = self.app.findbar
        self.text.insert("1.0", "die Katze und die Maus und dieser Hund")
        self.text.mark_set("insert", "1.0")
        self.fb.show(replace=True)
        self.fb.var_find.set("die")
        self.fb.var_repl.set("DER")

    def test_replace_replaces_the_shown_match(self):
        """1.4.1: F3 zeigte Treffer 1, „Ersetzen“ ersetzte aber Treffer 2."""
        self.fb.find()
        self.assertEqual(self.text.get("sel.first", "sel.last"), "die")
        self.assertEqual(self.text.index("sel.first"), "1.0")
        self.fb.replace_current()
        self.assertEqual(self.content(), "DER Katze und die Maus und dieser Hund")
        self.assertEqual(self.text.index("sel.first"), "1.14")  # nächster Treffer markiert
        self.fb.replace_current()
        self.assertEqual(self.content(), "DER Katze und DER Maus und dieser Hund")

    def test_first_click_only_selects(self):
        self.fb.replace_current()
        self.assertEqual(self.content(), "die Katze und die Maus und dieser Hund")
        self.assertEqual(self.text.get("sel.first", "sel.last"), "die")

    def test_whole_word_and_undo_one_step(self):
        self.fb.var_word.set(True)
        self.fb.replace_all()
        self.assertEqual(self.content(), "DER Katze und DER Maus und dieser Hund")
        self.app.undo()
        self.assertEqual(self.content(), "die Katze und die Maus und dieser Hund")

    def test_backwards_and_regex_error(self):
        self.text.mark_set("insert", "end")
        self.fb.find(backwards=True)
        self.assertEqual(self.text.index("sel.first"), "1.27")
        self.fb.var_regex.set(True)
        self.fb.var_find.set("(die")
        self.fb.replace_all()
        self.assertIn("Ungültiger", self.fb.info.cget("text"))
        self.assertEqual(self.content(), "die Katze und die Maus und dieser Hund")

    def test_emoji_positions(self):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "😀 die 😀 die")
        self.fb.var_word.set(True)
        self.fb.replace_all()
        self.assertEqual(self.content(), "😀 DER 😀 DER")


class TestSave(GuiTestCase):
    def test_keeps_encoding_newlines_and_backup(self):
        original = "Zeile 1 äöü\r\nZeile 2\r\n".encode("cp1252")
        path = self.write("ansi.txt", original)
        self.app.open_path(path, ask=False)
        self.assertEqual((self.app.encoding, self.app.newline), ("cp1252", "CRLF"))
        self.text.insert("end-1c", "Zeile 3")
        self.assertTrue(self.app.save_file())
        with open(path, "rb") as f:
            self.assertEqual(f.read(), original + b"Zeile 3")
        self.assertTrue(os.path.exists(path + ".bak"))
        self.assertFalse(self.app.dirty)

    def test_unencodable_offers_utf8(self):
        path = self.write("ansi.txt", "Größe".encode("cp1252"))
        self.app.open_path(path, ask=False)
        self.text.insert("end", " 😀")
        with mock.patch("tkinter.messagebox.askyesno", return_value=False):
            self.assertFalse(self.app.save_file())
        with open(path, "rb") as f:
            self.assertEqual(f.read(), "Größe".encode("cp1252"))  # unverändert
        with mock.patch("tkinter.messagebox.askyesno", return_value=True):
            self.assertTrue(self.app.save_file())
        with open(path, "rb") as f:
            self.assertEqual(f.read().decode("utf-8"), "Größe 😀")

    def test_disk_change_detected(self):
        path = self.write("extern.txt", b"alt")
        self.app.open_path(path, ask=False)
        time.sleep(0.01)
        self.write("extern.txt", b"von aussen geaendert")
        with mock.patch("tkinter.messagebox.askyesno", return_value=True) as ask:
            self.app.check_disk_change()
            ask.assert_called_once()
        self.assertEqual(self.content(), "von aussen geaendert")


if __name__ == "__main__":
    unittest.main()
