# -*- coding: utf-8 -*-
"""GUI-Tests: Vergleichsfenster (beide Layouts) und Vorschau im Browser (ohne echten Browser)."""
import gc
import os
import urllib.request
from unittest import mock

from federcode_app import diff_open
from federcode_app.diff_window import DiffWindow
from federcode_app.preview_server import VERSION_PATH
from federcode_app.settings import load_settings
from tests.gui_base import GuiTestCase

A = "".join(f"Zeile {i}\n" for i in range(1, 301))
B = A.replace("Zeile 20\n", "Zeile zwanzig\n").replace("Zeile 150\n", "") + "Ende neu\n"


def fetch(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.read()


class TestDiffWindow(GuiTestCase):
    def open_diff(self):
        pa, pb = self.write("a.txt", A.encode()), self.write("b.txt", B.encode())
        win = DiffWindow(self.app, diff_open.source_from_file(pa), diff_open.source_from_file(pb))
        win.geometry("1000x600+0+0")
        self.pump(150)
        return win

    def test_counts_colors_and_alignment(self):
        win = self.open_diff()
        res = win.result
        self.assertEqual((res.count, res.changed, res.removed, res.added), (3, 1, 1, 1))
        left, right = win.texts
        self.assertEqual(left.index("end-1c").split(".")[0], right.index("end-1c").split(".")[0])
        self.assertTrue(left.tag_ranges("d_chg") and right.tag_ranges("d_chg"))
        self.assertTrue(left.tag_ranges("d_del") and right.tag_ranges("d_add"))
        self.assertTrue(right.tag_ranges("d_empty") or left.tag_ranges("d_empty"))
        word = right.get(*right.tag_ranges("d_word_add")[:2])
        self.assertEqual(word, "zwanzig")
        self.assertEqual(str(left.cget("state")), "disabled")   # nur Anzeige
        self.assertIn("3 Unterschiede", win.info.cget("text"))

    def test_both_layouts_and_setting_remembered(self):
        win = self.open_diff()
        self.assertEqual(str(win.paned.cget("orient")), "horizontal")
        win.toggle_layout()
        self.pump(100)
        self.assertEqual(str(win.paned.cget("orient")), "vertical")
        self.assertEqual(load_settings()["diff_layout"], "stacked")
        a, b = win.texts
        self.assertGreater(b.winfo_rooty(), a.winfo_rooty() + 50)   # wirklich untereinander
        win.destroy()
        win2 = self.open_diff()                                     # neue Fenster merken es
        self.assertEqual(win2.layout, "stacked")
        self.press(win2, "<Control-l>")
        self.assertEqual(win2.layout, "side")
        a, b = win2.texts
        self.assertGreater(b.winfo_rootx(), a.winfo_rootx() + 50)   # nebeneinander

    def test_scroll_together_and_navigation(self):
        win = self.open_diff()
        left, right = win.texts
        left.yview_moveto(0.5)
        self.pump(50)
        self.assertEqual(left.index("@0,0"), right.index("@0,0"))
        left.yview_moveto(0)
        self.pump(50)
        win.goto_next()
        self.pump(50)
        self.assertEqual(win.current, 0)
        self.assertIn("Unterschied 1 von 3", win.info.cget("text"))
        self.press(win, "<F7>")
        self.press(win, "<F7>")
        self.assertEqual(win.current, 2)
        first = int(left.index("@0,0").split(".")[0])
        self.assertLessEqual(first, win.result.hunks[2][0] + 1)
        self.assertEqual(left.index("@0,0"), right.index("@0,0"))
        self.press(win, "<Shift-F7>")
        self.assertEqual(win.current, 1)
        right.yview_moveto(0)   # auch von rechts aus synchron
        self.pump(50)
        self.assertEqual(left.index("@0,0"), "1.0")

    def test_ignore_options(self):
        pa = self.write("x.txt", b"Hallo  Welt\nzwei\n")
        pb = self.write("y.txt", b"hallo Welt\nzwei\n")
        win = DiffWindow(self.app, diff_open.source_from_file(pa), diff_open.source_from_file(pb))
        self.pump(50)
        self.assertEqual(win.result.count, 1)
        win.var_ws.set(True)
        win.var_case.set(True)
        win._options_changed()
        self.assertTrue(win.result.identical)
        self.assertIn("Keine Unterschiede", win.info.cget("text"))
        self.assertTrue(load_settings()["diff_ignore_case"])

    def test_menu_editor_vs_file_and_refresh(self):
        pb = self.write("b.txt", B.encode())
        self.text.insert("1.0", A)
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=True), \
                mock.patch("tkinter.filedialog.askopenfilename", return_value=pb):
            win = diff_open.compare_files(self.app)
        self.pump(50)
        self.assertTrue(win.sources[0].from_editor)
        self.assertEqual(win.result.count, 3)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", B)          # Editor jetzt gleich Datei B
        self.press(win, "<F5>")
        self.assertTrue(win.result.identical)

    def test_menu_two_files_cancel(self):
        with mock.patch("tkinter.filedialog.askopenfilename", return_value=""):
            self.assertIsNone(diff_open.compare_files(self.app))


class TestPreview(GuiTestCase):
    def setUp(self):
        # Tk-Reste früherer Tests JETZT aufräumen: sonst könnte Python sie im
        # Server-Thread wegräumen, und Tk wartet dann auf den Hauptthread.
        gc.collect()
        super().setUp()
        self.opened = []
        self.web = mock.patch("webbrowser.open", side_effect=self.opened.append)
        self.web.start()

    def tearDown(self):
        self.app.stop_preview()
        self.web.stop()
        super().tearDown()

    def version(self):
        return int(fetch(f"http://127.0.0.1:{self.app.preview.port}{VERSION_PATH}"))

    def test_saved_file_and_reload_on_save(self):
        os.makedirs(os.path.join(self.tmp.name, "css"))
        self.write("css/stil.css", b"h1{color:red}")
        page = self.write("seite.html", b'<link href="css/stil.css"><body><h1>Alt</h1></body>')
        self.app.open_path(page, ask=False)
        self.press(self.text, "<F12>")
        url = self.opened[-1]
        self.assertTrue(url.startswith("http://127.0.0.1:") and url.endswith("/seite.html"))
        self.assertIn(b"Alt", fetch(url))
        self.assertEqual(fetch(url.rsplit("/", 1)[0] + "/css/stil.css"), b"h1{color:red}")
        v1 = self.version()
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "<body><h1>Neu</h1></body>")
        self.pump(1000)
        self.assertEqual(self.version(), v1)          # ohne Live-Option: erst beim Speichern
        self.assertIn(b"Alt", fetch(url))
        self.assertTrue(self.app.save_file())
        self.assertEqual(self.version(), v1 + 1)
        self.assertIn(b"Neu", fetch(url))

    def test_unsaved_choice_and_live_option(self):
        page = self.write("seite.html", b"<body>Platte</body>")
        self.app.open_path(page, ask=False)
        self.text.insert("end", "Puffer")
        self.pump(50)
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=False) as ask:
            self.app.preview_in_browser()
        ask.assert_called_once()
        self.assertIn(b"Puffer", fetch(self.opened[-1]))   # „Nein“ = aus dem Editor
        self.app.vars["preview_live"].set(True)
        self.app.toggle_preview_live()
        v = self.version()
        self.text.insert("end", " live")
        self.pump(1200)
        self.assertGreater(self.version(), v)
        self.assertIn(b"live", fetch(self.opened[-1]))
        self.assertTrue(load_settings()["preview_live_unsaved"])

    def test_never_saved_text_and_close_stops_server(self):
        self.text.insert("1.0", "<body>Nie gespeichert</body>")
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=False):
            self.press(self.text, "<Control-P>")
        self.assertIn(b"Nie gespeichert", fetch(self.opened[-1]))
        srv = self.app.preview
        self.app.dirty = False
        self.app.stop_preview()
        self.assertFalse(srv.running)

    def test_cancel_does_nothing(self):
        self.text.insert("1.0", "x")
        with mock.patch("tkinter.messagebox.askyesnocancel", return_value=None):
            self.app.preview_in_browser()
        self.assertIsNone(self.app.preview)
        self.assertEqual(self.opened, [])
