# -*- coding: utf-8 -*-
"""
Regressionstests 2.2.1: Absturz der EXE bei Strg+V.

Ursache (Traceback von Basti): Tks Einfügen macht unter Windows `catch {$w delete sel.first
sel.last}`. Der Python-Vermittler in editor_widget.py warf den (gewollten) Fehler „text doesn't
contain any characters tagged with "sel"“ zusätzlich als Python-Ausnahme aus mainloop() –
die EXE ohne Konsole beendete sich. Unter Linux/X11 löscht Tk beim Einfügen die Auswahl nicht,
deshalb fiel der Fehler hier nie auf; die Tests rufen darum dieselben TCL-Befehle wie Windows auf.
"""
import os
import tempfile
import time
import unittest
from unittest import mock

from federcode_app import crash_guard
from federcode_app.clipboard_actions import normalize_clipboard_text
from tests.gui_base import GuiTestCase, tk  # noqa: F401


class TestNormalize(unittest.TestCase):
    def test_line_endings_and_nul(self):
        self.assertEqual(normalize_clipboard_text("a\r\nb\rc\nd"), "a\nb\nc\nd")
        self.assertEqual(normalize_clipboard_text("text\x00"), "text")
        self.assertEqual(normalize_clipboard_text("x😀y"), "x😀y")


class PasteCase(GuiTestCase):
    def in_mainloop(self, *funcs):
        """Funktionen innerhalb von mainloop() ausführen – so läuft die echte EXE. Eine
        Ausnahme aus einem TCL-Befehl würde hier aus mainloop() herausfliegen."""
        for i, func in enumerate(funcs):
            self.root.after(20 + i * 20, func)
        self.root.after(40 + len(funcs) * 20, self.root.quit)
        self.root.mainloop()

    def clip(self, text):
        self.root.clipboard_clear()
        if text:
            self.root.clipboard_append(text)

    def paste(self):
        self.press(self.text, "<Control-v>")
        self.pump(80)

    def content(self):
        return self.text.get("1.0", "end-1c")


class TestProxyRegression(PasteCase):
    WINDOWS_PASTE = "catch {%(w)s delete sel.first sel.last}; %(w)s insert insert {eingefügt}"

    def test_tcl_catch_of_delete_without_selection_does_not_leave_mainloop(self):
        ev = lambda script: (lambda: self.root.tk.eval(script % {"w": self.text._w}))
        self.in_mainloop(ev(self.WINDOWS_PASTE))     # vor 2.2.1: TclError aus mainloop()
        self.assertEqual(self.content(), "eingefügt")

    def test_tk_default_cut_copy_paste_without_selection(self):
        self.clip("zwischenablage")
        calls = [lambda p=proc: self.root.tk.call(p, self.text._w)
                 for proc in ("tk_textCut", "tk_textCopy", "tk_textPaste")]
        self.in_mainloop(*calls)
        self.assertIn("zwischenablage", self.content())

    def test_errors_still_reach_tcl_and_python_unchanged(self):
        with self.assertRaises(tk.TclError) as ctx:
            self.text.delete("sel.first", "sel.last")
        self.assertIn("sel", str(ctx.exception))
        self.assertEqual(self.root.tk.eval("catch {%s index sel.first}" % self.text._w), "1")
        self.assertEqual(self.root.tk.eval("catch {%s get 1.0 end}" % self.text._w), "0")

    def test_changes_still_reported_only_after_success(self):
        before = self.app.version
        self.text.insert("1.0", "abc")
        self.assertGreater(self.app.version, before)
        mid = self.app.version
        try:
            self.text.delete("sel.first", "sel.last")
        except tk.TclError:
            pass
        self.assertEqual(self.app.version, mid)

    def test_typing_over_selection_and_backspace_delete(self):
        self.text.insert("1.0", "hallo welt")
        self.text.tag_add("sel", "1.0", "1.5")
        self.text.mark_set("insert", "1.5")
        self.press(self.text, "<KeyPress-x>")      # Tippen über die Auswahl ersetzt sie
        self.assertEqual(self.content(), "x welt")
        self.text.mark_set("insert", "1.0")
        self.press(self.text, "<BackSpace>")      # am Anfang: nichts zu löschen, kein Fehler
        self.press(self.text, "<Delete>")
        self.assertEqual(self.content()[:1], " ")

    def test_error_in_change_callback_does_not_kill_editing(self):
        boom = mock.Mock(side_effect=RuntimeError("Test-Fehler"))
        self.app.editor.on_change = boom
        seen = []
        self.root.report_callback_exception = lambda *a: seen.append(a[1])
        self.text.insert("1.0", "abc")
        self.assertEqual(self.content(), "abc")
        self.assertTrue(seen and isinstance(seen[0], RuntimeError))


class TestPasteHandlers(PasteCase):
    def test_plain_paste(self):
        self.clip("hallo welt")
        self.paste()
        self.assertEqual(self.content(), "hallo welt")

    def test_crlf_becomes_lf(self):
        self.clip("a\r\nb\r\nc")
        self.paste()
        self.assertEqual(self.content(), "a\nb\nc")
        self.assertNotIn("\r", self.text.get("1.0", "end"))

    def test_emoji_and_non_bmp(self):
        self.clip("x😀y𝒜z äöü")
        self.paste()
        self.assertEqual(self.content(), "x😀y𝒜z äöü")
        self.assertEqual(self.text.get("1.0", "end-1c")[1], "😀")

    def test_large_text(self):
        big = "zeile äöü ünd so weiter\n" * 20_000
        self.clip(big)
        start = time.time()
        self.paste()
        self.pump(200)
        self.assertEqual(self.content(), big)
        self.assertLess(time.time() - start, 20)

    def test_empty_clipboard_and_non_text_clipboard(self):
        self.text.insert("1.0", "bleibt")
        self.root.clipboard_clear()
        self.paste()                       # leer: kein Fehler, Text unverändert
        self.assertEqual(self.content(), "bleibt")
        with mock.patch.object(self.root, "clipboard_get", side_effect=tk.TclError("CLIPBOARD "
                               "selection doesn't exist or form \"UTF8_STRING\" not defined")):
            self.assertEqual(self.app.on_paste(), "break")
        self.assertEqual(self.content(), "bleibt")

    def test_other_error_while_inserting_is_reported_not_raised(self):
        self.clip("x")
        with mock.patch.object(self.app.statusbar, "show_message") as msg, \
                mock.patch.object(self.text, "insert", side_effect=tk.TclError("kaputt")):
            self.assertEqual(self.app.on_paste(), "break")
        self.assertIn("kaputt", msg.call_args[0][0])

    def test_selection_is_replaced_and_undo_is_one_step(self):
        self.text.insert("1.0", "eins zwei drei")
        self.text.edit_reset()
        self.text.tag_add("sel", "1.5", "1.9")
        self.clip("ZWEI")
        self.paste()
        self.assertEqual(self.content(), "eins ZWEI drei")
        self.press(self.text, "<Control-z>")
        self.assertEqual(self.content(), "eins zwei drei")

    def test_undo_and_redo_after_plain_paste(self):
        self.clip("abc")
        self.paste()
        self.press(self.text, "<Control-z>")
        self.assertEqual(self.content(), "")
        self.press(self.text, "<Control-y>")
        self.assertEqual(self.content(), "abc")

    def test_shift_insert_and_menu_paste(self):
        self.clip("A")
        self.press(self.text, "<Shift-Insert>")
        self.text.focus_force()
        self.text.event_generate("<<Paste>>")          # so ruft das Menü „Einfügen“ auf
        self.pump(60)
        self.assertEqual(self.content(), "AA")

    def test_read_only_blocks_paste_but_allows_copy(self):
        self.text.insert("1.0", "fest")
        self.app.read_only = True
        self.clip("neu")
        self.paste()
        self.assertEqual(self.content(), "fest")
        self.text.tag_add("sel", "1.0", "1.4")
        self.app.on_cut()                                  # kopiert, löscht aber nicht
        self.assertEqual(self.content(), "fest")
        self.assertEqual(self.root.clipboard_get(), "fest")

    def test_copy_cut_select_all(self):
        self.text.insert("1.0", "eins zwei")
        self.press(self.text, "<Control-c>")               # ohne Auswahl: nichts, kein Fehler
        self.press(self.text, "<Control-x>")
        self.assertEqual(self.content(), "eins zwei")
        self.press(self.text, "<Control-a>")
        self.press(self.text, "<Control-c>")
        self.assertEqual(self.root.clipboard_get(), "eins zwei")
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", "1.0", "1.4")
        self.press(self.text, "<Control-x>")
        self.assertEqual(self.content(), " zwei")
        self.assertEqual(self.root.clipboard_get(), "eins")

    def test_context_menu_entries(self):
        created = []
        with mock.patch.object(tk.Menu, "tk_popup", lambda m, x, y: created.append(m)):
            self.app.show_context_menu(mock.Mock(x_root=10, y_root=10))
            self.text.insert("1.0", "abc")
            self.text.tag_add("sel", "1.0", "1.2")
            self.app.show_context_menu(mock.Mock(x_root=10, y_root=10))
        no_sel, with_sel = created
        labels = [no_sel.entrycget(i, "label") for i in (0, 1, 2, 4)]
        self.assertEqual(labels, ["Ausschneiden", "Kopieren", "Einfügen", "Alles markieren"])
        self.assertEqual(no_sel.entrycget(0, "state"), "disabled")
        self.assertEqual(with_sel.entrycget(0, "state"), "normal")
        self.assertEqual(with_sel.entrycget(1, "state"), "normal")


class TestCrashGuard(GuiTestCase):
    def setUp(self):
        super().setUp()
        crash_guard._state["dialogs"] = 0
        self.old_hook = crash_guard.sys.excepthook

    def tearDown(self):
        crash_guard.sys.excepthook = self.old_hook
        super().tearDown()

    def test_log_is_written_next_to_settings(self):
        try:
            raise ValueError("Testfehler 123")
        except ValueError:
            import sys
            path = crash_guard.write_crash_log(*sys.exc_info(), where="Test")
        self.assertEqual(path, crash_guard.crash_log_path())
        self.assertEqual(path.name, "crash.log")
        text = path.read_text(encoding="utf-8")
        for part in ("Testfehler 123", "ValueError", "Ort: Test", "FederCode 3."):
            self.assertIn(part, text)

    def test_callback_error_is_logged_and_shown_not_fatal(self):
        crash_guard.install(self.root)
        self.root.after(10, lambda: 1 / 0)
        with mock.patch("federcode_app.crash_guard.messagebox.showerror") as box:
            self.pump(150)
        self.assertEqual(box.call_count, 1)
        self.assertIn("ZeroDivisionError", crash_guard.crash_log_path().read_text("utf-8"))
        self.assertTrue(self.root.winfo_exists())

    def test_dialog_count_is_limited(self):
        crash_guard.install(self.root)
        with mock.patch("federcode_app.crash_guard.messagebox.showerror") as box:
            for _ in range(10):
                try:
                    raise RuntimeError("x")
                except RuntimeError:
                    import sys
                    crash_guard._report(*sys.exc_info())
        self.assertEqual(box.call_count, crash_guard.MAX_DIALOGS)

    def test_excepthook_installed_and_never_raises(self):
        crash_guard.install(self.root)
        with mock.patch("federcode_app.crash_guard.messagebox.showerror", side_effect=OSError):
            crash_guard.sys.excepthook(ValueError, ValueError("boom"), None)   # darf nicht werfen
        self.assertIn("boom", crash_guard.crash_log_path().read_text("utf-8"))

    def test_run_mainloop_survives_error_in_tcl_command(self):
        crash_guard.install(self.root)

        def bad():
            raise RuntimeError("TCL-Befehl kaputt")
        self.root.createcommand("fc_bad", bad)
        self.root.after(20, lambda: self.root.tk.eval("fc_bad"))
        self.root.after(120, self.root.quit)
        with mock.patch("federcode_app.crash_guard.messagebox.showerror"):
            crash_guard.run_mainloop(self.root)
        self.assertIn("TCL-Befehl kaputt", crash_guard.crash_log_path().read_text("utf-8"))
        self.assertTrue(self.root.winfo_exists())

    def test_guarded_wrapper(self):
        crash_guard.install(self.root)
        with mock.patch("federcode_app.crash_guard.messagebox.showerror"):
            self.assertIsNone(crash_guard.guarded(self.root, lambda: 1 / 0)())
        self.assertEqual(crash_guard.guarded(self.root, lambda a: a + 1)(1), 2)


class TestLogWithoutWindow(unittest.TestCase):
    def test_unwritable_location_does_not_raise(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {"APPDATA": os.path.join(tmp, "datei"), "FEDERCODE_CONFIG_DIR": os.path.join(tmp, "datei")}):
            open(os.path.join(tmp, "datei"), "w").close()       # Ordnername ist eine Datei
            self.assertIsNone(crash_guard.write_crash_log(ValueError, ValueError("x"), None))


if __name__ == "__main__":
    unittest.main()
