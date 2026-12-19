# -*- coding: utf-8 -*-
"""Rechtschreibprüfung: Auswahl der Textteile, Backends, Selbsttest-Prozess und Editor
(mit der eingebauten Mini-Wortliste statt Windows: FEDERCODE_SPELL_FAKE=1)."""
import json
import os
import sys
import unittest
from unittest import mock

from federcode_app import spell_actions, spell_selftest
from federcode_app.spell_backend import (CombinedChecker, FakeSpellChecker, check_lines,
                                         mask_text, mode_languages, open_checker, skip_word)
from tests.gui_base import GuiTestCase


class TestBackend(unittest.TestCase):
    def test_python_only_comments_and_strings(self):
        text = 'wort = "Ein Fehlr"  # Kommentr hier\nprint(wort)'
        masked = mask_text(text, "python")
        self.assertEqual(len(masked), len(text))
        self.assertIn("Fehlr", masked)
        self.assertIn("Kommentr", masked)
        self.assertNotIn("print", masked)
        self.assertNotIn("wort =", masked)
        self.assertEqual(masked.count("\n"), 1)

    def test_prose_checks_all_but_code_and_links(self):
        md = "Ein Tesst mit `codeWort` und https://example.com/xyz und a@b.de"
        masked = mask_text(md, "markdown")
        self.assertIn("Tesst", masked)
        for gone in ("codeWort", "example", "a@b.de"):
            self.assertNotIn(gone, masked)
        self.assertEqual(mask_text("Hallo Wlt", None), "Hallo Wlt")

    def test_escapes_and_placeholders_hidden(self):
        masked = mask_text('x = "\\nHallo {name} %s"', "python")
        self.assertNotIn("nHallo", masked)
        self.assertNotIn("name", masked)

    def test_skip_word(self):
        for w in ("userName", "abc1", "my_var", "x"):
            self.assertTrue(skip_word(w), w)
        for w in ("Hallo", "ÄRGER", "Straße"):
            self.assertFalse(skip_word(w), w)

    def test_check_lines_and_cache(self):
        checker = FakeSpellChecker("de-DE")
        calls = []
        orig = checker.check
        checker.check = lambda t: (calls.append(t), orig(t))[1]
        cache = {}
        text = "Hallo Wlt\n\nhallo welt\nHallo Wlt"
        hits = check_lines(checker, text, cache)
        self.assertEqual([(p, w) for p, _n, w, _a, _r in hits], [(6, "Wlt"), (28, "Wlt")])
        self.assertEqual(len(calls), 2)          # gleiche Zeile nur einmal, Leerzeile nie
        check_lines(checker, text, cache)
        self.assertEqual(len(calls), 2)

    def test_combined_only_if_wrong_in_both(self):
        both = CombinedChecker([FakeSpellChecker("de-DE"), FakeSpellChecker("en-US")])
        hits = both.check("hallo world Tesst")
        self.assertEqual([(s, n) for s, n, _a, _r in hits], [(12, 5)])
        self.assertIn("Test", both.suggest("Tesst"))
        both.add("Tesst")
        self.assertEqual(both.check("Tesst"), [])

    def test_open_checker_modes(self):
        self.assertEqual(mode_languages("de-DE+en-US"), ["de-DE", "en-US"])
        self.assertEqual(mode_languages("xx"), ["de-DE"])
        checker, used, missing = open_checker("de-DE+en-US", fake=True, available=["en-US"])
        self.assertEqual((used, missing), (["en-US"], ["de-DE"]))
        self.assertIsInstance(checker, FakeSpellChecker)
        self.assertEqual(open_checker("de-DE", fake=True, available=[])[0], None)


class TestSelftest(unittest.TestCase):
    def test_fake_selftest_in_subprocess(self):
        res = spell_selftest.run_selftest(fake=True, timeout=60)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["languages"], ["de-DE", "en-US"])

    def test_crashing_child_is_a_failure(self):
        res = spell_selftest.run_selftest(
            command=lambda out: [sys.executable, "-c", "import os; os.abort()"])
        self.assertFalse(res["ok"])
        self.assertIn("abgestürzt", res["error"])

    def test_timeout_is_a_failure(self):
        res = spell_selftest.run_selftest(
            timeout=1, command=lambda out: [sys.executable, "-c", "import time; time.sleep(10)"])
        self.assertEqual(res, {"ok": False, "languages": [], "error": "Zeitüberschreitung"})

    def test_child_writes_json(self):
        out = os.path.join(os.path.dirname(__file__), "_selftest_tmp.json")
        try:
            self.assertEqual(spell_selftest.child_main([out, "--fake"]), 0)
            with open(out, encoding="utf-8") as f:
                self.assertTrue(json.load(f)["ok"])
        finally:
            os.remove(out)

    def test_command_line(self):
        cmd = spell_selftest.selftest_command("x.json", fake=True)
        self.assertEqual(cmd[-3:], ["--spell-selftest", "x.json", "--fake"])
        self.assertTrue(cmd[1].endswith("federcode.py"))
        with mock.patch.object(sys, "frozen", True, create=True):
            self.assertEqual(spell_selftest.selftest_command("x.json")[0], sys.executable)
            self.assertEqual(len(spell_selftest.selftest_command("x.json")), 3)


class SpellGui(GuiTestCase):
    def setUp(self):
        self.fake_env = mock.patch.dict(os.environ, {spell_actions.FAKE_ENV: "1"})
        self.fake_env.start()
        super().setUp()

    def tearDown(self):
        super().tearDown()
        self.fake_env.stop()

    def errors(self):
        r = self.text.tag_ranges(spell_actions.SPELL_TAG)
        return [self.text.get(r[i], r[i + 1]) for i in range(0, len(r), 2)]

    def enable(self, text="Hallo Wlt, das ist ein Tesst."):
        self.text.insert("1.0", text)
        self.app.toggle_spell()
        self.pump(spell_actions.SPELL_DELAY + 150)


class TestSpellGui(SpellGui):
    def test_toggle_underlines_and_saves(self):
        self.assertTrue(self.app.statusbar.lbl_spell.winfo_manager())
        self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC ✗")
        self.enable()
        self.assertEqual(self.errors(), ["Wlt", "Tesst"])
        self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC ✓ DE")
        self.assertTrue(self.app.vars["spellcheck"].get())
        from federcode_app.settings import load_settings
        self.assertTrue(load_settings()["spellcheck"])
        self.app.toggle_spell()
        self.assertEqual(self.errors(), [])
        self.assertFalse(load_settings()["spellcheck"])

    def test_typing_rechecks_after_delay(self):
        self.enable("Hallo welt")
        self.assertEqual(self.errors(), [])
        self.text.insert("end", " Fehlr")
        self.pump(spell_actions.SPELL_DELAY + 150)
        self.assertEqual(self.errors(), ["Fehlr"])

    def test_code_only_comments_and_strings(self):
        self.app.manual_lang = "python"
        self.app.update_language()
        self.enable('Wlt = "Hallo Fehlr"  # ein Tesst\n')
        self.assertEqual(self.errors(), ["Fehlr", "Tesst"])

    def test_context_menu_suggestion_replaces_in_one_undo_step(self):
        self.enable()
        import tkinter as tk
        menu = tk.Menu(self.root, tearoff=0)
        self.assertTrue(self.app.add_spell_menu_items(menu, "1.24"))
        labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
                  if menu.type(i) == "command"]
        self.assertEqual(labels[0], "Test")
        self.assertTrue(any("Wörterbuch" in lb for lb in labels))
        menu.invoke(0)
        self.assertEqual(self.content(), "Hallo Wlt, das ist ein Test.")
        self.app.undo()
        self.assertEqual(self.content(), "Hallo Wlt, das ist ein Tesst.")
        self.assertFalse(self.app.add_spell_menu_items(tk.Menu(self.root), "1.1"))

    def test_add_and_ignore(self):
        self.enable()
        self.app._spell_learn("Wlt", add=True)
        self.app._spell_learn("Tesst", add=False)
        self.pump(150)
        self.assertEqual(self.errors(), [])

    def test_language_switch(self):
        self.enable("hello world Tesst")
        self.assertEqual(self.errors(), ["hello", "world", "Tesst"])
        self.app.set_spell_mode("de-DE+en-US")
        self.pump(150)
        self.assertEqual(self.errors(), ["Tesst"])
        self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC ✓ DE+EN")
        self.assertEqual(self.app.vars["spell_lang"].get(), "de-DE+en-US")
        self.app.settings["spell_lang"] = "en-US"      # z. B. aus dem Einstellungsdialog
        self.app.apply_all_settings()
        self.assertEqual(self.app.vars["spell_lang"].get(), "en-US")
        self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC ✓ EN")

    def test_exception_disables_and_logs(self):
        self.enable()
        self.app._spell["checker"].check = mock.Mock(side_effect=RuntimeError("kaputt"))
        self.app._spell["cache"] = {}
        self.app.run_spell()
        self.assertIsNone(self.app._spell["checker"])
        self.assertEqual(self.errors(), [])
        self.assertIn("kaputt", self.app.statusbar.lbl_fmt.cget("text"))
        from federcode_app import crash_guard
        with open(crash_guard.crash_log_path(), encoding="utf-8") as f:
            self.assertIn("kaputt", f.read())

    def test_reset_turns_off(self):
        self.enable()
        with mock.patch("federcode_app.language_actions.messagebox.askyesno", return_value=True):
            self.app.reset_all_settings()
        self.assertIsNone(self.app._spell["checker"])
        self.assertFalse(self.app.settings["spellcheck"])
        self.assertEqual(self.app.settings["spell_lang"], "de-DE")

    def test_context_menu_full_flow(self):
        self.enable()
        with mock.patch("tkinter.Menu.tk_popup"):
            self.app.show_context_menu(mock.Mock(x_root=1, y_root=1, x=1, y=1))


class TestSelftestFlow(SpellGui):
    """Wie unter Windows: erster Start mit Selbsttest (hier gefälscht)."""

    def run_flow(self, result):
        with mock.patch.object(spell_actions, "spell_fake", return_value=False), \
                mock.patch.object(spell_actions.SpellActions, "spell_available",
                                  lambda self: True), \
                mock.patch.object(spell_selftest, "run_selftest", return_value=result), \
                mock.patch.object(spell_actions, "open_checker",
                                  side_effect=lambda m, fake, available: open_checker(
                                      m, True, available)):
            self.text.insert("1.0", "Hallo Wlt")
            self.app.toggle_spell()
            self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC …")
            self.pump(spell_actions.SPELL_DELAY + 500)

    def test_selftest_ok(self):
        self.run_flow({"ok": True, "languages": ["de-DE"], "error": ""})
        self.assertIsNotNone(self.app._spell["checker"])
        self.assertTrue(self.app.settings["spell_selftest_ok"].endswith("|de-DE"))
        self.assertEqual(self.errors(), ["Wlt"])

    def test_selftest_failure_keeps_it_off(self):
        self.run_flow({"ok": False, "languages": [], "error": "Testprozess abgestürzt"})
        self.assertIsNone(self.app._spell["checker"])
        self.assertFalse(self.app.settings["spellcheck"])
        self.assertIn("Selbsttest", self.app.statusbar.lbl_fmt.cget("text"))
        self.assertEqual(self.app.statusbar.lbl_spell.cget("text"), "ABC ✗")


class TestHiddenWithoutWindows(GuiTestCase):
    @unittest.skipIf(sys.platform == "win32", "nur ohne Windows")
    def test_hidden(self):
        self.assertEqual(self.app.statusbar.lbl_spell.winfo_manager(), "")
        self.assertEqual(self.app.statusbar.lbl_mic.winfo_manager(), "")
        self.app.toggle_spell()
        self.assertIn("Windows", self.app.statusbar.lbl_fmt.cget("text"))


if __name__ == "__main__":
    unittest.main()
