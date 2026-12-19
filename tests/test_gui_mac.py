# -*- coding: utf-8 -*-
"""GUI-Test: Mac-Anbindung (App-Menü, ::tk::mac::…-Befehle), simuliert unter Windows/Linux.

Echtes macOS kann hier nicht geprüft werden: is_aqua() wird auf True gesetzt, damit die
Mac-Teile auch unter X11/Windows einmal durchlaufen.
"""
from unittest import mock

from tests.gui_base import GuiTestCase


class TestMacIntegration(GuiTestCase):
    def setUp(self):
        self.aqua = mock.patch("federcode_app.mac_integration.is_aqua", return_value=True)
        self.aqua.start()
        self.win = mock.patch("federcode_app.app.IS_WIN", False)
        self.win.start()
        super().setUp()

    def tearDown(self):
        super().tearDown()
        self.win.stop()
        self.aqua.stop()

    def menu_labels(self, title):
        bar = self.root.nametowidget(self.root["menu"])
        for i in range(bar.index("end") + 1):
            if bar.type(i) == "cascade" and bar.entrycget(i, "label") == title:
                menu = self.root.nametowidget(bar.entrycget(i, "menu"))
                return [menu.entrycget(k, "label") for k in range(menu.index("end") + 1)
                        if menu.type(k) not in ("separator", "tearoff")]
        return None

    def test_app_menu_and_entries(self):
        bar = self.root.nametowidget(self.root["menu"])
        first = next(i for i in range(bar.index("end") + 1) if bar.type(i) == "cascade")
        self.assertTrue(str(bar.entrycget(first, "menu")).endswith(".apple"))   # App-Menü zuerst
        self.assertNotIn("Beenden", self.menu_labels("Datei"))           # steht im App-Menü
        self.assertNotIn("Einstellungen …", self.menu_labels("Ansicht"))
        self.assertIn("Dateien öffnen auf dem Mac …", self.menu_labels("Hilfe"))

    def test_open_document_from_finder(self):
        path = self.write("finder.txt", b"aus dem Finder\n")
        self.root.tk.call("::tk::mac::OpenDocument", path)
        self.pump(50)
        self.assertEqual(self.app.path, path)
        self.assertIn("aus dem Finder", self.content())

    def test_quit_asks_when_dirty(self):
        self.text.insert("1.0", "ungespeichert")
        self.pump(50)
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=None) as ask:
            self.root.tk.call("tk::mac::Quit")
        ask.assert_called_once()
        self.assertTrue(self.root.winfo_exists())   # abgebrochen -> Fenster bleibt

    def test_preferences_command(self):
        self.root.tk.call("tk::mac::ShowPreferences")
        self.pump(50)
        dialogs = [w for w in self.root.winfo_children() if w.winfo_class() == "Toplevel"]
        self.assertTrue(dialogs)
        for d in dialogs:
            d.destroy()
