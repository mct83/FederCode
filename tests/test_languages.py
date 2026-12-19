# -*- coding: utf-8 -*-
"""Tests für languages.py, highlight.tokenize und langdetect.py."""
import re
import unittest

from federcode_app.highlight import tokenize
from federcode_app.langdetect import detect_language
from federcode_app.languages import LANG_ORDER, LANGUAGES
from federcode_app.themes import SYN_TAGS, THEMES


def tags_of(text, lang):
    return {(tag, text[s:e]) for tag, s, e in tokenize(text, lang)}


class TestRules(unittest.TestCase):
    def test_rules_compile_without_groups(self):
        for key, lang in LANGUAGES.items():
            for rule in lang["rules"]:
                rx = re.compile(rule[1], re.MULTILINE)
                self.assertEqual(rx.groups, 0, f"{key}: Regel hat Gruppen: {rule[1]}")
                if rule[0] is not None:
                    self.assertIn(rule[0], SYN_TAGS, f"{key}: unbekannter Tag {rule[0]}")
                if len(rule) > 2:
                    self.assertIn(rule[2], LANGUAGES)

    def test_theme_colors_complete(self):
        for name, theme in THEMES.items():
            for tag in SYN_TAGS:
                self.assertIn(tag, theme, f"Theme {name}: Farbe für {tag} fehlt")

    def test_all_dropdown_languages_have_label(self):
        for key in LANG_ORDER:
            self.assertTrue(LANGUAGES[key]["label"])

    def test_no_overlaps(self):
        sample = '<div a="1"><script>var x = "//"; // k\n</script></div>'
        toks = tokenize(sample, "html")
        for (_t1, _s1, e1), (_t2, s2, _e2) in zip(toks, toks[1:]):
            self.assertLessEqual(e1, s2)


class TestTokens(unittest.TestCase):
    def test_python(self):
        t = tags_of('def f():\n    x = "if" # kommentar\n    return None', "python")
        self.assertIn(("syn_keyword", "def"), t)
        self.assertIn(("syn_string", '"if"'), t)
        self.assertNotIn(("syn_keyword", "if"), t)  # "if" im String ist kein Schlüsselwort
        self.assertIn(("syn_comment", "# kommentar"), t)

    def test_js_url_in_string_is_not_comment(self):
        t = tags_of('var u = "http://x.de"; // echt', "javascript")
        self.assertIn(("syn_string", '"http://x.de"'), t)
        self.assertIn(("syn_comment", "// echt"), t)

    def test_html_script_and_style(self):
        t = tags_of('<p id="a">x</p><style>p { color: red; }</style><script>let a = 1;</script>',
                    "html")
        self.assertIn(("syn_attr", "id"), t)
        self.assertIn(("syn_key", "color"), t)
        self.assertIn(("syn_keyword", "let"), t)

    def test_new_languages(self):
        cases = {
            "xml": ('<?xml version="1.0"?><svg width="10"/>', ("syn_attr", "width")),
            "yaml": ("name: Basti\n# Kommentar", ("syn_key", "name")),
            "ini": ("[Abschnitt]\nwert=1 ; x", ("syn_section", "[Abschnitt]")),
            "toml": ('[tool]\nname = "x"', ("syn_string", '"x"')),
            "sql": ("SELECT * FROM t -- k", ("syn_keyword", "FROM")),
            "powershell": ("$x = Get-ChildItem -Path C:\\ # k", ("syn_builtin", "Get-ChildItem")),
            "batch": ("@echo off\nREM Kommentar\nset X=%PATH%", ("syn_var", "%PATH%")),
            "shell": ('#!/bin/bash\necho "$HOME"', ("syn_builtin", "echo")),
            "php": ('<p><?php echo $name; ?></p>', ("syn_var", "$name")),
            "csharp": ('public class A { string s = @"C:\\x"; }', ("syn_string", '@"C:\\x"')),
            "c": ('#include <stdio.h>\nint main() { return 0; }', ("syn_keyword", "return")),
            "log": ("2026-12-10 10:00:01 ERROR Verbindung weg\nINFO ok",
                    ("syn_error", "2026-12-10 10:00:01 ERROR Verbindung weg")),
            "reg": ('Windows Registry Editor Version 5.00\n[HKEY_CURRENT_USER\\X]\n"A"=dword:00000001',
                    ("syn_key", '"A"')),
            "markdown": ("# Titel\n```\ncode\n```\n- [x] fertig", ("syn_heading", "# Titel")),
            "json": ('{"a": [1, true, null]}', ("syn_key", '"a"')),
            "css": (".box { margin: 4px; }", ("syn_builtin", ".box")),
        }
        for lang, (text, expected) in cases.items():
            self.assertIn(expected, tags_of(text, lang), lang)


class TestDetect(unittest.TestCase):
    def test_extension(self):
        for name, lang in (("a.ps1", "powershell"), ("a.BAT", "batch"), ("a.yml", "yaml"),
                           ("a.svg", "xml"), ("a.cs", "csharp"), ("a.reg", "reg"),
                           ("a.log", "log"), ("Dockerfile", "shell"), ("a.toml", "toml")):
            self.assertEqual(detect_language(name, ""), lang, name)

    def test_content(self):
        cases = (("#!/usr/bin/env python3\nprint(1)", "python"),
                 ("#!/bin/bash\necho", "shell"), ('<?xml version="1.0"?><a/>', "xml"),
                 ("<!DOCTYPE html>\n<html>", "html"), ('\ufeff{"a": 1}', "json"),
                 ("@echo off\r\n", "batch"), ("<?php echo 1;", "php"),
                 ("2026-12-01 10:00 a\n2026-12-01 10:01 b\n2026-12-01 10:02 c", "log"),
                 ("Nur Text", "plain"), ("[kein json", "plain"))
        for text, lang in cases:
            self.assertEqual(detect_language("x.txt", text), lang, text)
            self.assertEqual(detect_language(None, text), lang, text)


if __name__ == "__main__":
    unittest.main()
