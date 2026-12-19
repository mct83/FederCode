# -*- coding: utf-8 -*-
"""Unit-, Server- und GUI-Tests für die Live-Markdown-Vorschau (2.5.0)."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.request import urlopen

from federcode_app.markdown_render import render_markdown, render_markdown_page
from federcode_app.preview_server import PreviewServer
from federcode_app.settings import load_settings, reset_settings
from tests.gui_base import GuiTestCase


class TestMarkdownRenderer(unittest.TestCase):
    def test_blocks_and_inline_elements(self):
        md = (
            "# Titel\n\n"
            "Absatz mit **fett**, *kursiv*, ~~weg~~ und `code()`.\n\n"
            "- Punkt 1\n- [x] Erledigt\n- [ ] Offen\n\n"
            "1. Eins\n2. Zwei\n\n"
            "> Zitat\n\n"
            "---\n\n"
            "| Name | Wert |\n| --- | --- |\n| A | 1 |\n\n"
            "```python\nprint('<ok>')\n```\n"
        )
        out = render_markdown(md)
        self.assertIn("<h1>Titel</h1>", out)
        self.assertIn("<strong>fett</strong>", out)
        self.assertIn("<em>kursiv</em>", out)
        self.assertIn("<del>weg</del>", out)
        self.assertIn("<code>code()</code>", out)
        self.assertIn('type="checkbox" disabled checked', out)
        self.assertIn("<ol><li>Eins</li><li>Zwei</li></ol>", out)
        self.assertIn("<blockquote>", out)
        self.assertIn("<hr>", out)
        self.assertIn("<table><thead><tr><th>Name</th><th>Wert</th></tr></thead>", out)
        self.assertIn('<code class="lang-python">print(&#x27;&lt;ok&gt;&#x27;)</code>', out)

    def test_xss_and_unsafe_links_are_escaped_or_blocked(self):
        md = '<script>alert(1)</script> [klick](javascript:alert(2)) [ok](https://example.com)'
        out = render_markdown(md)
        self.assertNotIn("<script>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertNotIn("javascript:", out)
        self.assertIn('href="https://example.com"', out)

    def test_page_supports_dark_and_light_theme(self):
        dark_html = render_markdown_page("# Hi", title="Test.md", dark=True)
        light_html = render_markdown_page("# Hi", title="Test.md", dark=False)
        self.assertIn("#1e1e1e", dark_html)
        self.assertIn("#ffffff", light_html)


class TestMarkdownServer(unittest.TestCase):
    def test_server_renders_markdown_when_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            md_file = Path(tmp) / "doc.md"
            md_file.write_text("# Hallo Welt\n\nText\n", encoding="utf-8")
            srv = PreviewServer(tmp)
            srv.set_markdown_mode(True, dark=True)
            srv.start()
            try:
                with urlopen(srv.url_for(md_file)) as resp:
                    ctype = resp.headers.get("Content-Type", "")
                    body = resp.read().decode("utf-8")
                self.assertIn("text/html", ctype)
                self.assertIn("<h1>Hallo Welt</h1>", body)
                self.assertIn("__fc_version", body)   # Live-Reload-Skript injiziert
            finally:
                srv.stop()


class TestMarkdownPreviewGui(GuiTestCase):
    def test_toggle_markdown_preview_persists_and_blocks_when_off(self):
        self.assertTrue(self.app.settings["markdown_preview_enabled"])
        md_path = self.write("notiz.md", b"# Test\n")
        self.app.open_path(md_path, ask=False)

        # Ausschalten -> gespeichert & F12 zeigt Hinweis statt Browser zu öffnen
        self.app.vars["markdown_preview"].set(False)
        self.app.toggle_markdown_preview()
        self.assertFalse(load_settings()["markdown_preview_enabled"])

        with mock.patch("webbrowser.open") as wb, mock.patch("tkinter.messagebox.showinfo") as info:
            self.app.preview_in_browser()
        wb.assert_not_called()
        info.assert_called_once()

        # Wieder einschalten -> Browser-Vorschau startet und liefert HTML
        self.app.vars["markdown_preview"].set(True)
        self.app.toggle_markdown_preview()
        self.assertTrue(load_settings()["markdown_preview_enabled"])
        with mock.patch("webbrowser.open") as wb:
            self.app.preview_in_browser()
        wb.assert_called_once()
        self.assertIsNotNone(self.app.preview)
        self.app.stop_preview()

        # Zurücksetzen stellt Default True her
        fresh = reset_settings(load_settings())
        self.assertTrue(fresh["markdown_preview_enabled"])
