# -*- coding: utf-8 -*-
"""Hilfe- und Änderungstexte (ohne Fenster): beide Sprachen vollständig, Changelog = CHANGELOG.md."""
import os
import re
import unittest

from federcode_app import VERSION, i18n
from federcode_app.changelog_data import ENTRIES, changelog_text
from federcode_app.dialogs import SHORTCUTS
from federcode_app.help_de import HELP as HELP_DE
from federcode_app.help_en import HELP as HELP_EN
from federcode_app.help_window import find_matches, help_sections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestHelpTexts(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("de")

    def test_same_sections_in_both_languages(self):
        self.assertEqual([s[0] for s in HELP_DE], [s[0] for s in HELP_EN])
        for lang_help in (HELP_DE, HELP_EN):
            for sec_id, title, body in lang_help:
                self.assertTrue(title.strip() and body.strip(), sec_id)

    def test_topics_are_covered(self):
        ids = {s[0] for s in HELP_DE}
        for needed in ("files", "encoding", "editing", "search", "view", "syntax", "compare",
                       "preview", "settings", "shortcuts", "mac"):
            self.assertIn(needed, ids)

    def test_all_version_chapters_are_merged(self):
        """3.5.0-Regression: Jedes HELP_V3x-Kapitel muss in HELP stehen (DE & EN).

        Ein nur importiertes, aber nicht angehängtes Versionsmodul lässt ganze
        Hilfe-Kapitel im Fenster unsichtbar (Fund beim 3.5.0-Testlauf).
        """
        from federcode_app import (help_v33_de, help_v33_en, help_v34_de, help_v34_en,
                                   help_v35_de, help_v35_en, help_v3_de, help_v3_en)
        pairs = ((help_v3_de.HELP_V3_DE, help_v3_en.HELP_V3_EN),
                 (help_v33_de.HELP_V33_DE, help_v33_en.HELP_V33_EN),
                 (help_v34_de.HELP_V34_DE, help_v34_en.HELP_V34_EN),
                 (help_v35_de.HELP_V35_DE, help_v35_en.HELP_V35_EN))
        for de_secs, en_secs in pairs:
            for sec in de_secs:
                self.assertIn(sec, HELP_DE)
            for sec in en_secs:
                self.assertIn(sec, HELP_EN)
        titles = " ".join(t for _i, t, _b in HELP_DE) + " ".join(t for _i, t, _b in HELP_EN)
        self.assertIn("(3.5.0)", titles)

    def test_english_help_is_really_english(self):
        text = " ".join(body for _i, _t, body in HELP_EN)
        for german in ("Strg+", "Umschalt", "Einstellungen", "Datei →", "Zeilenende"):
            self.assertNotIn(german, text)

    def test_german_help_uses_umlauts(self):
        text = " ".join(body for _i, _t, body in HELP_DE)
        for wrong in ("oeffnen", "Aenderung", "ueber", "fuer "):
            self.assertNotIn(wrong, text)

    def test_shortcut_section_lists_every_shortcut(self):
        for lang in ("de", "en"):
            i18n.set_language(lang)
            body = dict((i, b) for i, _t, b in help_sections(lang, mac=False))["shortcuts"]
            self.assertEqual(len(body.splitlines()), len(SHORTCUTS), lang)
            self.assertIn("F1", body)
        self.assertIn("Ctrl+", body)
        self.assertNotIn("Strg+", body)

    def test_mac_help_uses_command_symbol(self):
        i18n.set_language("en")
        body = "\n".join(b for _i, _t, b in help_sections("en", mac=True))
        self.assertIn("⌘", body)
        self.assertNotIn("Ctrl+F", body)

    def test_find_matches(self):
        self.assertEqual(find_matches("Abc abc", "ABC"), [(0, 3), (4, 7)])
        self.assertEqual(find_matches("abc", ""), [])
        self.assertEqual(find_matches("abc", "x"), [])


class TestChangelog(unittest.TestCase):
    def test_versions_match_changelog_md(self):
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
            md = re.findall(r"^## (\d+\.\d+\.\d+)", f.read(), re.M)
        self.assertEqual([e[0] for e in ENTRIES], md)

    def test_no_emoji_in_ui_texts(self):
        """2.3.0: Ein Emoji im Hilfetext ließ die Tk-Suche (text search) abstürzen (Tk 8.6)."""
        from federcode_app import help_de, help_en
        from federcode_app.i18n_en import EN
        texts = [t for h in (help_de.HELP, help_en.HELP) for sec in h for t in sec[1:]]
        texts += list(EN) + list(EN.values())
        self.assertEqual([t[:40] for t in texts if any(ch > "\uffff" for ch in t)], [])

    def test_newest_entry_is_current_version(self):
        self.assertEqual(ENTRIES[0][0], VERSION)

    def test_both_languages_complete(self):
        for _version, _date, items in ENTRIES:
            for kind, de, en in items:
                self.assertIn(kind, ("neu", "fix", "chg"))
                self.assertTrue(de.strip() and en.strip() and de != en)
        for lang in ("de", "en"):
            sections = changelog_text(lang)
            self.assertEqual(len(sections), len(ENTRIES))
            self.assertIn(VERSION, sections[0][0])
        from federcode_app.changelog_data import KIND_TITLES
        for kind in {k for k, _de, _en in ENTRIES[0][2]}:   # jede benutzte Art hat Überschrift
            self.assertIn(KIND_TITLES[kind][0] + ":", changelog_text("de")[0][1])
            self.assertIn(KIND_TITLES[kind][1] + ":", changelog_text("en")[0][1])


if __name__ == "__main__":
    unittest.main()
