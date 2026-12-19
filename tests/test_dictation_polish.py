# -*- coding: utf-8 -*-
"""
test_dictation_polish.py – Unit- und GUI-Tests für Diktat → KI-Feinschliff (3.1.0).

Zweck:     Prüft alle 5 Modi, DE/EN-Prompt-Erzeugung, Einstellungs-Persistenz &
           Validierung, gemockten KI-Aufruf, Ersetzen/Einfügen mit 1-Schritt-Undo
           und Schreibschutz, Theme-Dialog sowie den Auto-Trigger nach Diktat.
Schnittstelle: unittest.TestCase / GuiTestCase
"""

import json
import os
import tempfile
import unittest
from unittest import mock

from federcode_app.command_palette import collect_commands
from federcode_app.dictation_polish import (
    POLISH_MODE_LABELS,
    POLISH_MODE_ORDER,
    apply_polish_result,
    build_polish_prompt,
    open_dictation_polish,
    resolve_polish_target,
    run_dictation_polish,
)
from federcode_app.settings import (
    DEFAULT_SETTINGS,
    export_settings,
    import_settings,
    load_settings,
    reset_settings,
    save_settings,
)
from federcode_app.themes import THEME_ORDER
from tests.gui_base import GuiTestCase


class _FakeResponse:
    def __init__(self, reply_text: str):
        payload = {"choices": [{"message": {"content": reply_text}}]}
        self._data = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestDictationPolishLogic(unittest.TestCase):
    def test_all_five_modes_and_prompts_de_en(self):
        self.assertEqual(POLISH_MODE_ORDER, ("clean", "note", "checklist", "email", "minutes"))
        sample = "ähm morgen bitte das angebot schicken und ähm rechnung prüfen"
        for mode in POLISH_MODE_ORDER:
            self.assertIn(mode, POLISH_MODE_LABELS)
            p_de = build_polish_prompt(mode, sample, lang="de")
            p_en = build_polish_prompt(mode, sample, lang="en")
            self.assertIn(sample, p_de)
            self.assertIn(sample, p_en)
            self.assertNotEqual(p_de, p_en)
        # Fallback bei unbekanntem Modus auf "clean"
        self.assertEqual(
            build_polish_prompt("unknown_mode", sample, lang="de"),
            build_polish_prompt("clean", sample, lang="de"),
        )

    def test_settings_persistence_validation_and_reset(self):
        self.assertIs(DEFAULT_SETTINGS["dictation_ai_polish"], False)
        self.assertEqual(DEFAULT_SETTINGS["dictation_polish_mode"], "clean")

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {"APPDATA": tmp, "XDG_CONFIG_HOME": tmp, "FEDERCODE_CONFIG_DIR": tmp}):
                s = load_settings()
                s["dictation_ai_polish"] = True
                s["dictation_polish_mode"] = "checklist"
                s["recent_files"] = ["a.txt"]
                s["window_geometry"] = "1111x777"
                s["window_zoomed"] = True
                self.assertTrue(save_settings(s))

                reloaded = load_settings()
                self.assertTrue(reloaded["dictation_ai_polish"])
                self.assertEqual(reloaded["dictation_polish_mode"], "checklist")

                # Ungültige Werte per Import werden ignoriert (gültige Nachbarn übernommen)
                bad_path = os.path.join(tmp, "bad.json")
                with open(bad_path, "w", encoding="utf-8") as f:
                    json.dump({"theme": "nord", "dictation_polish_mode": "invalid",
                               "dictation_ai_polish": "yes"}, f)
                merged = import_settings(bad_path, reloaded)
                self.assertEqual(merged["theme"], "nord")
                self.assertEqual(merged["dictation_polish_mode"], "checklist")
                self.assertTrue(merged["dictation_ai_polish"])

                # Export/Import gültiger Werte
                good_path = os.path.join(tmp, "good.json")
                export_settings(reloaded, good_path)
                base = reset_settings(reloaded)
                self.assertIs(base["dictation_ai_polish"], False)
                self.assertEqual(base["dictation_polish_mode"], "clean")
                self.assertEqual(base["recent_files"], ["a.txt"])
                self.assertEqual(base["window_geometry"], "1111x777")
                self.assertTrue(base["window_zoomed"])

                imported = import_settings(good_path, base)
                self.assertTrue(imported["dictation_ai_polish"])
                self.assertEqual(imported["dictation_polish_mode"], "checklist")


class TestDictationPolishGui(GuiTestCase):
    def test_target_resolution_priority(self):
        self.text.insert("1.0", "Anfang ")
        self.app._dictated_any = False
        self.app._insert_dictated("ähm diktierter teil")
        self.text.insert("end", " Ende")

        # Ohne Auswahl: zuletzt diktierter Abschnitt wird erkannt
        txt, src = resolve_polish_target(self.app)
        self.assertEqual(src, "dictation")
        self.assertIn("diktierter teil", txt)

        # Mit Auswahl: Auswahl hat Vorrang
        self.text.tag_add("sel", "1.0", "1.6")
        txt2, src2 = resolve_polish_target(self.app)
        self.assertEqual(src2, "selection")
        self.assertEqual(txt2, "Anfang")

        # Ohne Auswahl und ohne Diktat-Marken: gesamtes Dokument
        self.text.tag_remove("sel", "1.0", "end")
        self.app._clear_dictation_marks()
        txt3, src3 = resolve_polish_target(self.app)
        self.assertEqual(src3, "document")
        self.assertIn("Anfang", txt3)

    def test_apply_replace_undo_and_readonly(self):
        self.text.insert("1.0", "Alt: ")
        self.text.edit_reset()
        self.app._dictated_any = False
        self.app._insert_dictated("ähm hallo welt")
        self.assertTrue(apply_polish_result(self.app, "Hallo Welt.", source="dictation", action="replace"))
        self.assertEqual(self.content(), "Alt: Hallo Welt.")

        # 1-Schritt-Undo stellt den vorherigen Zustand wieder her
        self.text.edit_undo()
        self.assertIn("ähm hallo welt", self.content())

        # Schreibschutz blockiert Ersetzen und Einfügen
        self.app.read_only = True
        self.assertFalse(apply_polish_result(self.app, "Neu", source="document", action="replace"))
        self.assertFalse(apply_polish_result(self.app, "Neu", source="document", action="insert"))
        self.app.read_only = False

    def test_mocked_ai_run_and_dialog_all_themes(self):
        self.text.insert("1.0", "ähm milch kaufen und ähm rechnung zahlen")
        done = []

        def fake_opener(req, timeout=30):
            return _FakeResponse("- [ ] Milch kaufen\n- [ ] Rechnung zahlen")

        ok = run_dictation_polish(
            self.app, "checklist", opener=fake_opener,
            on_done=lambda dlg, reply: done.append((dlg, reply)),
        )
        self.assertTrue(ok)
        for _ in range(40):
            self.pump(25)
            if done:
                break
        self.assertEqual(len(done), 1)
        dlg, reply = done[0]
        self.assertIn("- [ ] Milch kaufen", reply)
        dlg.destroy()

        # Dialog in allen 5 Themes sauber öffnbar
        self.app.settings["dictation_polish_mode"] = "email"
        for theme_key in THEME_ORDER:
            self.app.set_theme(theme_key)
            win = open_dictation_polish(self.app, opener=fake_opener)
            self.pump(10)
            self.assertEqual(win._mode_var.get(), "email")
            win.destroy()

    def test_auto_trigger_after_sapi_dictation(self):
        class _DummySapi:
            running = True
            def stop(self):
                self.running = False

        opened = []
        with mock.patch.object(self.app, "open_dictation_polish", side_effect=lambda **kw: opened.append(kw)):
            # Default False: kein Auto-Start
            self.app.settings["dictation_ai_polish"] = False
            self.app._sapi = _DummySapi()
            self.app._dictated_any = False
            self.app._insert_dictated("Test eins")
            self.app.stop_dictation()
            self.pump(80)
            self.assertEqual(len(opened), 0)

            # Aktiviert True: Auto-Start nach diktiertem Text
            self.app.settings["dictation_ai_polish"] = True
            self.app._sapi = _DummySapi()
            self.app._dictated_any = False
            self.app._insert_dictated("Test zwei")
            self.app.stop_dictation()
            self.pump(80)
            self.assertEqual(len(opened), 1)

    def test_command_palette_entry(self):
        labels = [lbl for _cat, lbl, _acc, _cb in collect_commands(self.app)]
        self.assertTrue(any("Feinschliff" in lbl or "Polish" in lbl for lbl in labels))


if __name__ == "__main__":
    unittest.main()
