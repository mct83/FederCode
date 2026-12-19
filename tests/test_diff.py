# -*- coding: utf-8 -*-
"""Tests für diff_logic.py (Dateivergleich ohne GUI)."""
import unittest

from federcode_app.diff_logic import (DiffOptions, compute_diff, inline_spans, next_hunk,
                                      split_lines, summary)


class TestSplit(unittest.TestCase):
    def test_trailing_newline(self):
        self.assertEqual(split_lines("a\nb\n"), ["a", "b"])
        self.assertEqual(split_lines("a\nb"), ["a", "b"])
        self.assertEqual(split_lines(""), [])
        self.assertEqual(split_lines("\n"), [""])


class TestCompute(unittest.TestCase):
    def test_identical(self):
        r = compute_diff("a\nb\n", "a\nb\n")
        self.assertTrue(r.identical)
        self.assertEqual(r.count, 0)
        self.assertEqual(summary(r), "Keine Unterschiede")

    def test_kinds_and_alignment(self):
        r = compute_diff("a\nb\nc\nd\n", "a\nB\nc\nd\nneu\n")
        kinds = [row.kind for row in r.rows]
        self.assertEqual(kinds, ["equal", "replace", "equal", "equal", "insert"])
        self.assertEqual((r.changed, r.added, r.removed), (1, 1, 0))
        self.assertEqual(r.hunks, [(1, 2), (4, 5)])
        last = r.rows[-1]
        self.assertIsNone(last.left_no)
        self.assertEqual((last.right_no, last.right), (5, "neu"))
        self.assertIn("2 Unterschiede", summary(r))

    def test_delete_and_line_numbers(self):
        r = compute_diff(["x", "weg", "y"], ["x", "y"])
        self.assertEqual([row.kind for row in r.rows], ["equal", "delete", "equal"])
        self.assertEqual(r.rows[1].left_no, 2)
        self.assertEqual(r.rows[2].left_no, 3)
        self.assertEqual(r.rows[2].right_no, 2)
        self.assertEqual(r.removed, 1)
        self.assertEqual(summary(r), "1 Unterschied – Zeilen: 0 geändert, 0 hinzugefügt, 1 entfernt")

    def test_replace_block_uneven(self):
        r = compute_diff("a\n1\n2\nz\n", "a\nX\nz\n")
        self.assertEqual([row.kind for row in r.rows], ["equal", "replace", "delete", "equal"])
        self.assertEqual(r.count, 1)

    def test_ignore_whitespace(self):
        a, b = "if x:\n    return  1\n", "if x:\n\treturn 1   \n"
        self.assertEqual(compute_diff(a, b).count, 1)
        r = compute_diff(a, b, DiffOptions(ignore_ws=True))
        self.assertTrue(r.identical)
        self.assertEqual(r.rows[1].left, "    return  1")   # Original wird angezeigt

    def test_ignore_case(self):
        self.assertEqual(compute_diff("Hallo Welt", "hallo WELT").count, 1)
        self.assertTrue(compute_diff("Hallo Welt", "hallo WELT", DiffOptions(ignore_case=True)).identical)

    def test_large_input_fast(self):
        import time
        a = [f"Zeile {i}" for i in range(20000)]
        b = list(a)
        b[100] = "geändert"
        del b[5000]
        b.insert(15000, "neu")
        t = time.time()
        r = compute_diff(a, b)
        self.assertLess(time.time() - t, 5)
        self.assertEqual(r.count, 3)


class TestInline(unittest.TestCase):
    def test_word_difference(self):
        sa, sb = inline_spans("der Hund bellt", "der Hund schläft")
        self.assertEqual(["der Hund bellt"[x:y] for x, y in sa], ["bellt"])
        self.assertEqual(["der Hund schläft"[x:y] for x, y in sb], ["schläft"])

    def test_character_difference_in_similar_word(self):
        a, b = "die Katze schläft", "die Kater schläft"
        sa, sb = inline_spans(a, b)
        self.assertEqual([a[x:y] for x, y in sa], ["z"])
        self.assertEqual([b[x:y] for x, y in sb], ["r"])

    def test_number_change(self):
        a, b = 'timeout = 30', 'timeout = 45'
        sa, sb = inline_spans(a, b)
        self.assertEqual([a[x:y] for x, y in sa], ["30"])
        self.assertEqual([b[x:y] for x, y in sb], ["45"])

    def test_added_word(self):
        a, b = "eins drei", "eins zwei drei"
        sa, sb = inline_spans(a, b)
        self.assertEqual(sa, [])
        self.assertEqual(b[sb[0][0]:sb[0][1]].strip(), "zwei")

    def test_ignore_options_inline(self):
        self.assertEqual(inline_spans("A  b", "a b", DiffOptions(True, True)), ([], []))

    def test_replace_rows_have_spans(self):
        r = compute_diff("x = 1\n", "x = 2\n")
        self.assertEqual(r.rows[0].left_spans, [(4, 5)])
        self.assertEqual(r.rows[0].right_spans, [(4, 5)])

    def test_umlauts_and_emoji(self):
        a, b = "Grüße 😀 an alle", "Grüße 😀 an viele"
        sa, sb = inline_spans(a, b)
        self.assertEqual(b[sb[0][0]:sb[0][1]], "viele")


class TestNavigation(unittest.TestCase):
    H = [(2, 3), (10, 12), (20, 21)]

    def test_forward_and_wrap(self):
        self.assertEqual(next_hunk(self.H, -1), 0)
        self.assertEqual(next_hunk(self.H, 2), 1)
        self.assertEqual(next_hunk(self.H, 10), 2)
        self.assertEqual(next_hunk(self.H, 20), 0)   # am Ende: wieder von vorn

    def test_backward_and_wrap(self):
        self.assertEqual(next_hunk(self.H, 20, True), 1)
        self.assertEqual(next_hunk(self.H, 10, True), 0)
        self.assertEqual(next_hunk(self.H, 2, True), 2)   # am Anfang: zum letzten

    def test_empty(self):
        self.assertIsNone(next_hunk([], 0))


if __name__ == "__main__":
    unittest.main()
