# -*- coding: utf-8 -*-
"""
test_v34_features.py – Unit- & GUI-Tests für alle Neuerungen in FederCode 3.4.0.

Zweck:     Prüft Window-Centering, Font-Cache, Tab-Modus AN/AUS (Strg+N / Strg+O),
           KI-Chat (Multi-Turn, -topmost, Hauptfenster-Übernahme), klickbare
           Code-Folding-Pfeile, Plug-in-/Werkzeug-Hilfe, Windows-System-Design &
           Titelleiste, Rechtsklick-Onlinesuche sowie _strip_outer_quotes.
Schnittstelle:
    unittest-Testklassen TestV34Unit, TestV34Gui.
"""

import io
import json
import unittest
from unittest import mock

from federcode_app import i18n, settings_tabs
from federcode_app.ai_chat import extract_code_or_text
from federcode_app.ai_client import build_chat_request
from federcode_app.external_tools import _strip_outer_quotes
from federcode_app.themes import get_theme, is_dark_theme
from federcode_app.tool_help_dialogs import (
    external_tools_help_text,
    open_external_tools_help,
    open_plugin_help,
    plugin_help_text,
)
from federcode_app.web_search import build_search_url, search_engine_short_name
from federcode_app.window_utils import center_window
from federcode_app.windows_theme import (
    apply_windows_titlebar,
    detect_system_theme,
    resolve_theme_name,
)
from tests.gui_base import GuiTestCase


class _FakeResp:
    def __init__(self, payload: dict):
        self._data = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestV34Unit(unittest.TestCase):
    def test_strip_outer_quotes(self):
        self.assertEqual(_strip_outer_quotes('"print(42)"'), "print(42)")
        self.assertEqual(_strip_outer_quotes("'hello world'"), "hello world")
        self.assertEqual(_strip_outer_quotes("plain"), "plain")
        self.assertEqual(_strip_outer_quotes('"mismatched\''), '"mismatched\'')

    def test_extract_code_or_text(self):
        fenced = "Hier ist der Code:\n```python\nx = 1\nprint(x)\n```\nFertig."
        self.assertEqual(extract_code_or_text(fenced), "x = 1\nprint(x)")
        self.assertEqual(extract_code_or_text("Nur normaler Text"), "Nur normaler Text")

    def test_build_chat_request_all_protocols(self):
        msgs = [
            {"role": "user", "content": "Hallo"},
            {"role": "assistant", "content": "Hi!"},
            {"role": "user", "content": "Hilf mir"},
        ]
        # OpenAI-compat
        p_oa = {"protocol": "openai_compat", "url": "http://localhost:8080/v1/chat/completions",
                "model": "qwen", "api_key": "", "system_prompt": "Du bist hilfreich."}
        _u, _h, body = build_chat_request(p_oa, msgs)
        self.assertEqual(len(body["messages"]), 4)
        self.assertEqual(body["messages"][0]["role"], "system")
        # Anthropic
        p_an = {"protocol": "anthropic", "url": "https://api.anthropic.com/v1/messages",
                "model": "claude-3", "api_key": "sk-test", "system_prompt": "Sys"}
        _u, _h, body = build_chat_request(p_an, msgs)
        self.assertEqual(len(body["messages"]), 3)
        self.assertEqual(body["system"], "Sys")
        # Gemini
        p_gm = {"protocol": "gemini", "url": "https://example.com/{model}:generateContent",
                "model": "gemini-2", "api_key": "key", "system_prompt": "Sys"}
        url, _h, body = build_chat_request(p_gm, msgs)
        self.assertIn("gemini-2", url)
        self.assertEqual(body["contents"][1]["role"], "model")

    def test_web_search_urls(self):
        self.assertEqual(
            build_search_url("Python tkinter", "google"),
            "https://www.google.com/search?q=Python+tkinter",
        )
        self.assertIn("duckduckgo.com/?q=Hallo+Welt", build_search_url("Hallo Welt", "duckduckgo"))
        self.assertIn("bing.com/search?q=Test", build_search_url("Test", "bing"))
        self.assertIn("ecosia.org/search?q=Test", build_search_url("Test", "ecosia"))
        self.assertIn("startpage.com/do/search?q=Test", build_search_url("Test", "startpage"))
        self.assertEqual(
            build_search_url("abc def", "custom", "https://search.local/find?term={query}"),
            "https://search.local/find?term=abc+def",
        )
        self.assertEqual(search_engine_short_name("google"), "Google")

    def test_windows_system_theme_and_titlebar_noop(self):
        self.assertIn(detect_system_theme(), ("light", "dark"))
        with mock.patch("federcode_app.windows_theme.detect_system_theme", return_value="dark"):
            self.assertEqual(resolve_theme_name("system"), "dark")
            self.assertTrue(is_dark_theme("system"))
            self.assertEqual(get_theme("system")["bg"], get_theme("dark")["bg"])
        with mock.patch("federcode_app.windows_theme.detect_system_theme", return_value="light"):
            self.assertEqual(resolve_theme_name("system"), "light")
            self.assertFalse(is_dark_theme("system"))
        # Auf Linux sicherer No-op
        self.assertFalse(apply_windows_titlebar(None, True, enabled=True))
        self.assertFalse(apply_windows_titlebar(None, True, enabled=False))

    def test_help_texts_de_and_en(self):
        self.assertIn("register(api)", plugin_help_text("de"))
        self.assertIn("register(api)", plugin_help_text("en"))
        self.assertIn("{selection}", external_tools_help_text("de"))
        self.assertIn("{selection}", external_tools_help_text("en"))


class TestV34Gui(GuiTestCase):
    def tearDown(self):
        i18n.set_language("de")
        super().tearDown()

    def test_tab_mode_on_and_off(self):
        p1 = self.write("tab1.txt", b"Inhalt 1\n")
        p2 = self.write("tab2.txt", b"Inhalt 2\n")
        # Tab-Modus AN (Standard): erster leerer Tab wird genutzt, zweite Datei öffnet neuen Tab
        self.assertTrue(self.app.settings["tabs_enabled"])
        self.app.open_path(p1, ask=False)
        self.assertEqual(len(self.app.tabs), 1)
        self.app.open_path(p2, ask=False)
        self.assertEqual(len(self.app.tabs), 2)
        self.assertEqual(self.app.active_tab, 1)
        self.assertEqual(self.app.path, p2)

        # Datei -> Neu (Strg+N) legt im Tab-Modus einen 3. Tab an (überschreibt NICHT)
        self.app.new_file()
        self.assertEqual(len(self.app.tabs), 3)
        self.assertEqual(self.app.active_tab, 2)
        self.assertEqual(self.content(), "")

        # Tab-Modus AUS: schließt übrige Tabs, versteckt Tab-Leiste, Neu/Öffnen im selben Fenster
        self.assertTrue(self.app.set_tabs_enabled(False))
        self.assertEqual(len(self.app.tabs), 1)
        self.assertEqual(self.app.tab_bar.winfo_manager(), "")
        self.app.open_path(p1, ask=False)
        self.app.open_path(p2, ask=False)
        self.assertEqual(len(self.app.tabs), 1)
        self.assertEqual(self.app.path, p2)

    def test_code_folding_arrows_and_click_toggle(self):
        code = "def greet():\n    print('hi')\n    return 1\n\nprint('done')\n"
        self.text.insert("1.0", code)
        self.app.on_language_choice("python")
        self.app.version += 1
        markers = self.app.code_folding.gutter_markers()
        self.assertIn(1, markers)
        self.assertFalse(markers[1])

        # Klick auf Pfeil faltet Block in Zeile 1
        self.assertTrue(self.app.code_folding.on_gutter_arrow_click(1))
        self.assertTrue(self.app.code_folding.gutter_markers()[1])
        # Erneuter Klick entfaltet wieder
        self.assertTrue(self.app.code_folding.on_gutter_arrow_click(1))
        self.assertFalse(self.app.code_folding.gutter_markers()[1])

        # Pfeile abschaltbar in den Einstellungen
        self.app.settings["code_folding_arrows"] = False
        self.assertEqual(self.app.code_folding.gutter_markers(), {})

    def test_ai_chat_multiturn_topmost_and_editor_apply(self):
        self.text.insert("1.0", "Alter Text")
        sent_bodies = []

        def fake_opener(req, timeout=45):
            sent_bodies.append(json.loads(req.data.decode("utf-8")))
            return _FakeResp({"choices": [{"message": {"content": "```python\nNeuer Text\n```"}}]})

        win = self.app.open_ai_chat(opener=fake_opener)
        self.pump(50)
        st = win._ai_chat_state
        # Immer im Vordergrund umschalten
        st["topmost_var"].set(True)
        st["toggle_topmost"]()
        self.assertTrue(self.app.settings["ai_window_topmost"])

        # Nachricht senden und auf Antwort warten
        st["input"].insert("1.0", "Bitte verbessern")
        st["send"]()
        for _ in range(40):
            self.pump(25)
            if st["last_reply"][0]:
                break
        self.assertEqual(len(sent_bodies), 1)
        self.assertIn("Alter Text", sent_bodies[0]["messages"][-1]["content"])
        self.assertIn("Neuer Text", st["last_reply"][0])

        # Übernahme ins Hauptfenster (Gesamten Text ersetzen)
        st["replace_all"]()
        self.assertEqual(self.content(), "Neuer Text")
        win.destroy()

    def test_online_search_selection_and_word(self):
        self.text.insert("1.0", "Hallo FederCode Welt")
        self.text.tag_add("sel", "1.6", "1.15")
        opened = []
        url = self.app.search_selection_online(opener=lambda u: (opened.append(u), True)[1])
        self.assertEqual(url, "https://www.google.com/search?q=FederCode")
        self.assertEqual(opened, [url])

    def test_window_centering_font_cache_and_help_dialogs(self):
        # Font-Cache: 2. Aufruf nutzt Cache
        settings_tabs._MONO_FONTS_CACHE = None
        f1 = settings_tabs.get_mono_fonts()
        with mock.patch("tkinter.font.families", side_effect=AssertionError("sollte gecacht sein")):
            f2 = settings_tabs.get_mono_fonts()
        self.assertEqual(f1, f2)

        # Einstellungs- & Hilfe-Fenster größer & zentriert
        sw = self.app.open_settings()
        self.pump(50)
        w, h, _x, _y = center_window(sw, 860, 680, app=self.app)
        self.assertGreaterEqual(w, 600)
        self.assertGreaterEqual(h, 400)
        sw.destroy()

        w1 = open_plugin_help(self.root, self.app.c, app=self.app)
        w2 = open_external_tools_help(self.root, self.app.c, app=self.app)
        self.pump(30)
        self.assertTrue(w1.winfo_exists())
        self.assertTrue(w2.winfo_exists())
        w1.destroy()
        w2.destroy()

    def test_system_theme_selectable_in_app(self):
        self.app.set_theme("system")
        self.assertEqual(self.app.settings["theme"], "system")


if __name__ == "__main__":
    unittest.main()
