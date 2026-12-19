# -*- coding: utf-8 -*-
"""Tests für search.py – inklusive der Fälle, die in 1.4.1 falsch ersetzt wurden."""
import unittest

from federcode_app.search import (SearchError, SearchOptions, build_pattern, find_all,
                                  find_next, match_at, replace_all)


def p(q, **kw):
    return build_pattern(q, SearchOptions(**kw))


class TestSearch(unittest.TestCase):
    def test_whole_word(self):
        text = "dieser die diese die."
        self.assertEqual(find_all(text, p("die")), [(0, 3), (7, 10), (11, 14), (17, 20)])
        self.assertEqual(find_all(text, p("die", whole_word=True)), [(7, 10), (17, 20)])

    def test_whole_word_with_special_chars(self):
        # \b allein würde bei "€5" oder "C++" versagen
        self.assertEqual(find_all("5 €5 a€5", p("€5", whole_word=True)), [(2, 4)])
        self.assertEqual(find_all("C++ und C++x", p("C++", whole_word=True)), [(0, 3)])

    def test_case(self):
        self.assertEqual(len(find_all("Auf auf AUF", p("auf"))), 3)
        self.assertEqual(find_all("Auf auf AUF", p("auf", case=True)), [(4, 7)])

    def test_regex_special_chars_literal(self):
        self.assertEqual(find_all("a.b axb (x)", p("a.b")), [(0, 3)])
        self.assertEqual(find_all("a.b axb (x)", p("(x)")), [(8, 11)])

    def test_regex_error_message(self):
        with self.assertRaises(SearchError) as cm:
            p("(abc", regex=True)
        self.assertIn("Ungültiger regulärer Ausdruck", str(cm.exception))
        with self.assertRaises(SearchError):
            p("")

    def test_find_next_and_wrap(self):
        text = "ab ab ab"
        pat = p("ab")
        self.assertEqual(find_next(text, pat, 0), (0, 2))
        self.assertEqual(find_next(text, pat, 1), (3, 5))
        self.assertEqual(find_next(text, pat, 7), (0, 2))  # Umbruch am Ende
        self.assertIsNone(find_next(text, pat, 7, wrap=False))

    def test_find_backwards(self):
        text = "ab ab ab"
        pat = p("ab")
        self.assertEqual(find_next(text, pat, 6, backwards=True), (3, 5))
        self.assertEqual(find_next(text, pat, 3, backwards=True), (0, 2))
        self.assertEqual(find_next(text, pat, 0, backwards=True), (6, 8))  # Umbruch

    def test_empty_regex_matches_skipped(self):
        self.assertEqual(find_all("a\nb", p("^", regex=True)), [])
        self.assertEqual(replace_all("a\nb", p("x*", regex=True), "-", SearchOptions(regex=True))[1], 0)

    def test_match_at_selection(self):
        text = "die Katze"
        self.assertIsNotNone(match_at(text, p("DIE"), 0, 3))
        self.assertIsNone(match_at(text, p("DIE", case=True), 0, 3))
        self.assertIsNone(match_at(text, p("di"), 0, 3))           # Auswahl größer als Treffer
        self.assertIsNone(match_at("dieser", p("die", whole_word=True), 0, 3))
        self.assertIsNotNone(match_at("ab", p("ab|a", regex=True), 0, 2))


class TestReplaceAll(unittest.TestCase):
    def test_bug_v141_partial_words(self):
        """1.4.1 machte aus „dieser“ -> „DERser“. Mit „Wort“ bleibt es heil."""
        text = "dieser die diese"
        o = SearchOptions(whole_word=True)
        self.assertEqual(replace_all(text, build_pattern("die", o), "DER", o)[:2],
                         ("dieser DER diese", 1))

    def test_adjacent_and_overlapping(self):
        o = SearchOptions()
        self.assertEqual(replace_all("aaaa", build_pattern("aa", o), "b", o)[:2], ("bb", 2))
        self.assertEqual(replace_all("ababab", build_pattern("ab", o), "abab", o)[:2],
                         ("abababababab", 3))  # Ersatz enthält Suchtext -> keine Endlosschleife

    def test_case_insensitive_replacement_contains_query(self):
        o = SearchOptions()
        self.assertEqual(replace_all("auf Auf", build_pattern("auf", o), "AUF", o)[:2],
                         ("AUF AUF", 2))

    def test_regex_groups(self):
        o = SearchOptions(regex=True)
        pat = build_pattern(r"(\d+)\.(\d+)\.(\d{4})", o)
        self.assertEqual(replace_all("am 24.12.2026", pat, r"\3-\2-\1", o)[0], "am 2026-12-24")
        with self.assertRaises(SearchError):
            replace_all("12.1.2026", pat, r"\9", o)

    def test_literal_backslash_in_replacement(self):
        o = SearchOptions()
        self.assertEqual(replace_all("C:/x", build_pattern("/", o), "\\", o)[0], "C:\\x")

    def test_only_in_range(self):
        o = SearchOptions()
        self.assertEqual(replace_all("a a a a", build_pattern("a", o), "b", o, 2, 5)[0], "a b b a")


if __name__ == "__main__":
    unittest.main()
