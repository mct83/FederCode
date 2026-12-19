# -*- coding: utf-8 -*-
"""Tests für Lesezeichen im Text (Strg+F2, F2, Umschalt+F2, Tab-Wechsel)."""
import unittest

from federcode_app.bookmarks import BOOKMARK_TAG
from tests.gui_base import GuiTestCase


class TestBookmarks(GuiTestCase):
    def setUp(self):
        super().setUp()
        self.text.insert("1.0", "Zeile 1\nZeile 2\nZeile 3\nZeile 4\nZeile 5")
        self.text.mark_set("insert", "1.0")
        self.pump(40)

    def test_toggle_and_clear(self):
        self.text.mark_set("insert", "2.0")
        self.app.toggle_bookmark()
        self.assertEqual(self.app.bookmarks.lines(), [2])
        self.assertTrue(self.text.tag_ranges(BOOKMARK_TAG))

        # Nochmaliges Umschalten entfernt das Lesezeichen
        self.app.toggle_bookmark()
        self.assertEqual(self.app.bookmarks.lines(), [])
        self.assertFalse(self.text.tag_ranges(BOOKMARK_TAG))

        self.app.bookmarks.toggle_line(1)
        self.app.bookmarks.toggle_line(4)
        self.assertEqual(self.app.bookmarks.lines(), [1, 4])
        self.app.clear_bookmarks()
        self.assertEqual(self.app.bookmarks.lines(), [])

    def test_next_and_prev_wrap_around(self):
        self.app.bookmarks.toggle_line(2)
        self.app.bookmarks.toggle_line(4)
        self.text.mark_set("insert", "1.0")

        self.app.next_bookmark()
        self.assertEqual(self.text.index("insert"), "2.0")
        self.app.next_bookmark()
        self.assertEqual(self.text.index("insert"), "4.0")
        # Wrap-around zum ersten
        self.app.next_bookmark()
        self.assertEqual(self.text.index("insert"), "2.0")

        # Rückwärts mit Wrap-around zum letzten
        self.app.prev_bookmark()
        self.assertEqual(self.text.index("insert"), "4.0")
        self.app.prev_bookmark()
        self.assertEqual(self.text.index("insert"), "2.0")

    def test_bookmarks_follow_inserted_lines(self):
        self.app.bookmarks.toggle_line(3)
        self.text.insert("1.0", "Neue Zeile A\nNeue Zeile B\n")
        self.pump(60)
        self.assertEqual(self.app.bookmarks.lines(), [5])

    def test_bookmarks_persist_per_tab(self):
        self.app.bookmarks.toggle_line(2)
        self.app.bookmarks.toggle_line(5)
        self.assertEqual(self.app.bookmarks.lines(), [2, 5])

        self.app.new_tab()
        self.text.insert("1.0", "Tab2 L1\nTab2 L2\nTab2 L3")
        self.app.bookmarks.toggle_line(3)
        self.assertEqual(self.app.bookmarks.lines(), [3])

        self.app.switch_tab(0)
        self.pump(40)
        self.assertEqual(self.app.bookmarks.lines(), [2, 5])

        self.app.switch_tab(1)
        self.pump(40)
        self.assertEqual(self.app.bookmarks.lines(), [3])


if __name__ == "__main__":
    unittest.main()
