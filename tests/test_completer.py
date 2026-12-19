# -*- coding: utf-8 -*-
"""Tests für completer.py und completion_data.py (reine Logik, ohne GUI)."""
import unittest

from federcode_app import completer, completion_data
from federcode_app.languages import LANGUAGES


class TestWordPrefix(unittest.TestCase):
    def test_last_word_only(self):
        self.assertEqual(completer.word_prefix("def meu"), "meu")
        self.assertEqual(completer.word_prefix("self.te"), "te")
        self.assertEqual(completer.word_prefix(""), "")
        self.assertEqual(completer.word_prefix("abc ("), "")   # Klammer stoppt das Wort
        self.assertEqual(completer.word_prefix("x = 12ab"), "12ab")
        # Bindestriche in CSS und PowerShell (2.4.1), in Python weiter getrennt
        self.assertEqual(completer.word_prefix("  background-c", "css"), "background-c")
        self.assertEqual(completer.word_prefix("if ($a -e", "powershell"), "-e")
        self.assertEqual(completer.word_prefix("x-pr", "python"), "pr")


class TestDocData(unittest.TestCase):
    def test_doc_words_filters_and_sorts(self):
        words = completer.doc_words("banana Apple banana a Bb zebra")
        self.assertEqual(words, tuple(sorted({"banana", "Apple", "Bb", "zebra"},
                                             key=str.lower)))
        self.assertNotIn("a", words)          # ein Zeichen ist zu kurz

    def test_json_keys_detected(self):
        text = '{"name": 1, "alpine": true, "name": 2}'
        self.assertEqual(completer.json_doc_keys(text), ("name", "alpine"))

    def test_json_keys_with_escapes_and_noise(self):
        text = 'vorher {"a\\"b": 1} nachher "kein schlüssel" '
        self.assertEqual(completer.json_doc_keys(text), ('a"b',))


class TestSuggest(unittest.TestCase):
    def test_language_words_come_first(self):
        items = completer.suggest("pri", "python", doc_words=("private",))
        self.assertIn(("print", "builtin", "print"), items)
        kinds = [art for _t, art, _a in items]
        self.assertLess(kinds.index("builtin"), kinds.index("doc"))

    def test_exact_typing_is_hidden(self):
        items = completer.suggest("print", "python")
        self.assertNotIn(("print", "builtin", "print"), items)

    def test_snippet_survives_exact_name(self):
        # „def“ ist Schlüsselwort und Snippet – das Snippet bleibt erhalten,
        # das gleichnamige Schlüsselwort entfällt (es steht schon im Text)
        items = completer.suggest("def", "python")
        arts = [art for _t, art, _a in items]
        self.assertIn("snippet", arts)
        self.assertNotIn("kw", arts)

    def test_snippets_are_marked_with_ellipsis(self):
        items = completer.suggest("fo", "python")
        snippet_items = [(t, a, an) for t, a, an in items if a == "snippet"]
        self.assertTrue(snippet_items)
        for _t, _a, anzeige in snippet_items:
            self.assertTrue(anzeige.endswith(" …"))

    def test_limit_is_respected(self):
        items = completer.suggest("a", "python", limit=3)
        self.assertLessEqual(len(items), 3)

    def test_json_keys_beat_everything(self):
        items = completer.suggest("na", "json", json_keys=("name",),
                                  doc_words=("nase",))
        self.assertEqual(items[0], ("name", "jsonkey", "name"))

    def test_unknown_language_does_not_crash(self):
        self.assertIsInstance(completer.suggest("x", "es-unbekannt"), list)

    def test_prefix_filtering(self):
        items = completer.suggest("ze", "python")
        for einfuege, _art, _anzeige in items:
            self.assertTrue(einfuege.lower().startswith("ze"))


class TestDataIntegrity(unittest.TestCase):
    def test_language_keys_are_known(self):
        for key in completion_data.LANG_WORDS:
            self.assertIn(key, LANGUAGES, f"Unbekannter Sprachschlüssel: {key}")
        for key in completion_data.SNIPPETS:
            self.assertIn(key, LANGUAGES, f"Unbekannter Sprachschlüssel: {key}")

    def test_word_entries_are_wellformed(self):
        for lang, entries in completion_data.LANG_WORDS.items():
            words = [w for w, _art in entries]
            self.assertEqual(len(words), len(set(words)), f"{lang}: doppelte Wörter")
            for word, art in entries:
                self.assertTrue(word, f"{lang}: leeres Wort")
                self.assertIn(art, ("kw", "builtin"), f"{lang}: unbekannte Art {art}")

    def test_snippets_have_exactly_one_target(self):
        for lang, snippets in completion_data.SNIPPETS.items():
            for name, text in snippets:
                self.assertTrue(name)
                self.assertEqual(text.count("{|}"), 1,
                                 f"{lang}/{name}: genau ein {{|}}-Ziel erwartet")

    def test_every_language_has_words(self):
        # Jede Sprache mit Färbung außer plain/csv/log/… sollte Wörter anbieten,
        # die hier Pflege kostet (html/xml/css/… explizit auscompletion_data)
        for key in ("python", "javascript", "c", "csharp", "java", "php", "sql",
                    "powershell", "batch", "shell", "json", "html", "xml", "css"):
            self.assertTrue(completion_data.LANG_WORDS.get(key), f"{key}: keine Wörter")

    def test_keyword_lists_carry_words(self):
        # completion_data leitet aus keywords.py ab – dort müssen die Wörter hängen
        from federcode_app import keywords
        self.assertEqual(list(keywords.PY_KW.words)[:3], ["and", "as", "assert"])
        self.assertIn("print", list(keywords.PY_BUILTIN.words))

    def test_shell_if_snippet_has_valid_brackets(self):
        shell_if = dict(completion_data.SNIPPETS["shell"])["if"]
        self.assertIn("[[ ", shell_if)
        self.assertIn(" ]]; then", shell_if)
        self.assertNotIn("]]]", shell_if)

    def test_css_and_powershell_hyphen_suggestions(self):
        css = [t for t, _a, _d in completer.suggest("background-c", "css")]
        self.assertIn("background-color", css)
        ps = [t for t, _a, _d in completer.suggest("-e", "powershell")]
        self.assertIn("-eq", ps)


if __name__ == "__main__":
    unittest.main()