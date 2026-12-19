# -*- coding: utf-8 -*-
"""Diktat: Win+H-Tastendrücke, PowerShell-Erkennung (hier durch ein kleines Python-Skript
ersetzt, das wie der Erkennungsprozess antwortet) und der Diktat-Knopf im Editor."""
import base64
import ctypes
import os
import sys
import time
import unittest
from unittest import mock

from federcode_app import speech_actions, speech_input, spell_actions
from tests.gui_base import GuiTestCase


def fake_recognizer(*lines, stay=False):
    code = "import sys, time\n" + "".join(
        f"print({line!r}, flush=True)\n" for line in lines) + ("time.sleep(30)\n" if stay else "")
    # -X utf8: der Echo-Prozess muss wie das echte PowerShell-Skript UTF-8 ausgeben,
    # sonst senden Umlaute auf Windows cp1252-Bytes und SapiDictation liest Müll.
    return [sys.executable, "-X", "utf8", "-c", code]


class TestSpeechInput(unittest.TestCase):
    def test_win_h_sequence(self):
        keys = [(i.u.ki.wVk, i.u.ki.dwFlags) for i in speech_input.win_h_inputs()]
        self.assertEqual(keys, [(0x5B, 1), (0x48, 0), (0x48, 2), (0x5B, 3)])
        self.assertTrue(all(i.type == 1 for i in speech_input.win_h_inputs()))

    @unittest.skipUnless(sys.platform == "win32", "Strukturgröße nur unter Windows sinnvoll")
    def test_input_size_matches_windows(self):
        self.assertEqual(ctypes.sizeof(speech_input.INPUT), 40 if sys.maxsize > 2**32 else 28)

    @unittest.skipIf(sys.platform == "win32", "nur ohne Windows")
    def test_no_keys_sent_without_windows(self):
        self.assertFalse(speech_input.send_win_h())
        self.assertFalse(speech_input.modifiers_down())

    def test_sapi_script_and_command(self):
        self.assertIn("'en-US'", speech_input.sapi_script("en-US"))
        self.assertIn("'de-DE'", speech_input.sapi_script("xx; Remove-Item"))
        cmd = speech_input.sapi_command("de-DE")
        self.assertEqual(cmd[0], "powershell.exe")
        script = base64.b64decode(cmd[-1]).decode("utf-16-le")
        self.assertIn("DictationGrammar", script)
        self.assertIn("SetInputToDefaultAudioDevice", script)

    def wait_events(self, sapi, until="end"):
        events, end = [], time.time() + 20
        while time.time() < end:
            events += sapi.poll()
            if any(k == until for k, _v in events):
                return events
            time.sleep(0.02)
        return events

    def test_sapi_reader(self):
        sapi = speech_input.SapiDictation(fake_recognizer("READY", "TEXT:Hallo Welt", "rauschen",
                                                          "TEXT:Grüße"))
        sapi.start()
        events = self.wait_events(sapi)
        self.assertEqual(events[:3], [("ready", ""), ("text", "Hallo Welt"), ("text", "Grüße")])
        self.assertEqual(events[-1], ("end", 0))

    def test_sapi_error_and_stop(self):
        sapi = speech_input.SapiDictation(fake_recognizer("ERROR:NORECOGNIZER"))
        sapi.start()
        self.assertIn(("error", "NORECOGNIZER"), self.wait_events(sapi))
        sapi = speech_input.SapiDictation(fake_recognizer("READY", stay=True))
        sapi.start()
        self.wait_events(sapi, "ready")
        self.assertTrue(sapi.running)
        sapi.stop()
        self.wait_events(sapi)
        self.assertFalse(sapi.running)


class SpeechGui(GuiTestCase):
    def setUp(self):
        self.fake_env = mock.patch.dict(os.environ, {spell_actions.FAKE_ENV: "1"})
        self.fake_env.start()
        super().setUp()

    def tearDown(self):
        self.app.stop_dictation()
        super().tearDown()
        self.fake_env.stop()

    def wait_for(self, cond, secs=15):
        end = time.time() + secs
        while time.time() < end and not cond():
            self.pump(50)
        return cond()


class TestSpeechGui(SpeechGui):
    def test_mic_button_visible_and_label(self):
        self.assertTrue(self.app.statusbar.lbl_mic.winfo_manager())
        self.assertEqual(self.app.statusbar.lbl_mic.cget("text"), "Diktat")

    def test_sapi_inserts_at_cursor(self):
        self.text.insert("1.0", "Anfang|Ende")
        self.text.mark_set("insert", "1.6")
        self.app._start_sapi(fake_recognizer("READY", "TEXT:Hallo Welt", stay=True))
        self.assertTrue(self.wait_for(lambda: "Hallo" in self.content()))
        self.assertEqual(self.content(), "Anfang Hallo Welt|Ende")
        self.assertEqual(self.app.statusbar.lbl_mic.cget("text"), "● Hört zu …")
        self.app.toggle_dictation()                    # zweiter Druck = beenden
        self.assertEqual(self.app.statusbar.lbl_mic.cget("text"), "Diktat")
        self.app.undo()
        self.assertEqual(self.content(), "Anfang|Ende")

    def test_sapi_error_message(self):
        self.app._start_sapi(fake_recognizer("ERROR:NOMIC"))
        self.assertTrue(self.wait_for(lambda: "Mikrofon" in self.app.statusbar.lbl_fmt.cget("text")))
        self.assertIsNone(self.app._sapi)

    def test_win_h_mode(self):
        with mock.patch.object(speech_input, "send_win_h", return_value=True) as send, \
                mock.patch.object(speech_input, "modifiers_down", side_effect=[True, True, False]):
            self.app.toggle_dictation()
            self.assertTrue(self.wait_for(lambda: send.called, 5))
        self.assertIn("Spracheingabe", self.app.statusbar.lbl_fmt.cget("text"))
        with mock.patch.object(speech_input, "send_win_h", return_value=False):
            self.app.toggle_dictation()
            self.assertTrue(self.wait_for(
                lambda: "nicht gesendet" in self.app.statusbar.lbl_fmt.cget("text"), 5))

    def test_read_only_blocks(self):
        self.app.set_read_only(True)
        self.app.toggle_dictation()
        self.assertIn("Schreibgeschützt", self.app.statusbar.lbl_fmt.cget("text"))

    def test_mode_setting_saved_and_reset(self):
        self.app.set_speech_mode("sapi")
        from federcode_app.settings import load_settings
        self.assertEqual(load_settings()["speech_mode"], "sapi")
        with mock.patch("federcode_app.language_actions.messagebox.askyesno", return_value=True):
            self.app.reset_all_settings()
        self.assertEqual(self.app.settings["speech_mode"], "win_h")


class TestMacHint(GuiTestCase):
    def test_mac_points_to_system_dictation(self):
        with mock.patch.object(speech_actions, "IS_MAC", True), \
                mock.patch.object(speech_actions.messagebox, "showinfo") as info:
            self.app.toggle_dictation()
        self.assertIn("Fn", info.call_args[0][1])

    @unittest.skipIf(sys.platform == "win32", "nur ohne Windows")
    def test_linux_message(self):
        self.app.toggle_dictation()
        self.assertIn("nur unter Windows", self.app.statusbar.lbl_fmt.cget("text"))


if __name__ == "__main__":
    unittest.main()
