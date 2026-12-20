# -*- coding: utf-8 -*-
"""GUI-Tests für ein-/ausschaltbare Tabs und Sitzungswiederherstellung (2.5.0)."""

import tkinter as tk
from unittest import mock

from federcode_app.app import FederCodeApp
from federcode_app.settings import load_settings, reset_settings
from tests.gui_base import GuiTestCase


class TestTabsAndSession(GuiTestCase):
    def test_toggle_tabs_hides_and_persists(self):
        self.assertTrue(self.app.settings["show_tabs"])
        self.assertTrue(self.app.tab_bar.winfo_manager())

        self.app.vars["show_tabs"].set(False)
        self.app.toggle_tabs()
        self.assertFalse(self.app.settings["show_tabs"])
        self.assertEqual(self.app.tab_bar.winfo_manager(), "")
        self.assertFalse(load_settings()["show_tabs"])

        self.app.vars["show_tabs"].set(True)
        self.app.toggle_tabs()
        self.assertTrue(self.app.tab_bar.winfo_manager())
        self.assertTrue(load_settings()["show_tabs"])

    def test_new_switch_and_close_tabs(self):
        self.text.insert("1.0", "Tab Eins")
        self.app.new_tab()
        self.assertEqual(len(self.app.tabs), 2)
        self.assertEqual(self.app.active_tab, 1)
        self.assertEqual(self.content(), "")

        self.text.insert("1.0", "Tab Zwei")
        self.app.switch_tab(0)
        self.assertEqual(self.app.active_tab, 0)
        self.assertEqual(self.content(), "Tab Eins")

        self.app.next_tab()
        self.assertEqual(self.app.active_tab, 1)
        self.assertEqual(self.content(), "Tab Zwei")

        self.app.prev_tab()
        self.assertEqual(self.app.active_tab, 0)

    def test_close_dirty_tab_asks_and_last_tab_recreates_empty(self):
        self.text.insert("1.0", "Ungespeichert")
        self.app.set_dirty(True)
        # Abbrechen -> Tab bleibt offen
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=None):
            self.app.close_tab()
        self.assertEqual(len(self.app.tabs), 1)
        self.assertEqual(self.content(), "Ungespeichert")

        # Verwerfen -> letzter Tab wird durch frischen leeren Tab ersetzt
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=False):
            self.app.close_tab()
        self.assertEqual(len(self.app.tabs), 1)
        self.assertEqual(self.content(), "")
        self.assertFalse(self.app.dirty)

    def test_open_same_file_jumps_to_existing_tab(self):
        p1 = self.write("eins.txt", b"Hallo 1\n")
        p2 = self.write("zwei.txt", b"Hallo 2\n")
        self.app.open_path(p1, ask=False)
        self.app.new_tab()
        self.app.open_path(p2, ask=False)
        self.assertEqual(len(self.app.tabs), 2)
        self.assertEqual(self.app.active_tab, 1)

        # Erneutes Öffnen von eins.txt springt zu Tab 0 statt doppelt zu öffnen
        self.app.open_path(p1, ask=False)
        self.assertEqual(len(self.app.tabs), 2)
        self.assertEqual(self.app.active_tab, 0)
        self.assertEqual(self.app.path, p1)

    def test_session_persists_across_restart_and_resets(self):
        p1 = self.write("a.txt", b"Datei A\n")
        p2 = self.write("b.txt", b"Datei B\n")
        self.app.open_path(p1, ask=False)
        self.app.new_tab()
        self.app.open_path(p2, ask=False)
        self.app.switch_tab(0)
        self.app.settings["restore_session"] = True
        self.app.vars["show_tabs"].set(False)
        self.app.toggle_tabs()
        self.app.save_session_tabs()
        from federcode_app.settings import save_settings
        save_settings(self.app.settings)

        # Zweite App-Instanz simuliert Neustart
        root2 = tk.Tk()
        try:
            app2 = FederCodeApp(root2)
            self.assertFalse(app2.settings["show_tabs"])
            self.assertEqual(app2.tab_bar.winfo_manager(), "")
            self.assertEqual(len(app2.tabs), 2)
            self.assertEqual(app2.active_tab, 0)
            self.assertEqual(app2.path, p1)
            app2.switch_tab(1)
            self.assertEqual(app2.path, p2)
            app2.cancel_pending()
        finally:
            root2.destroy()

        # Zurücksetzen stellt Standard her
        fresh = reset_settings(load_settings())
        self.assertTrue(fresh["show_tabs"])
        self.assertEqual(fresh["session_tabs"], [])
        self.assertEqual(fresh["session_active_tab"], 0)
