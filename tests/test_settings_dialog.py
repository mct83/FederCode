# -*- coding: utf-8 -*-
"""Tests für das neue Einstellungsfenster, JSON-Export/-Import, restore_session & 5 Themes."""
import json
import os
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest

from federcode_app.settings import (
    DEFAULT_SETTINGS, export_settings, import_settings, reset_settings,
)
from federcode_app.themes import THEME_ORDER, THEMES, is_dark_theme
from tests.gui_base import GuiTestCase


def _find_widget(root, cls_name, text=None):
    for child in root.winfo_children():
        if child.winfo_class() == cls_name:
            if text is None or child.cget("text") == text:
                return child
        found = _find_widget(child, cls_name, text)
        if found is not None:
            return found
    return None


class TestSettingsExportImport(unittest.TestCase):
    def test_export_and_import_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "settings.json")
            src = {
                **DEFAULT_SETTINGS,
                "theme": "nord",
                "font_size": 16,
                "restore_session": False,
                "tab_width": 2,
                "unknown_key": "ignored",
            }
            export_settings(src, path)
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            self.assertNotIn("unknown_key", saved)
            self.assertEqual(saved["theme"], "nord")
            loaded = import_settings(path)
            self.assertEqual(loaded["theme"], "nord")
            self.assertEqual(loaded["font_size"], 16)
            self.assertFalse(loaded["restore_session"])
            self.assertEqual(loaded["tab_width"], 2)

    def test_import_validation_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Ungültiges JSON
            bad_json = os.path.join(tmp, "bad.json")
            with open(bad_json, "w", encoding="utf-8") as f:
                f.write("{broken")
            with self.assertRaises(ValueError):
                import_settings(bad_json)

            # Keine bekannten Schlüssel
            empty_obj = os.path.join(tmp, "empty.json")
            with open(empty_obj, "w", encoding="utf-8") as f:
                json.dump({"foo": 123}, f)
            with self.assertRaises(ValueError):
                import_settings(empty_obj)

            # Ungültiger Theme-Name & Bereichs-Clamping
            mixed = os.path.join(tmp, "mixed.json")
            with open(mixed, "w", encoding="utf-8") as f:
                json.dump({"theme": "does_not_exist", "font_size": 999, "tab_width": 0}, f)
            loaded = import_settings(mixed)
            self.assertEqual(loaded["theme"], DEFAULT_SETTINGS["theme"])
            self.assertEqual(loaded["font_size"], 36)
            self.assertEqual(loaded["tab_width"], 1)

    def test_reset_restores_session_toggle(self):
        cur = {**DEFAULT_SETTINGS, "restore_session": True, "theme": "sepia"}
        fresh = reset_settings(cur)
        self.assertFalse(fresh["restore_session"])
        self.assertEqual(fresh["theme"], "dark")


class TestSettingsDialogGui(GuiTestCase):
    def _open_dlgs(self):
        return [w for w in self.root.winfo_children()
                if isinstance(w, tk.Toplevel) and w.winfo_ismapped()]

    def test_notebook_has_five_tabs(self):
        dlg = self.app.open_settings()
        self.pump(80)
        nb = _find_widget(dlg, "TNotebook")
        self.assertIsNotNone(nb)
        titles = [nb.tab(i, "text") for i in range(nb.index("end"))]
        self.assertEqual(
            titles,
            ["Allgemein", "Editor", "Tabs & Dateien", "Vorschau & Vergleich", "Sprache & Diktat", "KI & MCP", "Web & Plugins", "Fenstergrößen"],
        )
        dlg.destroy()
        self.pump(40)

    def test_apply_button_keeps_dialog_open_on_same_tab(self):
        dlg = self.app.open_settings()
        self.pump(80)
        nb = _find_widget(dlg, "TNotebook")
        nb.select(2)
        self.pump(40)
        apply_btn = _find_widget(dlg, "Button", "Übernehmen")
        self.assertIsNotNone(apply_btn)
        apply_btn.invoke()
        self.pump(80)
        open_dlgs = self._open_dlgs()
        self.assertEqual(len(open_dlgs), 1)
        nb2 = _find_widget(open_dlgs[0], "TNotebook")
        self.assertEqual(nb2.index("current"), 2)
        open_dlgs[0].destroy()
        self.pump(40)

    def test_all_five_themes_switch_cleanly(self):
        for name in THEME_ORDER:
            self.app.set_theme(name)
            self.pump(40)
            self.assertEqual(self.app.settings["theme"], name)
            self.assertEqual(self.app.c, THEMES[name])
            self.assertEqual(self.app.vars["dark"].get(), is_dark_theme(name))
            self.assertEqual(self.app.vars["theme"].get(), name)

    def test_restore_session_setting_honored(self):
        p = self.write("sess.txt", b"Hallo Sitzung")
        self.app.settings["session_tabs"] = [p]
        self.app.settings["session_active_tab"] = 0
        self.app.settings["restore_session"] = False
        self.assertFalse(self.app.restore_session_tabs())
        self.app.settings["restore_session"] = True
        self.assertTrue(self.app.restore_session_tabs())
        self.assertEqual(self.content(), "Hallo Sitzung")


if __name__ == "__main__":
    unittest.main()
