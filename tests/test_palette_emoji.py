# -*- coding: utf-8 -*-
"""
test_palette_emoji.py – Tests für Befehlspalette (Strg+K) & Emoji-Auswahl (3.0.0).

Zweck:     Prüft Befehlssammlung, Live-Filter, DE/EN-Emoji-Suche, Verlauf und das
           saubere Öffnen/Schließen beider Dialoge ohne Tkinter-Fehler.
Schnittstelle: unittest.TestCase / GuiTestCase
"""

import unittest

from federcode_app.command_palette import collect_commands, filter_commands
from federcode_app.emoji_picker import record_recent_emoji, search_emojis
from tests.gui_base import GuiTestCase


class TestEmojiAndPaletteUnit(unittest.TestCase):
    def test_emoji_search_de_and_en(self):
        de_hits = [e for e, _ in search_emojis("rakete")]
        en_hits = [e for e, _ in search_emojis("rocket")]
        self.assertIn("🚀", de_hits)
        self.assertIn("🚀", en_hits)
        tech_only = search_emojis("", category="tech")
        self.assertTrue(any(e == "🐛" for e, _ in tech_only))

    def test_recent_emojis_dedup_and_order(self):
        s = {"recent_emojis": ["👍", "🚀"]}
        record_recent_emoji(s, "🚀")
        self.assertEqual(s["recent_emojis"][:2], ["🚀", "👍"])


class TestPaletteAndEmojiGui(GuiTestCase):
    def test_command_palette_collect_filter_and_open(self):
        cmds = collect_commands(self.app)
        self.assertGreater(len(cmds), 25)
        nord = filter_commands(cmds, "nord")
        self.assertTrue(any("Nord" in c[1] for c in nord))
        dlg = self.app.open_command_palette()
        self.pump(60)
        self.assertTrue(dlg.winfo_exists())
        dlg.destroy()
        self.pump(30)

    def test_emoji_picker_opens_cleanly(self):
        dlg = self.app.open_emoji_picker()
        self.pump(60)
        self.assertTrue(dlg.winfo_exists())
        dlg.destroy()
        self.pump(30)


if __name__ == "__main__":
    unittest.main()
