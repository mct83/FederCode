# -*- coding: utf-8 -*-
"""Tests für autoclose.py (reine Logik, ohne GUI)."""
import unittest

from federcode_app import autoclose


class TestPaare(unittest.TestCase):
    def test_pair_is_inserted_with_closer(self):
        for opener, closer in autoclose.PAIRS.items():
            self.assertEqual(autoclose.action_for(opener, "", ""), ("pair", closer))

    def test_typing_over_closer_skips(self):
        # Schließzeichen (oder gleiches Anführungszeichen) direkt davor -> überspringen
        self.assertEqual(autoclose.action_for(")", ")", ""), ("skip",))
        self.assertEqual(autoclose.action_for("]", "]", ""), ("skip",))
        self.assertEqual(autoclose.action_for("}", "}", ""), ("skip",))
        self.assertEqual(autoclose.action_for("\"", "\"", ""), ("skip",))
        self.assertEqual(autoclose.action_for("'", "'", ""), ("skip",))

    def test_nested_openers_insert_pair(self):
        # Verschachtelte Klammern ((, [[, {{ dürfen NICHT überspringen (2.4.1)
        self.assertEqual(autoclose.action_for("(", ")", ""), ("pair", ")"))
        self.assertEqual(autoclose.action_for("[", "]", ""), ("pair", "]"))
        self.assertEqual(autoclose.action_for("{", "}", ""), ("pair", "}"))

    def test_shortcut_state_allows_altgr_and_option(self):
        # Reine Shortcuts blockieren, Windows-AltGr (Ctrl+Alt) und macOS-Option erlauben
        self.assertTrue(autoclose.is_shortcut_state(0x0004))       # reines Strg
        self.assertTrue(autoclose.is_shortcut_state(0x0040))       # Win / Cmd
        self.assertFalse(autoclose.is_shortcut_state(0x0000))      # normal
        self.assertFalse(autoclose.is_shortcut_state(0x0001))      # Shift
        self.assertFalse(autoclose.is_shortcut_state(0x000c))      # Windows AltGr (Ctrl+Alt)
        self.assertFalse(autoclose.is_shortcut_state(0x20004))     # Windows AltGr (Ctrl+Alt-Bit)
        self.assertFalse(autoclose.is_shortcut_state(0x0008))      # macOS Option
        self.assertFalse(autoclose.is_shortcut_state(0x0080))      # Linux AltGr (Mod5)

    def test_other_closer_is_not_skipped(self):
        # Vor „]“ wird „(“ als Paar eingefügt, nicht übersprungen;
        # Schließzeichen selbst sind keine Öffner und werden einfach getippt
        self.assertEqual(autoclose.action_for("(", "]", ""), ("pair", ")"))
        self.assertEqual(autoclose.action_for("\"", ")", ""), ("pair", "\""))
        self.assertIsNone(autoclose.action_for("]", ")", ""))

    def test_apostrophe_inside_word_does_not_pair(self):
        self.assertIsNone(autoclose.action_for("'", "s", "don"))
        self.assertIsNone(autoclose.action_for("'", "t", "can"))

    def test_selection_is_wrapped(self):
        self.assertEqual(autoclose.action_for("(", "x", "", has_selection=True), ("wrap", ")"))
        self.assertEqual(autoclose.action_for("\"", "x", "", has_selection=True), ("wrap", "\""))

    def test_plain_and_control_characters(self):
        self.assertIsNone(autoclose.action_for("", "", ""))
        self.assertIsNone(autoclose.action_for("a", "", ""))
        self.assertIsNone(autoclose.action_for(">", "", "", lang="python"))  # kein Tag-Kontext


class TestHtmlEndtag(unittest.TestCase):
    def test_endtag_for_plain_tag(self):
        self.assertEqual(autoclose.action_for(">", "", "<div", lang="html"),
                         ("html_close", "div"))
        self.assertEqual(autoclose.action_for(">", "", "<div", lang="xml"),
                         ("html_close", "div"))
        self.assertEqual(autoclose.action_for(">", "", "<div", lang="php"),
                         ("html_close", "div"))

    def test_attributes_are_tolerated(self):
        self.assertEqual(autoclose.action_for(">", "", '<a href="x" class="y"', lang="html"),
                         ("html_close", "a"))

    def test_angle_bracket_inside_attribute(self):
        self.assertEqual(autoclose.action_for(">", "", '<div title="a>b"', lang="html"),
                         ("html_close", "div"))

    def test_void_elements_get_no_endtag(self):
        for tag in ("br", "img", "meta", "link", "input", "hr"):
            self.assertIsNone(autoclose.action_for(">", "", f"<{tag}", lang="html"),
                              f"<{tag}> darf kein Endtag bekommen")
        self.assertIsNone(autoclose.action_for(">", "", "<!doctype", lang="html"))

    def test_self_closing_gets_no_endtag(self):
        self.assertIsNone(autoclose.action_for(">", "", "<img src=\"x\" /", lang="html"))
        self.assertIsNone(autoclose.action_for(">", "", "<br/>", lang="html"))

    def test_other_languages_never_get_endtags(self):
        self.assertIsNone(autoclose.action_for(">", "", "<div", lang="python"))
        self.assertIsNone(autoclose.action_for(">", "", "<div", lang=""))

    def test_without_open_tag_nothing_happens(self):
        self.assertIsNone(autoclose.action_for(">", "", "hello world", lang="html"))
        self.assertIsNone(autoclose.action_for(">", "", "x = 1", lang="html"))
        # Ein älteres, längst geschlossenes Tag löst nichts aus
        self.assertIsNone(autoclose.action_for(">", "", "<div>x</div>", lang="html"))


if __name__ == "__main__":
    unittest.main()