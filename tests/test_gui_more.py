# -*- coding: utf-8 -*-
"""GUI-Tests: große Dateien/Scrollen (Fehler aus 1.4.1), Tastatur, Einstellungen."""
import os
import time
import unittest

from tests.gui_base import EXAMPLES, GuiTestCase, big_html, tk  # noqa: F401


class TestLargeFile(GuiTestCase):
    """Scroll-Fehler aus 1.4.1: Text fehlte beim Scrollen in großen Dateien."""

    def check_view(self, lines):
        self.pump(120)  # verzögerte Färbung + Zeilennummern abwarten
        t = self.text
        height = t.winfo_height()
        self.assertLess(t.winfo_height(), 4000, "Text-Widget darf nicht riesig sein")
        first = int(t.index("@0,0").split(".")[0])
        last = int(t.index(f"@0,{height}").split(".")[0])
        self.assertGreater(last - first, 5)
        prev_bottom = None
        for ln in range(first, last + 1):
            info = t.dlineinfo(f"{ln}.0")
            if info is None:
                self.assertEqual(ln, first, f"Zeile {ln} wird nicht angezeigt")
                continue
            if prev_bottom is not None:
                self.assertEqual(info[1], prev_bottom, f"Lücke vor Zeile {ln}")
            # Höhe der ganzen (evtl. umgebrochenen) Zeile in Pixeln
            ypix = t.count(f"{ln}.0", f"{ln}.0+1l", "ypixels")
            ypix = ypix[0] if isinstance(ypix, tuple) else ypix
            prev_bottom = info[1] + int(ypix or info[3])
            self.assertEqual(t.get(f"{ln}.0", f"{ln}.0 lineend"), lines[ln - 1])
        numbers = [int(self.app.editor.gutter.itemcget(i, "text"))
                   for i in self.app.editor.gutter.find_all()
                   if self.app.editor.gutter.type(i) == "text"]
        self.assertEqual(numbers, list(range(numbers[0], numbers[0] + len(numbers))))
        self.assertIn(numbers[0], (first, first + 1))
        tagged = t.tag_nextrange("syn_tag", f"{first}.0", f"{last}.0 lineend")
        self.assertTrue(tagged, f"sichtbarer Bereich {first}-{last} nicht gefärbt")

    def test_scroll_big_html(self):
        content = big_html()
        lines = content.split("\n")
        path = self.write("gross.html", content.encode("utf-8"))
        for wrap in (False, True):
            self.app.settings["wrap"] = wrap
            self.app.apply_all_settings()
            start = time.time()
            self.app.open_path(path, ask=False)
            self.pump()
            load_time = time.time() - start
            self.assertLess(load_time, 10, f"Laden dauerte {load_time:.1f} s")
            for frac in (0.0, 0.13, 0.5, 0.77, 0.999):
                self.text.yview_moveto(frac)
                self.check_view(lines)
            for _ in range(30):  # mit dem Mausrad/den Pfeilen scrollen
                self.text.yview_scroll(37, "units")
            self.check_view(lines)
            self.text.see("end")
            self.check_view(lines)

    def test_typing_stays_fast(self):
        self.app.open_path(self.write("gross.html", big_html().encode()), ask=False)
        self.text.yview_moveto(0.5)
        self.pump(100)
        start = time.time()
        for ch in "Hallo Welt":
            self.text.insert("insert", ch)
            self.root.update()
        per_key = (time.time() - start) / 10
        self.assertLess(per_key, 0.05, f"{per_key * 1000:.0f} ms pro Tastendruck")
        start = time.time()
        self.app.run_highlight()
        self.assertLess(time.time() - start, 1.5)


class TestMore(GuiTestCase):
    def test_keyboard_shortcuts(self):
        self.text.insert("1.0", "eins")
        self.text.focus_force()
        self.pump()
        self.text.event_generate("<Control-d>")
        self.assertEqual(self.content(), "eins\neins")
        self.text.event_generate("<Control-z>")
        self.assertEqual(self.content(), "eins")
        size = self.app.settings["font_size"]
        if self.root.tk.call("tk", "windowingsystem") == "x11":
            self.text.event_generate("<Control-Button-4>")
        else:
            self.text.event_generate("<Control-MouseWheel>", delta=120)
        self.assertEqual(self.app.settings["font_size"], size + 1)

    def test_indent_and_auto_indent(self):
        self.app.on_language_choice("python")
        self.text.insert("1.0", "if x:")
        self.text.mark_set("insert", "1.end")
        self.app.on_return()
        self.assertEqual(self.content(), "if x:\n    ")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "a\nb")
        self.text.tag_add("sel", "1.0", "2.1")
        self.app.on_tab()
        self.assertEqual(self.content(), "    a\n    b")
        self.app.on_shift_tab()
        self.assertEqual(self.content(), "a\nb")

    def test_settings_dialog(self):
        win = self.app.open_settings()
        for _ in range(40):
            self.pump(25)
            if win.winfo_exists() and win.winfo_ismapped():
                break
        if win.winfo_exists():
            win.focus_force()
            win.event_generate("<Return>")
        for _ in range(40):
            self.pump(25)
            if not win.winfo_exists():
                break
        # Kein offenes Dialog-Fenster mehr übrig (das immer vorhandene, versteckte
        # Vorschlags-Fenster der Auto-Vervollständigung zählt nicht mit)
        self.assertFalse([w for w in self.root.winfo_children()
                          if isinstance(w, tk.Toplevel) and w.winfo_ismapped()])

    def test_recent_files_and_close(self):
        path = os.path.join(EXAMPLES, "beispiel.txt")
        self.app.open_path(path, ask=False)
        self.assertEqual(self.app.settings["recent_files"][0], path)
        self.assertIn(path, self.app.recent_menu.entrycget(0, "label"))
        self.app.on_language_choice("json")
        self.assertEqual(self.app.lang, "json")
        self.app.on_language_choice(None)
        self.assertEqual(self.app.lang, "plain")
        from federcode_app.settings import load_settings
        self.app.on_close()
        self.assertEqual(load_settings()["recent_files"][0], path)
        self.root = tk.Tk()  # für tearDown

    def test_newline_and_encoding_switch(self):
        path = self.write("lf.txt", b"a\nb\n")
        self.app.open_path(path, ask=False)
        self.assertEqual(self.app.newline, "LF")
        self.app.set_newline("CRLF")
        self.app.set_save_encoding("utf-16-le")
        self.assertTrue(self.app.dirty)
        self.app.save_file()
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"\xff\xfe" + "a\r\nb\r\n".encode("utf-16-le"))
        self.app.open_path(path, ask=False)
        self.assertEqual((self.app.encoding, self.app.newline, self.content()),
                         ("utf-16-le", "CRLF", "a\nb\n"))


if __name__ == "__main__":
    unittest.main()
