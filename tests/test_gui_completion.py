# -*- coding: utf-8 -*-
"""GUI-Tests für Code-Vorschläge und Auto-Schließen (2.4.0).

Tippen wird mit event_generate("<Key>", keysym=…) simuliert; Tk leitet e.char
daraus ab. Popup-Automation läuft über den 250-ms-Timer (pump(400)), manuelles
Öffnen über Strg+Leertaste.
"""
import unittest

from tests.gui_base import GuiTestCase


def tippe(case, keysym):
    """Einzeichen an das Textfeld senden (Fokus wird erzwungen)."""
    case.press(case.text, "<Key>", keysym=keysym)


class TestAutoCloseGui(GuiTestCase):
    def test_klammer_wird_geschlossen(self):
        tippe(self, "parenleft")
        self.assertEqual(self.content(), "()")
        self.assertEqual(self.text.index("insert"), "1.1")   # Cursor in der Mitte

    def test_schliesszeichen_wird_uebersprungen(self):
        tippe(self, "parenleft")
        tippe(self, "parenright")
        self.assertEqual(self.content(), "()")               # nichts doppelt
        self.assertEqual(self.text.index("insert"), "1.2")   # Cursor hinter „()“

    def test_anfuehrungszeichen_wird_geschlossen(self):
        tippe(self, "quotedbl")
        self.assertEqual(self.content(), '""')
        self.assertEqual(self.text.index("insert"), "1.1")

    def test_apostroph_in_wort_bleibt_einfach(self):
        self.text.insert("1.0", "dons")
        self.text.mark_set("insert", "1.3")   # Cursor zwischen „n“ und „s“
        tippe(self, "apostrophe")
        self.assertEqual(self.content(), "don's")            # kein Paar „'s'“
        self.assertEqual(self.text.index("insert"), "1.4")

    def test_markierung_wird_eingeschlossen(self):
        self.text.insert("1.0", "text")
        self.text.tag_add("sel", "1.0", "1.4")
        tippe(self, "parenleft")
        self.assertEqual(self.content(), "(text)")
        marken = tuple(str(m) for m in self.text.tag_ranges("sel"))
        self.assertEqual(marken, ("1.1", "1.5"))   # ausgewählter bleibt markiert

    def test_html_endtag_wird_ergaenzt(self):
        self.app.on_language_choice("html")
        self.text.insert("1.0", "<div")
        self.text.mark_set("insert", "1.4")
        tippe(self, "greater")
        self.assertEqual(self.content(), "<div>\n</div>")
        self.assertEqual(self.text.index("insert"), "2.0")   # vor dem Endtag

    def test_html_void_element_bekommt_kein_endtag(self):
        self.app.on_language_choice("html")
        self.text.insert("1.0", "<br")
        self.text.mark_set("insert", "1.3")
        tippe(self, "greater")
        self.assertEqual(self.content(), "<br>")

    def test_verschachtelte_klammern_funktionieren(self):
        tippe(self, "parenleft")
        tippe(self, "parenleft")
        self.assertEqual(self.content(), "(())")
        self.assertEqual(self.text.index("insert"), "1.2")

    def test_altgr_windows_state_schliesst_geschweifte_und_eckige_klammern(self):
        class FakeEvent:
            def __init__(self, char, state):
                self.char = char
                self.state = state
        self.assertEqual(self.app.on_typed_key(FakeEvent("{", 0x000c)), "break")
        self.assertEqual(self.content(), "{}")
        self.assertEqual(self.app.on_typed_key(FakeEvent("[", 0x20004)), "break")
        self.assertEqual(self.content(), "{[]}")
        # Reines Strg ohne AltGr bleibt blockiert
        self.assertIsNone(self.app.on_typed_key(FakeEvent("(", 0x0004)))

    def test_schalter_aus_schaltet_auch_autoclose_ab(self):
        self.app.statusbar.var_completions.set(False)
        self.app.toggle_completions()
        tippe(self, "parenleft")
        self.assertEqual(self.content(), "(")
        self.app.on_language_choice("html")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "<div")
        self.text.mark_set("insert", "1.4")
        tippe(self, "greater")
        self.assertEqual(self.content(), "<div>")


class TestCompletionGui(GuiTestCase):
    def _tippe_wort(self, wort):
        for zeichen in wort:
            tippe(self, zeichen)

    def _zeilen(self):
        return list(self.app.comp_popup.listbox.get(0, "end"))

    def test_popup_erscheint_beim_tippen(self):
        self.app.on_language_choice("python")
        self._tippe_wort("pr")
        self.pump(400)
        self.assertTrue(self.app.comp_popup.is_open())
        self.assertIn("print", self._zeilen())

    def test_tab_uebernimmt_und_schliesst(self):
        self.app.on_language_choice("python")
        self._tippe_wort("pr")
        self.pump(400)
        self.press(self.text, "<Tab>")
        self.assertEqual(self.content(), "print")
        self.assertFalse(self.app.comp_popup.is_open())

    def test_enter_uebernimmt_auch(self):
        self.app.on_language_choice("python")
        self._tippe_wort("pr")
        self.pump(400)
        self.press(self.text, "<Return>")
        self.assertEqual(self.content(), "print")
        self.assertFalse(self.app.comp_popup.is_open())

    def test_esc_schliesst_ohne_text_zu_aendern(self):
        self.app.on_language_choice("python")
        self._tippe_wort("pr")
        self.pump(400)
        self.assertTrue(self.app.comp_popup.is_open())
        self.press(self.text, "<Escape>")
        self.assertFalse(self.app.comp_popup.is_open())
        self.assertEqual(self.content(), "pr")

    def test_pfeiltasten_aendern_die_auswahl(self):
        self.app.on_language_choice("python")
        self._tippe_wort("as")               # assert, async, await
        self.pump(400)
        zeilen = self._zeilen()
        self.assertGreaterEqual(len(zeilen), 2)
        self.press(self.text, "<Down>")
        self.assertEqual(self.app.comp_popup.selected_index(), 1)
        self.press(self.text, "<Tab>")
        self.assertEqual(self.content(), zeilen[1])
        self.assertFalse(self.app.comp_popup.is_open())

    def test_strg_leertaste_zeigt_sprachliste(self):
        self.app.on_language_choice("python")
        self.press(self.text, "<Control-space>")
        self.pump(100)
        self.assertTrue(self.app.comp_popup.is_open())
        # Ohne Präfix kommt die Sprachliste: die alphabetisch ersten Wörter
        self.assertIn("class", self._zeilen())

    def test_dokumentwoerden_werden_vorgeschlagen(self):
        self.app.on_language_choice("python")
        self.text.insert("end", "banana\nba")
        self.text.mark_set("insert", "end-1c")
        self.press(self.text, "<Control-space>")
        self.pump(100)
        self.assertIn("banana", self._zeilen())

    def test_json_schluessel_aus_dem_dokument(self):
        self.app.on_language_choice("json")
        self.text.insert("end", '{"name": 1, "n')
        self.text.mark_set("insert", "end-1c")
        self.press(self.text, "<Control-space>")
        self.pump(100)
        zeilen = self._zeilen()
        self.assertIn("name", zeilen)
        self.assertLess(zeilen.index("name"), zeilen.index("null"))  # Schlüssel zuerst

    def test_snippet_uebernimmt_mit_cursor_ziel(self):
        self.app.on_language_choice("python")
        self.text.insert("end", "for")
        self.text.mark_set("insert", "end-1c")
        self.press(self.text, "<Control-space>")
        self.pump(100)
        zeilen = self._zeilen()
        self.assertIn("for …", zeilen)
        self.press(self.text, "<Tab>")           # „for …“ ist am Listenanfang
        self.assertEqual(self.content(), "for item in items:\n    pass")
        self.assertEqual(self.text.index("insert"), "1.4")   # ans {:}-Ziel

    def test_cursor_weg_macht_fenster_zu(self):
        self.app.on_language_choice("python")
        self._tippe_wort("pr")
        self.pump(400)
        self.assertTrue(self.app.comp_popup.is_open())
        self.text.mark_set("insert", "1.0")
        self.app.on_cursor_moved()
        self.assertFalse(self.app.comp_popup.is_open())

    def test_schalter_schaltet_vorschlaege_ab_und_an(self):
        self.app.on_language_choice("python")
        self.press(self.text, "<Control-space>")
        self.pump(100)
        self.assertTrue(self.app.comp_popup.is_open())
        self.app.statusbar.var_completions.set(False)
        self.app.toggle_completions()
        self.assertFalse(self.app.comp_popup.is_open())
        self.assertFalse(self.app.settings["completions"])
        self.app.statusbar.var_completions.set(True)
        self.app.toggle_completions()
        self.assertTrue(self.app.settings["completions"])
        self.press(self.text, "<Control-space>")
        self.pump(100)
        self.assertTrue(self.app.comp_popup.is_open())

    def test_cache_aktualisiert_bei_sprachwechsel_auf_json(self):
        self.app.on_language_choice("plain")
        self.text.insert("end", '{"stadt": 1, "st')
        self.text.mark_set("insert", "end-1c")
        self.press(self.text, "<Control-space>")   # füllt Cache für plain
        self.pump(50)
        self.app.on_language_choice("json")        # Sprachwechsel ohne Textänderung
        self.press(self.text, "<Control-space>")
        self.pump(50)
        self.assertIn("stadt", self._zeilen())

    def test_mehrzeiliges_snippet_uebernimmt_einrueckung(self):
        self.app.on_language_choice("python")
        self.text.insert("1.0", "        for")
        self.text.mark_set("insert", "1.end")
        self.press(self.text, "<Control-space>")
        self.pump(50)
        self.press(self.text, "<Tab>")
        self.assertEqual(self.content(), "        for item in items:\n            pass")
        self.assertEqual(self.text.index("insert"), "1.12")

    def test_popup_folgt_cursorspalte_und_klemmt_am_rand(self):
        self.app.on_language_choice("python")
        self.text.insert("1.0", "pr")
        self.text.mark_set("insert", "1.end")
        self.pump(50)
        x0 = self.app._completion_anchor_rect()[0]
        self.text.insert("1.0", "            ")
        self.text.mark_set("insert", "1.end")
        self.pump(50)
        x1 = self.app._completion_anchor_rect()[0]
        self.assertGreater(x1, x0)
        # Randklemmen rechts und unten
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        cx, cy = self.app._clamp_popup_xy(sw - 10, sh - 40, sh - 20, 200, 100)
        self.assertLessEqual(cx + 200, sw)
        self.assertLessEqual(cy + 100, sh)

    def test_zoom_aktualisiert_popup_schrift(self):
        vorher = self.app.editor_font.cget("size")
        self.app.zoom(2)
        self.assertEqual(self.app.editor_font.cget("size"), vorher + 2)
        self.assertEqual(str(self.app.comp_popup.listbox.cget("font")),
                         str(self.app.editor_font))


if __name__ == "__main__":
    unittest.main()