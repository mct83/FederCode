# -*- coding: utf-8 -*-
"""Sprache Deutsch/Englisch: jeder Text hat eine Übersetzung (ohne Fenster, läuft überall)."""
import re
import unittest

from federcode_app import i18n
from federcode_app.file_io import ENCODINGS
from federcode_app.i18n import N_, keys_text, tr
from federcode_app.i18n_en import EN
from federcode_app.platform_keys import mac_symbols
from tests.i18n_scan import collect_texts

PLACEHOLDER = re.compile(r"\{(\w+)\}")


class TestTranslations(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("de")

    def test_every_text_has_an_english_entry(self):
        missing = [f"{where}: {text!r}" for text, where in collect_texts().items()
                   if text not in EN]
        self.assertEqual(missing, [], "Diese Texte haben keine englische Übersetzung (i18n_en_*.py)")

    def test_placeholders_match(self):
        bad = [text for text, eng in EN.items()
               if set(PLACEHOLDER.findall(text)) != set(PLACEHOLDER.findall(eng))]
        self.assertEqual(bad, [], "Platzhalter {…} müssen in beiden Sprachen gleich sein")

    def test_no_empty_or_stale_entries(self):
        self.assertTrue(all(v.strip() for v in EN.values()))
        used = set(collect_texts())
        # Einträge ohne Verwendung dürfen nur dynamische Texte sein (Tabellen, Kodierungen …)
        stale = [k for k in EN if k not in used][:200]
        self.assertLess(len(stale), 80, f"viele ungenutzte Übersetzungen: {stale[:10]}")

    def test_dynamic_texts_are_translated(self):
        for label in (v[2] for v in ENCODINGS.values()):
            if " mit " in label:                 # nur Bezeichnungen mit deutschen Wörtern
                self.assertIn(label, EN, label)
        self.assertIn("Keine Färbung", EN)

    def test_default_is_german_and_switch(self):
        i18n.set_language("de")
        self.assertEqual(tr("Datei"), "Datei")
        i18n.set_language("en")
        self.assertEqual(tr("Datei"), "File")
        self.assertEqual(i18n.get_language(), "en")

    def test_unknown_language_falls_back_to_german(self):
        self.assertEqual(i18n.set_language("fr"), "de")

    def test_unknown_text_falls_back(self):
        i18n.set_language("en")
        self.assertEqual(tr("Gibt es nicht 123"), "Gibt es nicht 123")

    def test_values_are_formatted_in_both_languages(self):
        for lang in ("de", "en"):
            i18n.set_language(lang)
            self.assertIn("7", tr("{n} Treffer", n=7))
        self.assertEqual(N_("Datei"), "Datei")    # N_ übersetzt nie selbst

    def test_braces_without_values_stay(self):
        i18n.set_language("en")
        self.assertIn("{}", tr("Alle Klammern (), [], {} passen zusammen."))

    def test_keys_text_and_mac_symbols(self):
        i18n.set_language("de")
        self.assertEqual(keys_text("Strg+Umschalt+P"), "Strg+Umschalt+P")
        i18n.set_language("en")
        self.assertEqual(keys_text("Strg+Umschalt+P"), "Ctrl+Shift+P")
        self.assertEqual(mac_symbols("Strg+Umschalt+P"), mac_symbols("Ctrl+Shift+P"))
        self.assertIn("⌘", mac_symbols("Ctrl+S"))
        self.assertIn("⇧", mac_symbols("Shift+F3"))


if __name__ == "__main__":
    unittest.main()
