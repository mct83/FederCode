# -*- coding: utf-8 -*-
"""
test_plugins_snippets.py – Tests für das Plug-in-System & eigene Textbausteine (3.0.0).

Zweck:     Prüft Laden, Fehlerfang defekter Plug-ins, Beispiel-Plug-in, Ausführung
           mit 1-Schritt-Undo & Schreibschutz sowie Snippets-CRUD, $CURSOR & JSON-Import/-Export.
Schnittstelle: unittest.TestCase / GuiTestCase
"""

import os
import tempfile
import unittest
from unittest import mock

from federcode_app.plugin_manager import create_example_plugin, discover_plugins, run_plugin_entry
from federcode_app.user_snippets import (
    expand_at_cursor, expand_snippet_body, export_snippets, import_snippets,
    load_snippets, save_snippets,
)
from tests.gui_base import GuiTestCase


class TestPluginsAndSnippetsUnit(unittest.TestCase):
    def test_discover_valid_and_broken_plugins_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_example_plugin(tmp)
            with open(os.path.join(tmp, "broken.py"), "w", encoding="utf-8") as f:
                f.write("def oops(:\n")
            entries = discover_plugins(tmp)
            self.assertEqual(len(entries), 2)
            by_stem = {e.path.stem: e for e in entries}
            self.assertEqual(by_stem["word_reverse"].error, "")
            self.assertNotEqual(by_stem["broken"].error, "")

    def test_snippets_crud_export_import_and_cursor(self):
        text, off = expand_snippet_body("Hallo $CURSOR Welt")
        self.assertEqual(text, "Hallo  Welt")
        self.assertEqual(off, 6)

        with tempfile.TemporaryDirectory() as tmp:
            sf = os.path.join(tmp, "snips.json")
            ef = os.path.join(tmp, "exp.json")
            items = [{"trigger": "sig", "name": "Signatur", "body": "Basti $CURSOR"}]
            self.assertTrue(save_snippets(items, sf))
            loaded = load_snippets(sf)
            self.assertEqual(loaded[0]["trigger"], "sig")
            export_snippets(loaded, ef)
            merged = import_snippets(ef, existing=[{"trigger": "old", "name": "Alt", "body": "X"}])
            self.assertEqual({x["trigger"] for x in merged}, {"old", "sig"})


class TestPluginsAndSnippetsGui(GuiTestCase):
    def test_run_plugin_with_undo_and_readonly(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_example_plugin(tmp)
            entry = discover_plugins(tmp)[0]
            self.app.text.delete("1.0", "end"); self.app.text.insert("1.0", "Hallo Welt")
            self.app.text.edit_reset()
            self.assertTrue(run_plugin_entry(self.app, entry))
            self.assertEqual(self.content(), "ollaH tleW")
            self.app.undo()
            self.assertEqual(self.content(), "Hallo Welt")

            self.app.set_read_only(True)
            self.assertFalse(run_plugin_entry(self.app, entry))
            self.app.set_read_only(False)

    def test_expand_snippet_at_cursor(self):
        self.app.text.delete("1.0", "end"); self.app.text.insert("1.0", "mfg")
        self.app.text.mark_set("insert", "1.3")
        with mock.patch("federcode_app.user_snippets.load_snippets", return_value=[
            {"trigger": "mfg", "name": "Gruß", "body": "Mit freundlichen Grüßen\n$CURSOR"}
        ]):
            self.assertTrue(expand_at_cursor(self.app))
        self.assertTrue(self.content().startswith("Mit freundlichen Grüßen"))


if __name__ == "__main__":
    unittest.main()
