# -*- coding: utf-8 -*-
"""GUI-Tests 2.2.0: Zeilenrahmen, Sprachwechsel, Zurücksetzen, Hilfe- und Änderungsfenster."""
import json
from unittest import mock

from federcode_app import VERSION, i18n
from federcode_app.settings import DEFAULT_SETTINGS, settings_file
from tests.gui_base import GuiTestCase, tk  # noqa: F401


def top_menu_labels(app):
    menu = app.root.nametowidget(app.root.cget("menu"))
    return [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
            if menu.type(i) == "cascade"]


class LangCase(GuiTestCase):
    def tearDown(self):
        super().tearDown()
        i18n.set_language("de")

    def switch(self, code):
        self.app.settings["language"] = code
        self.app.apply_all_settings()
        self.pump(60)


class TestLineFrame(LangCase):
    def test_frame_visible_in_dark_mode_with_theme_colour(self):
        s = self.app.settings
        s.update(theme="dark", active_line_border=True)
        self.app.apply_all_settings()
        self.text.insert("1.0", "eins\nzwei\ndrei\n")
        self.text.mark_set("insert", "2.2")
        self.app.on_cursor_moved()
        self.pump(150)
        lf = self.app.line_frame
        self.assertTrue(lf.visible)
        colours = {str(f.cget("bg")) for f in lf._edges.values()}
        self.assertEqual(colours, {self.app.c["active_border"]})
        self.assertTrue(all(f.winfo_ismapped() for f in lf._edges.values()))

    def test_frame_follows_cursor_and_can_be_switched_off(self):
        self.app.settings["active_line_border"] = True
        self.app.apply_all_settings()
        self.text.insert("1.0", "\n".join(f"Zeile {i}" for i in range(30)))
        self.text.mark_set("insert", "3.0")
        self.app.on_cursor_moved()
        self.pump(150)
        y3 = self.app.line_frame.box[1]
        self.text.mark_set("insert", "10.0")
        self.app.on_cursor_moved()
        self.pump(150)
        self.assertGreater(self.app.line_frame.box[1], y3)
        self.app.settings["active_line_border"] = False
        self.app.apply_all_settings()
        self.pump(100)
        self.assertFalse(self.app.line_frame.visible)


    def test_frame_sits_exactly_on_the_line(self):
        """Fehler beim ersten Entwurf: Rahmen um padx/pady versetzt (place() zählt von innen)."""
        self.app.settings["active_line_border"] = True
        self.app.apply_all_settings()
        self.text.insert("1.0", "eins\nzwei\ndrei\n")
        self.text.mark_set("insert", "2.1")
        self.app.on_cursor_moved()
        self.pump(150)
        t, e = self.text, self.app.line_frame._edges
        x, y, w, h, _base = t.dlineinfo("2.0")
        top = e["top"].winfo_rooty() - t.winfo_rooty()
        bottom = e["bottom"].winfo_rooty() - t.winfo_rooty()
        self.assertEqual(top, y)
        self.assertEqual(bottom, y + h - 1)
        self.assertEqual(e["left"].winfo_rootx(), t.winfo_rootx())
        self.assertEqual(e["right"].winfo_rootx(), t.winfo_rootx() + t.winfo_width() - 1)


class TestLanguageSwitch(LangCase):
    def test_default_is_german(self):
        self.assertEqual(self.app.settings["language"], "de")
        self.assertIn("Datei", top_menu_labels(self.app))
        self.assertIn("Hilfe", top_menu_labels(self.app))

    def test_live_switch_changes_menus_statusbar_searchbar(self):
        self.switch("en")
        labels = top_menu_labels(self.app)
        for name in ("File", "Edit", "View", "Tools", "Help"):
            self.assertIn(name, labels)
        self.assertEqual(self.app.statusbar.chk_border.cget("text"), "Frame")
        self.app.findbar.show()
        self.pump(50)
        texts = [str(w.cget("text")) for w in self.app.findbar.winfo_children()
                 if w.winfo_class() in ("Label", "Button", "Checkbutton")]
        self.assertIn("Find:", texts)
        self.assertIn("Replace all", texts)
        self.switch("de")
        self.assertIn("Datei", top_menu_labels(self.app))
        self.assertEqual(self.app.statusbar.chk_border.cget("text"), "Rahmen")

    def test_english_accelerators(self):
        self.switch("en")
        menu = self.app.root.nametowidget(self.app.root.cget("menu"))
        idx = [i for i in range(menu.index("end") + 1) if menu.type(i) == "cascade"][0]
        file_menu = menu.nametowidget(menu.entrycget(idx, "menu"))
        accels = [file_menu.entrycget(i, "accelerator") for i in range(file_menu.index("end") + 1)
                  if file_menu.type(i) == "command"]
        self.assertTrue(any(a.startswith("Ctrl+") for a in accels), accels)
        self.assertFalse(any("Strg" in a for a in accels))

    def test_language_is_saved(self):
        self.switch("en")
        with open(settings_file(), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["language"], "en")

    def test_messages_follow_language(self):
        self.switch("en")
        with mock.patch("federcode_app.edit_actions.messagebox.showerror") as err:
            self.text.insert("1.0", "{ kaputt")
            self.app.format_json()
        self.assertTrue(err.called)
        self.assertEqual(err.call_args[0][0], "Invalid JSON")

    def test_title_has_version(self):
        self.assertIn(VERSION, self.root.title())


class TestReset(LangCase):
    def test_cancel_keeps_everything(self):
        self.app.settings.update(font_size=20, theme="light")
        with mock.patch("federcode_app.language_actions.messagebox.askyesno", return_value=False):
            self.assertFalse(self.app.reset_all_settings())
        self.assertEqual(self.app.settings["font_size"], 20)

    def test_reset_restores_defaults_keeps_recent_and_geometry(self):
        s = self.app.settings
        s.update(font_size=22, theme="light", tab_width=7, wrap=False,
                 recent_files=["/tmp/a.txt"], window_geometry="800x600+10+10")
        self.switch("en")
        with mock.patch("federcode_app.language_actions.messagebox.askyesno",
                        return_value=True) as ask:
            self.assertTrue(self.app.reset_all_settings())
        self.assertTrue(ask.called)
        for key in ("font_size", "theme", "tab_width", "wrap", "language"):
            self.assertEqual(s[key], DEFAULT_SETTINGS[key], key)
        self.assertEqual(s["recent_files"], ["/tmp/a.txt"])
        self.assertEqual(s["window_geometry"], "800x600+10+10")
        self.assertEqual(i18n.get_language(), "de")
        self.assertIn("Datei", top_menu_labels(self.app))
        with open(settings_file(), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["theme"], DEFAULT_SETTINGS["theme"])

    def test_reset_confirmation_text_in_english(self):
        self.switch("en")
        with mock.patch("federcode_app.language_actions.messagebox.askyesno",
                        return_value=False) as ask:
            self.app.reset_all_settings()
        self.assertEqual(ask.call_args[0][0], "Reset settings")


class TestHelpWindows(LangCase):
    def open_help_window(self):
        self.press(self.root, "<F1>")
        wins = [w for w in self.app._aux_windows if w.kind == "help"]
        self.assertEqual(len(wins), 1, "F1 muss das Hilfe-Fenster öffnen")
        return wins[0]

    def test_f1_opens_help_once_and_esc_closes(self):
        win = self.open_help_window()
        self.press(self.root, "<F1>")
        self.assertEqual(len([w for w in self.app._aux_windows if w.kind == "help"]), 1)
        self.assertEqual(win.listbox.size(), len(win.sections))
        self.press(win, "<Escape>")
        self.assertFalse(self.app._aux_windows)

    def test_help_text_is_complete_and_scrollable(self):
        win = self.open_help_window()
        body = win.text.get("1.0", "end")
        for must in ("Überblick", "Dateien vergleichen", "Vorschau im Browser", "Kodierung"):
            self.assertIn(must, body)
        self.assertEqual(str(win.text.cget("state")), "disabled")
        self.assertEqual(len(win.marks), len(win.sections))

    def test_search_highlights_and_steps(self):
        win = self.open_help_window()
        win.var_q.set("Kodierung")
        self.pump(50)
        self.assertGreater(len(win.matches), 2)
        first = win.current
        win.next_match()
        self.assertEqual(win.current, first + 1)
        win.next_match(True)
        self.assertEqual(win.current, first)
        win.var_q.set("gibtesnicht987")
        self.pump(50)
        self.assertEqual(win.matches, [])
        self.assertEqual(win.lbl_count.cget("text"), "Kein Treffer")

    def test_list_click_jumps_to_section(self):
        win = self.open_help_window()
        win.listbox.selection_clear(0, "end")
        win.listbox.selection_set(5)
        win.listbox.event_generate("<<ListboxSelect>>")
        self.pump(50)
        self.assertEqual(win.text.index("@0,0").split(".")[0], win.marks[5].split(".")[0])

    def test_help_in_english(self):
        self.switch("en")
        win = self.open_help_window()
        body = win.text.get("1.0", "end")
        self.assertIn("Comparing files", body)
        self.assertIn("Ctrl+F", body)
        self.assertNotIn("Strg+", body)

    def test_changelog_window_both_languages(self):
        self.app.show_changelog()
        win = [w for w in self.app._aux_windows if w.kind == "changelog"][0]
        self.assertIn(VERSION, win.title())
        self.assertIn("Behoben:", win.text.get("1.0", "end"))
        self.switch("en")
        self.assertFalse(self.app._aux_windows, "Sprachwechsel schließt offene Info-Fenster")
        self.app.show_changelog()
        win = [w for w in self.app._aux_windows if w.kind == "changelog"][0]
        self.assertIn("Fixed:", win.text.get("1.0", "end"))
        self.assertIn("Changelog", win.title())

    def test_menu_entries_exist(self):
        menu = self.app.root.nametowidget(self.app.root.cget("menu"))
        idx = [i for i in range(menu.index("end") + 1) if menu.type(i) == "cascade"][-1]
        help_menu = menu.nametowidget(menu.entrycget(idx, "menu"))
        labels = [help_menu.entrycget(i, "label") for i in range(help_menu.index("end") + 1)
                  if help_menu.type(i) == "command"]
        self.assertIn("Hilfe anzeigen", labels)
        self.assertIn("Änderungsprotokoll", labels)


class TestSettingsDialog(LangCase):
    def open_dialog(self):
        self.app.open_settings()
        self.pump(100)
        dlgs = [w for w in self.root.winfo_children() if w.winfo_class() == "Toplevel"]
        self.assertTrue(dlgs, "Einstellungen-Fenster nicht gefunden")
        return dlgs[-1]

    def find(self, widget, cls, text):
        for w in widget.winfo_children():
            if w.winfo_class() == cls and w.cget("text") == text:
                return w
            found = self.find(w, cls, text)
            if found:
                return found
        return None

    def test_language_option_applies_immediately(self):
        dlg = self.open_dialog()
        self.find(dlg, "Radiobutton", "English").invoke()
        self.find(dlg, "Button", "OK").invoke()
        self.pump(100)
        self.assertEqual(self.app.settings["language"], "en")
        self.assertIn("File", top_menu_labels(self.app))

    def test_reset_button_asks_and_resets(self):
        self.app.settings.update(font_size=30, tab_width=8)
        dlg = self.open_dialog()
        button = self.find(dlg, "Button", "Auf Standard zurücksetzen …")
        self.assertIsNotNone(button)
        with mock.patch("federcode_app.language_actions.messagebox.askyesno",
                        return_value=False):
            button.invoke()
        self.assertEqual(self.app.settings["font_size"], 30)
        self.assertTrue(dlg.winfo_exists())
        with mock.patch("federcode_app.language_actions.messagebox.askyesno",
                        return_value=True):
            button.invoke()
        self.assertEqual(self.app.settings["font_size"], DEFAULT_SETTINGS["font_size"])
        self.pump(50)
        self.assertFalse(dlg.winfo_exists())

    def test_settings_dialog_in_english_has_english_buttons(self):
        self.switch("en")
        dlg = self.open_dialog()
        self.assertIsNotNone(self.find(dlg, "Button", "Reset to defaults …"))
        self.assertIsNotNone(self.find(dlg, "Button", "Cancel"))
        dlg.destroy()
