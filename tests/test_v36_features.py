# -*- coding: utf-8 -*-
"""
test_v36_features.py – Tests für alle FederCode 3.6.0-Neuerungen.

Zweck:     Prüft (1) restore_session standardmäßig AUS inkl. leerer session_tabs beim Beenden,
           (2) neuen Reiter „Fenstergrößen“, Startgrößen aller 5 Dialoge ohne TclError &
           automatisches Merken beim Schließen, (3) Performance-Optimierung mit realistischer
           ~160-KB-HTML-Datei inkl. 25-KB-Minified-Zeile (< 0,25 s Highlighting).
Schnittstelle:
    unittest-Testsuite (via python3 -m unittest discover -s tests).
"""

import json
import os
import tempfile
import time
import tkinter as tk
import unittest

from federcode_app.ai_actions import _show_result_dialog
from federcode_app.ai_chat import open_ai_chat
from federcode_app.command_palette import open_command_palette
from federcode_app.help_window import open_help
from federcode_app.highlight import FULL_CHARS, MARGIN_LINES, MAX_LINE_CHARS, _tokenize_safe, get_lexer
from federcode_app.settings import DEFAULT_SETTINGS, export_settings, import_settings, reset_settings
from federcode_app.settings_v36 import DIALOG_SIZE_SPECS, get_dialog_size
from tests.gui_base import GuiTestCase


def _find_widget(root, cls_name: str, text: str | None = None):
    for w in root.winfo_children():
        if w.winfo_class() == cls_name:
            if text is None:
                return w
            try:
                if w.cget("text") == text:
                    return w
            except tk.TclError:
                pass
        found = _find_widget(w, cls_name, text)
        if found is not None:
            return found
    return None


def _build_large_html_160kb() -> str:
    """Erzeugt eine realistische ~160-KB-HTML-Datei inkl. <style>, <script> & 25-KB-Minified-Zeile."""
    head = (
        "<!DOCTYPE html><html lang=\"de\"><head><meta charset=\"utf-8\">"
        "<title>Performance Test 160KB</title><style>body{font-family:sans-serif;color:#222;}</style>"
        "</head><body><h1>FederCode 3.6.0 HTML Benchmark</h1>\n"
    )
    minified_line = "<div class=\"mini\">" + ("<span>cmd:/help</span>" * 1300) + "</div>\n"
    block = (
        "<section class=\"card\" data-id=\"42\">\n"
        "  <h2>Befehlsgruppe &amp; Übersicht</h2>\n"
        "  <p>Beschreibung mit <a href=\"https://example.org/docs\">Dokumentation</a> und <code>/status</code>.</p>\n"
        "  <script>function run(x){ return x * 2; }</script>\n"
        "</section>\n"
    )
    body = block * 620
    return head + minified_line + body + "</body></html>\n"


class TestV36SettingsAndLogic(unittest.TestCase):
    def test_restore_session_default_is_false(self):
        self.assertFalse(DEFAULT_SETTINGS["restore_session"])
        fresh = reset_settings({**DEFAULT_SETTINGS, "restore_session": True})
        self.assertFalse(fresh["restore_session"])

    def test_dialog_size_defaults_and_clamping(self):
        self.assertTrue(DEFAULT_SETTINGS["remember_dialog_sizes"])
        for dlg_key, (wk, hk, dw, dh, min_w, min_h) in DIALOG_SIZE_SPECS.items():
            self.assertEqual(get_dialog_size(DEFAULT_SETTINGS, dlg_key), (dw, dh))
            self.assertEqual(get_dialog_size({wk: 100, hk: 100}, dlg_key), (min_w, min_h))
            self.assertEqual(get_dialog_size({wk: 99999, hk: 99999}, dlg_key), (3840, 2160))

    def test_dialog_sizes_export_and_import_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "v36.json")
            src = {
                **DEFAULT_SETTINGS,
                "remember_dialog_sizes": False,
                "dlg_ai_chat_w": 1200,
                "dlg_ai_chat_h": 820,
                "dlg_palette_w": 1020,
                "dlg_palette_h": 700,
            }
            export_settings(src, path)
            loaded = import_settings(path)
            self.assertFalse(loaded["remember_dialog_sizes"])
            self.assertEqual(loaded["dlg_ai_chat_w"], 1200)
            self.assertEqual(loaded["dlg_ai_chat_h"], 820)
            self.assertEqual(loaded["dlg_palette_w"], 1020)
            self.assertEqual(loaded["dlg_palette_h"], 700)

    def test_highlight_constants_and_long_line_safe_tokenizer(self):
        self.assertLessEqual(FULL_CHARS, 40_000)
        self.assertLessEqual(MARGIN_LINES, 150)
        self.assertEqual(MAX_LINE_CHARS, 4_000)
        chunk = "<div>ok</div>\n" + ("<span>x</span>" * 2000) + "\n<p>after</p>\n"
        t0 = time.perf_counter()
        toks = _tokenize_safe(get_lexer("html"), chunk)
        elapsed = time.perf_counter() - t0
        self.assertGreater(len(toks), 10)
        self.assertLess(elapsed, 0.25)
        # Normale Zeile nach der extrem langen Zeile wurde ebenfalls sauber getaggt
        after_pos = chunk.rfind("<p>after</p>")
        self.assertTrue(any(s >= after_pos for _tag, s, _e in toks))


class TestV36GuiFeatures(GuiTestCase):
    def test_save_session_tabs_clears_when_restore_disabled(self):
        p = self.write("sess_off.txt", b"Testinhalt")
        self.app.open_path(p)
        self.pump(30)
        self.app.settings["restore_session"] = False
        self.app.settings["session_tabs"] = [p]
        self.app.save_session_tabs()
        self.assertEqual(self.app.settings["session_tabs"], [])
        self.assertEqual(self.app.settings["session_active_tab"], 0)
        self.app.settings["restore_session"] = True
        self.app.save_session_tabs()
        self.assertEqual(self.app.settings["session_tabs"], [p])

    def test_all_five_dialogs_and_window_sizes_tab_open_cleanly(self):
        # 1. Einstellungsfenster + Reiter „Fenstergrößen“ + Reset-Button
        dlg = self.app.open_settings()
        self.pump(80)
        nb = _find_widget(dlg, "TNotebook")
        titles = [nb.tab(i, "text") for i in range(nb.index("end"))]
        self.assertIn("Fenstergrößen", titles)
        nb.select(titles.index("Fenstergrößen"))
        self.pump(40)
        reset_btn = _find_widget(dlg, "Button", "Standardgrößen wiederherstellen")
        self.assertIsNotNone(reset_btn)
        reset_btn.invoke()
        self.pump(30)
        dlg.destroy()
        self.pump(30)

        # 2. Hilfe, Befehlspalette, KI-Chat, KI-Ergebnis öffnen sauber ohne TclError
        w_help = open_help(self.app)
        self.pump(40)
        w_help.close()

        w_pal = open_command_palette(self.app)
        self.pump(40)
        w_pal.destroy()

        w_chat = open_ai_chat(self.app)
        self.pump(40)
        w_chat.destroy()

        w_res = _show_result_dialog(self.app, "KI-Test", "Antworttext", False)
        self.pump(40)
        w_res.destroy()
        self.pump(30)

    def test_remember_dialog_size_persists_on_close(self):
        self.app.settings["remember_dialog_sizes"] = True
        w_pal = open_command_palette(self.app)
        self.pump(60)
        w_pal.geometry("820x540+60+60")
        self.pump(60)
        w_pal.destroy()
        self.pump(40)
        self.assertGreaterEqual(self.app.settings["dlg_palette_w"], 640)
        self.assertGreaterEqual(self.app.settings["dlg_palette_h"], 420)

    def test_large_160kb_html_highlight_and_typing_performance(self):
        html = _build_large_html_160kb()
        self.assertGreaterEqual(len(html), 150_000)
        self.app.text.delete("1.0", "end")
        self.app.text.insert("1.0", html)
        self.app.lang = "html"
        self.app.version += 1
        self.app.highlighter.invalidate()
        self.pump(30)

        t0 = time.perf_counter()
        self.app.highlighter.run("html", trailing_ws=True)
        hl_sec = time.perf_counter() - t0
        self.assertLess(hl_sec, 0.25, f"HTML-160KB-Highlighting zu langsam: {hl_sec:.3f}s")
        # Viewport-Modus aktiv: nicht das ganze Dokument auf einmal
        self.assertIsNotNone(self.app.highlighter.done)
        total_lines = int(self.app.text.index("end-1c").split(".")[0])
        self.assertLess(self.app.highlighter.done[1], total_lines)

        # Status-Update & Tippen bleiben schnell (Wortzahl-Cache aktiv)
        self.app.update_status()
        ver_before = self.app._counts_cache[0]
        self.app.text.mark_set("insert", "10.0")
        self.app.on_cursor_moved()
        self.pump(30)
        self.assertEqual(self.app._counts_cache[0], ver_before)

        t1 = time.perf_counter()
        self.app.text.insert("3.0", "<!-- edit -->")
        self.app.highlighter.invalidate()
        self.app.highlighter.run("html")
        edit_sec = time.perf_counter() - t1
        self.assertLess(edit_sec, 0.25, f"HTML-160KB-Re-Highlight nach Edit zu langsam: {edit_sec:.3f}s")


if __name__ == "__main__":
    unittest.main()
