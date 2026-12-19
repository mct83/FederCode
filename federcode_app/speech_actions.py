# -*- coding: utf-8 -*-
"""
speech_actions.py – Diktat-Knopf (Statusleiste „Diktat“, Taste F9, Menü Extras).

Mixin für FederCodeApp (app.py); die Technik steckt in speech_input.py.
    Windows, Methode "win_h" (Standard): Cursor ins Textfeld, warten bis Strg/Umschalt/Alt
        losgelassen sind, dann Win+H senden → Windows-Spracheingabe tippt ins Textfeld.
    Windows, Methode "sapi": PowerShell-Erkennung starten/stoppen; Statusleiste „● Hört zu …“;
        erkannter Text wird an der Cursorposition eingefügt (ein Rückgängig-Schritt je Satz).
    macOS: Hinweis auf das System-Diktat (zweimal Fn bzw. Globus-Taste). Linux: Hinweis „nicht verfügbar“.
Schnittstelle (auf der App):
    speech_available() -> bool    toggle_dictation(event=None)    set_speech_mode(modus)
    set_speech_lang(sprache)      stop_dictation()                mic_label() -> str
Einstellungen: speech_mode ("win_h" | "sapi"), speech_lang ("de-DE" | "en-US").
"""

from tkinter import messagebox

from . import speech_input
from .i18n import N_, tr
from .platform_keys import IS_MAC, IS_WIN
from .settings import save_settings
from .spell_actions import spell_fake

SPEECH_MODES = {"win_h": N_("Windows-Spracheingabe (Win+H)"),
                "sapi": N_("Klassische Spracherkennung (SAPI)")}
SAPI_ERRORS = {
    "NOSPEECH": N_("System.Speech fehlt (PowerShell/.NET)."),
    "NORECOGNIZER": N_("Für diese Sprache ist keine Spracherkennung installiert "
                       "(Windows-Einstellungen → Zeit und Sprache → Sprache → Sprachpaket "
                       "mit „Spracherkennung“)."),
    "NOMIC": N_("Kein Mikrofon gefunden."),
}
MAC_HINT = N_("Auf dem Mac bitte das Diktat von macOS benutzen: zweimal die Fn-Taste (Globus-Taste) "
              "drücken (Systemeinstellungen → Tastatur → Diktat).")


class SpeechActions:
    def speech_available(self) -> bool:
        return IS_WIN or spell_fake()

    def mic_label(self) -> str:
        sapi = self.__dict__.get("_sapi")
        return tr("● Hört zu …") if sapi is not None and sapi.running else tr("Diktat")

    def _mic_status(self, message=None):
        self.statusbar.set_mic(self.mic_label())
        if message:
            self.statusbar.show_message(message)

    def toggle_dictation(self, event=None):
        if IS_MAC:
            messagebox.showinfo(tr("Diktat"), tr(MAC_HINT), parent=self.root)
        elif not self.speech_available():
            self.statusbar.show_message(tr("Diktat gibt es nur unter Windows."))
        elif self.__dict__.get("_sapi") is not None:
            self.stop_dictation(tr("Diktat beendet."))
        elif self.read_only:
            self.statusbar.show_message(tr("Schreibgeschützt – Diktat nicht möglich."))
        elif self.settings["speech_mode"] == "sapi":
            self._start_sapi()
        else:
            self.text.focus_force()
            self._win_h_wait = 0
            self.root.after(150, self._send_win_h)
        return "break"

    # ------------------------------------------------- Windows-Spracheingabe
    def _send_win_h(self):
        if speech_input.modifiers_down() and self._win_h_wait < 20:   # max. 2 s warten
            self._win_h_wait += 1
            self.root.after(100, self._send_win_h)
            return
        self.text.focus_force()
        if speech_input.send_win_h():
            self._mic_status(tr("Windows-Spracheingabe geöffnet – jetzt sprechen. "
                                "Beenden: F9 oder Win+H."))
        else:
            self._mic_status(tr("Win+H konnte nicht gesendet werden. Bitte Win+H selbst drücken "
                                "oder Methode „Klassische Spracherkennung“ wählen."))

    # ------------------------------------------------- klassische Erkennung
    def _start_sapi(self, command=None):
        sapi = speech_input.SapiDictation(command or speech_input.sapi_command(
            self.settings["speech_lang"]))
        try:
            sapi.start()
        except OSError as err:
            self._mic_status(tr("Diktat konnte nicht starten: {err}", err=err))
            return
        self._sapi = sapi
        self._dictated_any = False
        self._clear_dictation_marks()
        self._mic_status(tr("Diktat startet …"))
        self.root.after(100, self._poll_sapi)

    def _poll_sapi(self):
        sapi = self.__dict__.get("_sapi")
        if sapi is None:
            return
        for kind, value in sapi.poll():
            if kind == "ready":
                self._mic_status(tr("Hört zu … (F9 = beenden)"))
            elif kind == "text" and value:
                self._insert_dictated(value)
            elif kind == "error":
                self.stop_dictation(tr("Diktat nicht möglich: {err}",
                                       err=tr(SAPI_ERRORS.get(value, value))))
                return
            elif kind == "end":
                self.stop_dictation(tr("Diktat beendet."))
                return
        self.root.after(150, self._poll_sapi)

    def _clear_dictation_marks(self):
        for mark in ("fc_dict_start", "fc_dict_end"):
            try:
                self.text.mark_unset(mark)
            except Exception:
                pass

    def _insert_dictated(self, words: str):
        if self.read_only:
            return
        before = self.text.get("insert -1c", "insert")
        if before and not before.isspace():
            words = " " + words
        if not self.__dict__.get("_dictated_any"):
            self.text.mark_set("fc_dict_start", "insert")
            self.text.mark_gravity("fc_dict_start", "left")
        with self.editor.undo_block():
            self.text.insert("insert", words)
        self.text.mark_set("fc_dict_end", "insert")
        self.text.mark_gravity("fc_dict_end", "right")
        self._dictated_any = True
        self.text.see("insert")

    def stop_dictation(self, message=None):
        sapi, self._sapi = self.__dict__.get("_sapi"), None
        had_dictation = bool(sapi is not None and self.__dict__.get("_dictated_any"))
        if sapi is not None:
            sapi.stop()
        self._mic_status(message)
        if had_dictation and self.settings.get("dictation_ai_polish", False):
            opener = getattr(self, "_dictation_polish_opener", None)
            self.root.after(50, lambda: (
                self.open_dictation_polish(opener=opener)
                if self.root.winfo_exists() else None
            ))

    # ------------------------------------------------------- Einstellungen
    def set_speech_mode(self, mode):
        self.stop_dictation()
        self.settings["speech_mode"] = mode
        save_settings(self.settings)

    def set_speech_lang(self, lang):
        self.stop_dictation()
        self.settings["speech_lang"] = lang
        save_settings(self.settings)
