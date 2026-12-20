# -*- coding: utf-8 -*-
"""
test_print_pdf.py – Unit- und GUI-Tests für Drucken & direkten PDF-Export (3.2.0).

Zweck:     Prüft den reinen stdlib-PDF-1.4-Generator (Header, EOF, Mehrseiten-Umbruch,
           deutsche Umlaute & Sonderzeichen, Zeilenumbruch, Zeilennummern, Emoji-Fallback,
           pdftotext-Extraktion), die HTML5-Druckansicht (Plaintext, Markdown, XSS-Schutz,
           @media print) sowie Menü-, Shortcut-, Befehlspaletten- und i18n-Integration.
Schnittstelle:
    unittest-Testklassen TestPdfExport, TestPrintHtml, TestPrintPdfGui.
"""

import os
import subprocess
import tempfile
import unittest

from federcode_app import i18n
from federcode_app.command_palette import collect_commands, filter_commands
from federcode_app.pdf_export import build_pdf_bytes, export_text_to_pdf
from federcode_app.print_actions import (
    build_print_html,
    is_markdown_document,
    suggest_pdf_name,
)
from tests.gui_base import GuiTestCase


class TestPdfExport(unittest.TestCase):
    def test_valid_pdf_header_xref_eof(self):
        data = build_pdf_bytes("Hallo FederCode 3.2.0", title="Test.txt", date_str="2026-12-19 18:00")
        self.assertTrue(data.startswith(b"%PDF-1.4\n"))
        self.assertIn(b"\nxref\n", data)
        self.assertIn(b"\nstartxref\n", data)
        self.assertTrue(data.endswith(b"%%EOF\n"))

    def test_multipage_and_umlauts_with_pdftotext(self):
        lines = [
            "Umlaute & Sonderzeichen: äöü ÄÖÜ ß € – „Test“ ° §",
            "Sonderfälle: Emojis 😀🚀 und Pfeil → sowie (Klammern) \\ Backslash",
        ] + [f"Zeile {i:03d}: " + "LangerTextMitUmbruch " * 6 for i in range(1, 95)]
        text = "\n".join(lines)
        with tempfile.TemporaryDirectory() as td:
            out_path = os.path.join(td, "bericht.pdf")
            saved = export_text_to_pdf(
                text, out_path, title="Bericht äöü.txt", line_numbers=True, lang="de",
            )
            self.assertEqual(saved, out_path)
            raw = open(out_path, "rb").read()
            self.assertTrue(raw.startswith(b"%PDF-1.4\n"))
            self.assertTrue(raw.endswith(b"%%EOF\n"))
            self.assertGreater(raw.count(b"/Type /Page\n") + raw.count(b"/Type /Page "), 1)

            try:
                # -enc UTF-8 ist noetig: Xpdf-pdftotext (im Gegensatz zu Poppler)
                # gibt die Ausgabe sonst im System-Codepage (z. B. cp1252) aus.
                raw_out = subprocess.check_output(
                    ["pdftotext", "-enc", "UTF-8", out_path, "-"])
            except (OSError, subprocess.SubprocessError):
                self.skipTest("pdftotext nicht ausführbar (fehlend oder WindowsApps-ACL)")
            try:
                extracted = raw_out.decode("utf-8")
            except UnicodeDecodeError:
                # Fallback fuer pdftotext-Builds, die -enc UTF-8 ignorieren.
                extracted = raw_out.decode("cp1252", errors="replace")
            for needle in ("äöü", "ÄÖÜ", "ß", "€", "–", "„Test“", "°", "§",
                           "Seite 1 /", "Seite 2 /", "Bericht äöü.txt", "->", "(Klammern)"):
                self.assertIn(needle, extracted)
            self.assertIn("1 |", extracted)

    def test_english_footer_and_empty_document(self):
        data = build_pdf_bytes("", title="Empty.txt", lang="en", font_name="Helvetica")
        self.assertIn(b"Page 1 / 1", data)
        self.assertIn(b"/BaseFont /Helvetica", data)


class TestPrintHtml(unittest.TestCase):
    def test_plaintext_html_and_xss_escaping(self):
        out = build_print_html(
            '<script>alert("x")</script>\nZweite Zeile',
            title='<evil>"Doc"',
            is_markdown=False,
            line_numbers=True,
            lang="de",
            auto_print=True,
        )
        self.assertIn("@media print", out)
        self.assertIn("window.print()", out)
        self.assertIn("&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;", out)
        self.assertNotIn("<script>alert", out)
        self.assertIn("&lt;evil&gt;&quot;Doc&quot;", out)
        self.assertIn('<span class="ln">', out)

    def test_markdown_rendering_and_detection(self):
        self.assertTrue(is_markdown_document("notiz.md", "Klartext"))
        self.assertTrue(is_markdown_document(None, "Markdown"))
        self.assertFalse(is_markdown_document("main.py", "Python"))
        out = build_print_html(
            "# Überschrift\n\n**Fett** und " + chr(96) + "Code" + chr(96),
            title="notiz.md",
            is_markdown=True,
            lang="en",
            auto_print=False,
        )
        self.assertIn("<h1>Überschrift</h1>", out)
        self.assertIn("<strong>Fett</strong>", out)
        self.assertIn("<code>Code</code>", out)
        self.assertIn("Print / Save as PDF", out)
        self.assertNotIn("addEventListener", out)

    def test_suggest_pdf_name(self):
        self.assertEqual(suggest_pdf_name("/tmp/demo.py"), "demo.pdf")
        self.assertEqual(suggest_pdf_name(None, "Meine Notiz"), "Meine Notiz.pdf")


class TestPrintPdfGui(GuiTestCase):
    def tearDown(self):
        tmp = getattr(self.app, "_last_print_html", None)
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        i18n.set_language("de")
        super().tearDown()

    def test_print_document_writes_html_and_calls_opener(self):
        self.app.text.insert("1.0", "Hallo Druckvorschau\nZeile 2")
        opened = []
        tmp_path = self.app.print_document(opener=lambda p: (opened.append(p), True)[1])
        self.assertTrue(tmp_path and os.path.exists(tmp_path))
        self.assertEqual(opened, [tmp_path])
        html_text = open(tmp_path, encoding="utf-8").read()
        self.assertIn("Hallo Druckvorschau", html_text)
        self.assertIn("@media print", html_text)

    def test_export_pdf_via_app_method(self):
        self.app.text.insert("1.0", "PDF-Test äöü €\nZeile zwei")
        with tempfile.TemporaryDirectory() as td:
            target = os.path.join(td, "ausgabe.pdf")
            saved = self.app.export_pdf(target_path=target)
            self.assertEqual(saved, target)
            self.assertTrue(os.path.exists(target))
            raw = open(target, "rb").read()
            self.assertTrue(raw.startswith(b"%PDF-1.4\n"))
            self.assertTrue(raw.endswith(b"%%EOF\n"))

    def test_command_palette_and_i18n(self):
        cmds_de = collect_commands(self.app)
        self.assertTrue(filter_commands(cmds_de, "Drucken"))
        self.assertTrue(filter_commands(cmds_de, "PDF"))

        i18n.set_language("en")
        cmds_en = collect_commands(self.app)
        self.assertTrue(filter_commands(cmds_en, "Print"))
        self.assertTrue(filter_commands(cmds_en, "Export as PDF"))


if __name__ == "__main__":
    unittest.main()
