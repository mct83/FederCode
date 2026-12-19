# -*- coding: utf-8 -*-
"""Deterministische Tests für FederCode 3.3.0 (Features 1–6: CSV, Vorlagen, Diff, Generatoren, Regex, Anonymisierer)."""
import re
import unittest

from federcode_app.anonymizer import PrivacyAnonymizer
from federcode_app.csv_tools import (
    column_stats, detect_delimiter, format_stats_report, sort_table, to_markdown_table,
)
from federcode_app.generators import (
    compute_hash, current_iso_timestamp, current_unix_timestamp,
    generate_password, generate_uuid,
)
from federcode_app.regex_tester import (
    REGEX_TAG, find_regex_matches, open_regex_tester, preview_regex_replace,
)
from federcode_app.templates import TEMPLATE_ORDER, render_template
from tests.gui_base import GuiTestCase


class TestCsvTools(unittest.TestCase):
    def test_detect_delimiter(self):
        self.assertEqual(detect_delimiter("a,b,c\n1,2,3"), ",")
        self.assertEqual(detect_delimiter("a;b;c\n1;2;3"), ";")
        self.assertEqual(detect_delimiter("a\tb\tc\n1\t2\t3"), "\t")

    def test_to_markdown_table(self):
        md = to_markdown_table("Name;Preis\nApfel;1,50\nBirne;2,00")
        lines = md.splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith("| Name"))
        self.assertIn("---", lines[1])
        self.assertIn("Apfel", lines[2])

    def test_sort_table_numeric_german_comma(self):
        src = "Artikel;Preis\nA;10,50\nB;2,25\nC;100,00"
        asc = sort_table(src, col_index=1, numeric=True, descending=False, has_header=True)
        rows = asc.splitlines()
        self.assertEqual(rows[0], "Artikel;Preis")
        self.assertTrue(rows[1].startswith("B;"))
        self.assertTrue(rows[2].startswith("A;"))
        self.assertTrue(rows[3].startswith("C;"))

        desc = sort_table(src, col_index=1, numeric=True, descending=True, has_header=True)
        self.assertTrue(desc.splitlines()[1].startswith("C;"))

    def test_column_stats_and_report(self):
        src = "Name;Menge;Preis\nA;2;10,50\nB;4;20,50\nC;6;30,00"
        stats = column_stats(src, has_header=True)
        self.assertEqual(len(stats), 2)
        self.assertEqual(stats[0]["name"], "Menge")
        self.assertAlmostEqual(stats[0]["sum"], 12.0)
        self.assertAlmostEqual(stats[0]["avg"], 4.0)
        self.assertAlmostEqual(stats[1]["sum"], 61.0)
        rep = format_stats_report(stats)
        self.assertIn("Menge", rep)
        self.assertIn("Preis", rep)


class TestTemplatesLogic(unittest.TestCase):
    def test_all_templates_render_structure(self):
        for kind in TEMPLATE_ORDER:
            out = render_template(kind)
            self.assertTrue(out.strip(), kind)
        self.assertIn("---", render_template("yaml"))
        self.assertIn("<!DOCTYPE html>", render_template("html"))
        self.assertIn("<html lang=\"de\">", render_template("html"))
        self.assertIn("Name;Kategorie;Menge;Preis", render_template("csv"))


class TestGenerators(unittest.TestCase):
    def test_password_generation(self):
        pw = generate_password(length=20, upper=True, lower=True, digits=True, symbols=True)
        self.assertEqual(len(pw), 20)
        self.assertTrue(any(c.isupper() for c in pw))
        self.assertTrue(any(c.islower() for c in pw))
        self.assertTrue(any(c.isdigit() for c in pw))

    def test_uuid_hashes_and_timestamps(self):
        u = generate_uuid()
        self.assertRegex(u, r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
        self.assertEqual(
            compute_hash("abc", "sha256"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )
        self.assertEqual(compute_hash("abc", "md5"), "900150983cd24fb0d6963f7d28e17f72")
        self.assertTrue(current_unix_timestamp().isdigit())
        self.assertIn("T", current_iso_timestamp())


class TestRegexLogic(unittest.TestCase):
    def test_find_and_replace_preview(self):
        txt = "Zeile 1: foo 123\nZeile 2: FOO 456"
        m = find_regex_matches(txt, r"foo\s+(\d+)", ignorecase=True)
        self.assertEqual(len(m), 2)
        self.assertEqual(m[0][0], 1)
        self.assertEqual(m[1][0], 2)
        replaced, n = preview_regex_replace(txt, r"\d+", "NUM")
        self.assertEqual(n, 4)
        self.assertIn("NUM", replaced)
        self.assertNotIn("123", replaced)


class TestPrivacyAnonymizer(unittest.TestCase):
    def test_anonymize_and_deanonymize_roundtrip(self):
        anon = PrivacyAnonymizer()
        src = (
            "Hallo Herr Max Mustermann, bitte sende an max@example.de und max@example.de.\n"
            "IBAN: DE89 3704 0044 0532 0130 00, Server: 192.168.188.2 und 2001:db8::1.\n"
            "Kontakt: Sabine Test."
        )
        masked, counts = anon.anonymize(src, custom_names=["Sabine Test"])
        self.assertEqual(counts["EMAIL"], 2)
        self.assertEqual(counts["IBAN"], 1)
        self.assertEqual(counts["IP"], 2)
        self.assertGreaterEqual(counts["NAME"], 2)
        self.assertIn("[EMAIL_1]", masked)
        self.assertNotIn("max@example.de", masked)
        self.assertNotIn("DE89 3704", masked)
        self.assertNotIn("192.168.188.2", masked)
        self.assertNotIn("Sabine Test", masked)

        # Simulierte KI-Antwort mit Platzhaltern zurücktauschen
        restored, n = anon.deanonymize(masked)
        self.assertGreater(n, 0)
        self.assertEqual(restored, src)


class TestV33GuiTools(GuiTestCase):
    def test_auto_template_on_new_file_and_tab(self):
        self.app.settings["auto_template_on_new"] = True
        self.app.settings["default_new_template"] = "yaml"
        self.app.new_file()
        self.pump(40)
        self.assertIn("name: beispiel-projekt", self.content())
        self.assertFalse(self.app.dirty)

        self.app.new_tab()
        self.pump(40)
        self.assertIn("name: beispiel-projekt", self.content())
        self.app.settings["auto_template_on_new"] = False

    def test_compare_open_tabs_and_clipboard(self):
        self.app.text.insert("1.0", "Zeile A\nZeile B\n")
        self.app.new_tab()
        self.app.text.insert("1.0", "Zeile A\nZeile C\n")
        self.pump(40)
        win = self.app.compare_open_tabs(left_idx=0, right_idx=1)
        self.pump(60)
        self.assertIsNotNone(win)
        self.assertFalse(win.result.identical)
        win.refresh(reload=True)
        win.destroy()

        cwin = self.app.compare_with_clipboard(clipboard_text="Zeile A\nZeile D\n")
        self.pump(60)
        self.assertIsNotNone(cwin)
        self.assertFalse(cwin.result.identical)
        cwin.destroy()
        self.pump(40)

    def test_regex_dialog_highlights_and_cleans_up(self):
        self.app.text.insert("1.0", "alpha 10 beta 20")
        win = open_regex_tester(self.app)
        self.pump(50)
        # Muster im Entry setzen
        entries = [w for w in win.winfo_children()[0].winfo_children() if w.winfo_class() == "Entry"]
        entries[0].insert(0, r"\d+")
        self.pump(50)
        self.assertTrue(self.app.text.tag_ranges(REGEX_TAG))
        win.event_generate("<Escape>")
        self.pump(50)
        self.assertEqual(self.app.text.tag_ranges(REGEX_TAG), ())


if __name__ == "__main__":
    unittest.main()
