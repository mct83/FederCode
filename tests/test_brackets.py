# -*- coding: utf-8 -*-
"""Tests für brackets.py: Klammerpaare, Strings/Kommentare, HTML-Tags."""
import unittest

from federcode_app import brackets as b


class TestBrackets(unittest.TestCase):
    def test_nested(self):
        t = "x = foo(bar, [1, 2])"
        self.assertEqual(b.find_partner(t, 7), 19)
        self.assertEqual(b.find_partner(t, 19), 7)
        self.assertEqual(b.find_partner(t, 13), 18)

    def test_ignores_strings_and_comments(self):
        t = 'f(")", [a]) // )'
        spans = b.ignored_spans(t, "javascript")
        self.assertEqual(b.find_partner(t, 1, spans), 10)
        self.assertEqual(b.find_unmatched(t, spans), [])
        self.assertEqual(b.find_partner(t, 1), 3)  # ohne spans: falsches Paar (wie 1.4.1)

    def test_inside_string_only_string(self):
        t = 'x = "(a)" + (b)'
        spans = b.ignored_spans(t, "python")
        self.assertEqual(b.find_partner(t, 5, spans), 7)

    def test_unmatched(self):
        t = "a(b]c{"
        self.assertEqual(b.find_unmatched(t), [1, 3, 5])
        self.assertIsNone(b.find_partner(t, 1))

    def test_bracket_near(self):
        self.assertEqual(b.bracket_near("(a)", 0), 0)
        self.assertEqual(b.bracket_near("(a)", 3), 2)
        self.assertIsNone(b.bracket_near("abc", 1))


class TestTags(unittest.TestCase):
    HTML = '<div class="a"><p>x</p><br><img src="a.png"/><div>y</div></div>'

    def test_open_to_close(self):
        own, partner = b.find_tag_partner(self.HTML, 2)
        self.assertEqual(self.HTML[own[0]:own[1]], '<div class="a">')
        self.assertEqual(partner, (len(self.HTML) - 6, len(self.HTML)))

    def test_close_to_open(self):
        own, partner = b.find_tag_partner(self.HTML, len(self.HTML) - 3)
        self.assertEqual(partner[0], 0)

    def test_void_and_selfclosing(self):
        self.assertIsNone(b.find_tag_partner(self.HTML, self.HTML.index("<br") + 1))
        self.assertIsNone(b.find_tag_partner(self.HTML, self.HTML.index("<img") + 1))

    def test_inner_pair(self):
        pos = self.HTML.index("<p>") + 1
        own, partner = b.find_tag_partner(self.HTML, pos)
        self.assertEqual(self.HTML[partner[0]:partner[1]], "</p>")

    def test_commented_tag_ignored(self):
        t = "<div><!-- </div> --></div>"
        spans = b.ignored_spans(t, "html")
        self.assertEqual(b.find_tag_partner(t, 1, spans)[1], (20, 26))

    def test_xml(self):
        t = "<a:root><a:item/><a:item>1</a:item></a:root>"
        self.assertEqual(b.find_tag_partner(t, 1)[1][0], t.index("</a:root>"))


if __name__ == "__main__":
    unittest.main()
