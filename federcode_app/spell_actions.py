# -*- coding: utf-8 -*-
"""
spell_actions.py – Rechtschreibprüfung im Editor: Ein/Aus, Sprache, rote Unterstreichung,
Vorschläge im Rechtsklick-Menü, „Zum Wörterbuch hinzufügen“ / „Ignorieren“.

Mixin für FederCodeApp (app.py). Nur Windows (oder Testmodus FEDERCODE_SPELL_FAKE=1 mit der
eingebauten Mini-Wortliste); auf macOS/Linux sind Schalter und Menüpunkte ausgeblendet.
Sicherheit: Beim ersten Einschalten (und nach jedem Versionswechsel) läuft ein Selbsttest in
einem eigenen Prozess (spell_selftest.py, im Hintergrund-Thread, Fenster bleibt bedienbar).
Schlägt er fehl, bleibt die Prüfung aus und die Statusleiste nennt den Grund. JEDER Fehler
während der Prüfung schaltet sie ebenfalls aus (Details in crash.log).
Geschwindigkeit: geprüft wird nur der sichtbare Bereich (± SPELL_MARGIN Zeilen), verzögert
(SPELL_DELAY ms nach dem Tippen) und zeilenweise mit Zwischenspeicher.
Schnittstelle (auf der App):
    spell_available() -> bool       toggle_spell(event=None)       set_spell_mode(modus)
    apply_spell_settings()          (nach Laden/Zurücksetzen der Einstellungen)
    schedule_spell(ms)              add_spell_menu_items(menu, index) -> bool
Einstellungen: spellcheck (bool), spell_lang ("de-DE" | "en-US" | "de-DE+en-US"),
               spell_selftest_ok ("<Version>|<Sprachen>" nach bestandenem Selbsttest).
"""

import os
import threading

from . import VERSION, crash_guard
from .i18n import tr
from .platform_keys import IS_WIN
from .settings import save_settings
from .themes import is_dark_theme
from .spell_backend import MODE_SHORT, check_lines, mask_text, open_checker
from .textindex import LineIndex

SPELL_TAG = "spell_error"
SPELL_DELAY = 400
SPELL_MARGIN = 20
FAKE_ENV = "FEDERCODE_SPELL_FAKE"


def spell_fake() -> bool:
    return os.environ.get(FAKE_ENV) == "1"


class SpellActions:
    # ------------------------------------------------------------ Zustand
    def spell_available(self) -> bool:
        return IS_WIN or spell_fake()

    def _spell_state(self):
        st = self.__dict__.get("_spell")
        if st is None:
            st = self._spell = {"checker": None, "cache": {}, "ignored": set(),
                                "testing": False, "result": None, "langs": []}
        return st

    def _passed_languages(self):
        stamp = self.settings.get("spell_selftest_ok", "")
        version, _sep, langs = stamp.partition("|")
        return langs.split(",") if version == VERSION and langs else None

    def spell_label(self) -> str:
        st = self._spell_state()
        if st["testing"]:
            return "ABC …"
        if st["checker"] is not None:
            return "ABC ✓ " + MODE_SHORT.get("+".join(st["langs"]), "")
        return "ABC ✗"

    def _spell_status(self, message=None):
        self.statusbar.set_spell(self.spell_label())
        if "spellcheck" in self.vars:       # Menü-Häkchen und Auswahlpunkte nachführen
            self.vars["spellcheck"].set(self._spell_state()["checker"] is not None)
            for key in ("spell_lang", "speech_mode", "speech_lang"):
                self.vars[key].set(self.settings[key])
        if message:
            self.statusbar.show_message(message)

    # ------------------------------------------------------- Ein / Aus
    def toggle_spell(self, event=None):
        if not self.spell_available():
            self.statusbar.show_message(tr("Rechtschreibprüfung gibt es nur unter Windows."))
        elif self._spell_state()["checker"] is not None:
            self.disable_spell(tr("Rechtschreibprüfung aus."))
        else:
            self.enable_spell()
        return "break"

    def enable_spell(self):
        st = self._spell_state()
        if st["testing"]:
            return
        if spell_fake() or self._passed_languages() is not None:
            self._open_spell()
            return
        st["testing"], st["result"] = True, None
        self._spell_status(tr("Rechtschreibprüfung: Selbsttest läuft …"))

        def worker():
            from .spell_selftest import run_selftest
            st["result"] = run_selftest()
        threading.Thread(target=worker, daemon=True).start()
        self.root.after(200, self._poll_selftest)

    def _poll_selftest(self):
        st = self._spell_state()
        if st["result"] is None:
            self.root.after(200, self._poll_selftest)
            return
        st["testing"] = False
        res = st["result"]
        if res["ok"]:
            self.settings["spell_selftest_ok"] = f"{VERSION}|{','.join(res['languages'])}"
            self._open_spell()
        else:
            self.settings["spellcheck"] = False
            save_settings(self.settings)
            self._spell_status(tr("Rechtschreibprüfung bleibt aus – Selbsttest fehlgeschlagen: "
                                  "{err}", err=res["error"] or "?"))

    def _open_spell(self):
        st = self._spell_state()
        self._close_checker()
        try:
            checker, used, missing = open_checker(self.settings["spell_lang"], fake=spell_fake(),
                                                  available=self._passed_languages())
        except Exception as err:
            self.spell_failed(err)
            return
        if checker is None:
            self.settings["spellcheck"] = False
            save_settings(self.settings)
            self._spell_status(tr("Rechtschreibprüfung: Sprache nicht installiert ({langs}).",
                                  langs=", ".join(missing)))
            return
        st["checker"], st["langs"] = checker, used
        st["cache"] = {}
        self.settings["spellcheck"] = True
        save_settings(self.settings)
        msg = tr("Rechtschreibprüfung an.")
        if missing:
            msg += " " + tr("Nicht installiert: {langs}", langs=", ".join(missing))
        self._spell_status(msg)
        self.schedule_spell(0)

    def _close_checker(self):
        st = self._spell_state()
        checker, st["checker"] = st["checker"], None
        if checker is not None:
            try:
                checker.close()
            except Exception:
                pass

    def disable_spell(self, message=None, save=True):
        self._close_checker()
        self.text.tag_remove(SPELL_TAG, "1.0", "end")
        self.settings["spellcheck"] = False
        if save:
            save_settings(self.settings)
        self._spell_status(message)

    def spell_failed(self, err):
        crash_guard.write_crash_log(type(err), err, err.__traceback__, "Rechtschreibprüfung")
        self.disable_spell(tr("Rechtschreibprüfung wegen eines Fehlers ausgeschaltet: {err}",
                              err=err))

    def set_spell_mode(self, mode):
        self.settings["spell_lang"] = mode
        save_settings(self.settings)
        if self._spell_state()["checker"] is not None:
            self._open_spell()
        else:
            self._spell_status()

    def apply_spell_settings(self):
        """Nach Start/Einstellungsdialog/Zurücksetzen: gewünschten Zustand herstellen."""
        self.text.tag_configure(SPELL_TAG, underline=True)
        try:
            self.text.tag_configure(SPELL_TAG, underlinefg="#ff5f5f" if is_dark_theme(self.settings["theme"]) else "#d00000")
        except Exception:      # sehr altes Tk ohne -underlinefg
            pass
        self.text.tag_raise(SPELL_TAG)
        st = self._spell_state()
        want = bool(self.settings["spellcheck"]) and self.spell_available()
        if want and st["checker"] is None and not st["testing"]:
            self.enable_spell()
        elif not want and st["checker"] is not None:
            self.disable_spell(save=False)
        elif want and st["checker"] is not None and \
                "+".join(st["langs"]) != self.settings["spell_lang"]:
            self._open_spell()
        else:
            self._spell_status()

    # ---------------------------------------------------------- Prüfen
    def schedule_spell(self, delay=SPELL_DELAY):
        if self._spell_state()["checker"] is not None:
            self._debounce("spell", delay, self.run_spell)

    def run_spell(self):
        st = self._spell_state()
        if st["checker"] is None:
            return
        try:
            first = int(self.text.index("@0,0").split(".")[0])
            last = int(self.text.index(f"@0,{self.text.winfo_height()}").split(".")[0])
            total = int(self.text.index("end-1c").split(".")[0])
            first, last = max(1, first - SPELL_MARGIN), min(total, last + SPELL_MARGIN)
            chunk = self.text.get(f"{first}.0", f"{last}.0 lineend")
            masked = mask_text(chunk, self.lang)
            hits = check_lines(st["checker"], masked, st["cache"])
            idx = LineIndex(chunk, first, self.editor.astral_units)
            self.text.tag_remove(SPELL_TAG, f"{first}.0", f"{last}.0 lineend")
            ranges = []
            for pos, length, word, _action, _repl in hits:
                if word.lower() not in st["ignored"]:
                    ranges += [idx.to_index(pos), idx.to_index(pos + length)]
            if ranges:
                self.text.tag_add(SPELL_TAG, *ranges)
        except Exception as err:
            self.spell_failed(err)

    # ------------------------------------------------- Rechtsklick-Menü
    def add_spell_menu_items(self, menu, index) -> bool:
        """Vorschläge für das Wort unter `index` oben ins Menü. True = Einträge hinzugefügt."""
        st = self._spell_state()
        if st["checker"] is None or SPELL_TAG not in self.text.tag_names(index):
            return False
        rng = self.text.tag_prevrange(SPELL_TAG, f"{index} +1c")
        if not rng:
            return False
        start, end = rng
        word = self.text.get(start, end)
        try:
            suggestions = st["checker"].suggest(word)[:8]
        except Exception as err:
            self.spell_failed(err)
            return False
        state = "disabled" if self.read_only else "normal"
        for s in suggestions:
            menu.add_command(label=s, state=state,
                             command=lambda s=s: self._replace_word(start, end, s))
        if not suggestions:
            menu.add_command(label=tr("(keine Vorschläge)"), state="disabled")
        menu.add_separator()
        menu.add_command(label=tr("„{word}“ zum Wörterbuch hinzufügen", word=word),
                         command=lambda: self._spell_learn(word, add=True))
        menu.add_command(label=tr("Ignorieren (bis zum Beenden)"),
                         command=lambda: self._spell_learn(word, add=False))
        menu.add_separator()
        return True

    def _replace_word(self, start, end, new):
        if self.read_only:
            return
        with self.editor.undo_block():
            self.text.delete(start, end)
            self.text.insert(start, new)
        self.schedule_spell(0)

    def _spell_learn(self, word, add):
        st = self._spell_state()
        try:
            if add:
                st["checker"].add(word)
            else:
                st["checker"].ignore(word)
                st["ignored"].add(word.lower())
        except Exception as err:
            self.spell_failed(err)
            return
        st["cache"] = {}
        self.schedule_spell(0)

