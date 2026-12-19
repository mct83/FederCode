# -*- coding: utf-8 -*-
"""
test_links_lexicon.py – Tests für Web-Link-Erkennung, Browser-Wahl & Lexikon (3.0.0).

Zweck:     Prüft URL-Erkennung, Tagging, Cursor-Index-Erkennung sowie Wikipedia-/
           Wiktionary-Abfragen (gemockt, ohne echte Netzverbindung).
Schnittstelle: unittest.TestCase / GuiTestCase
"""

import json
import unittest

from federcode_app.lexicon import LexiconError, extract_word_at_cursor, lookup_term
from federcode_app.links import LINK_TAG, find_urls, highlight_links, normalize_url, url_at_index
from tests.gui_base import GuiTestCase


class _FakeResp:
    def __init__(self, data: dict):
        self._raw = json.dumps(data).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestLinksAndLexiconUnit(unittest.TestCase):
    def test_find_and_normalize_urls(self):
        text = "Siehe https://example.com/test, www.python.org/doc. und (http://localhost:8000)."
        found = find_urls(text)
        urls = [u for _s, _e, u in found]
        self.assertEqual(urls, ["https://example.com/test", "www.python.org/doc", "http://localhost:8000"])
        self.assertEqual(normalize_url("www.python.org"), "https://www.python.org")

    def test_lookup_wikipedia_and_wiktionary_mocked(self):
        wiki = lookup_term(
            "Python", source="wikipedia", lang="de",
            opener=lambda req, timeout=5: _FakeResp({
                "title": "Python", "extract": "Programmiersprache.",
                "content_urls": {"desktop": {"page": "https://de.wikipedia.org/wiki/Python"}},
            }),
        )
        self.assertEqual(wiki["title"], "Python")
        self.assertEqual(wiki["source"], "Wikipedia")

        wikt = lookup_term(
            "Feder", source="wiktionary", lang="de",
            opener=lambda req, timeout=5: _FakeResp({
                "query": {"pages": {"1": {"title": "Feder", "extract": "Schreibgerät."}}},
            }),
        )
        self.assertEqual(wikt["source"], "Wiktionary")
        self.assertIn("Schreibgerät", wikt["extract"])

        with self.assertRaises(LexiconError):
            lookup_term("", source="wikipedia", lang="de")


class TestLinksAndLexiconGui(GuiTestCase):
    def test_highlight_links_and_url_at_index(self):
        self.app.text.delete("1.0", "end"); self.app.text.insert("1.0", "Besuche https://example.org/info jetzt\n")
        count = highlight_links(self.app.text, enabled=True)
        self.assertEqual(count, 1)
        self.assertTrue(self.app.text.tag_ranges(LINK_TAG))
        self.assertEqual(url_at_index(self.app.text, "1.12"), "https://example.org/info")
        self.assertIsNone(url_at_index(self.app.text, "1.1"))

        highlight_links(self.app.text, enabled=False)
        self.assertFalse(self.app.text.tag_ranges(LINK_TAG))

    def test_extract_word_at_cursor_and_selection(self):
        self.app.text.delete("1.0", "end"); self.app.text.insert("1.0", "Hallo Programmierung Welt")
        self.app.text.mark_set("insert", "1.10")
        self.assertEqual(extract_word_at_cursor(self.app.text), "Programmierung")
        self.app.text.tag_add("sel", "1.0", "1.5")
        self.assertEqual(extract_word_at_cursor(self.app.text), "Hallo")


if __name__ == "__main__":
    unittest.main()
