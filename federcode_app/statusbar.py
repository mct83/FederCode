# -*- coding: utf-8 -*-
"""
statusbar.py – Statusleiste unten.

Links:  Dateiname (+ „geändert“/„gespeichert“), Sprach-Auswahl, Schalter „Rahmen“
        und „Vorschläge“, nur Windows: Rechtschreibung „ABC ✓ DE“
        (Klick = ein/aus, Rechtsklick = Sprache)
        und „Diktat“ (Klick = Diktat starten/beenden).
Rechts: Format-Info (z. B. „CSV: 12 Zeilen“), Kodierung, Zeilenende, Zähler, Position.
Ein Klick auf Kodierung oder Zeilenende öffnet das passende Auswahlmenü.

Schnittstelle:
    StatusBar(master, app)  – app braucht: on_language_choice(schlüssel_oder_None),
                              toggle_active_border(), toggle_completions(),
                              popup_encoding_menu(event),
                              popup_newline_menu(event), settings, spell_available(),
                              speech_available(), toggle_spell(), toggle_dictation(),
                              popup_spell_menu(event), spell_label(), mic_label()
        .show(name, dirty, read_only, position, counts, encoding, newline)
        .set_language(schlüssel, auto) / .set_format(text) / .apply_theme(farben)
        .set_spell(text) / .set_mic(text) / .show_message(text, ms) (Meldung, bleibt ms stehen)
"""

import time
import tkinter as tk

from .file_io import ENCODINGS
from .i18n import tr
from .languages import LANG_ORDER, LANGUAGES

AUTO_LABEL = "Auto"
MESSAGE_MS = 8000     # so lange bleibt eine Meldung (show_message) stehen


class StatusBar(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, height=26)
        self.app = app
        self._msg_until = 0.0
        self.pack_propagate(False)
        self.lbl_file = tk.Label(self, anchor="w", padx=10)
        self.var_lang = tk.StringVar(value=AUTO_LABEL)
        labels = self._lang_labels()
        self.lang_menu = tk.OptionMenu(self, self.var_lang, *labels, command=self._on_lang)
        self.lang_menu.configure(width=15)
        self.var_border = tk.BooleanVar(value=app.settings["active_line_border"])
        self.chk_border = tk.Checkbutton(self, text=tr("Rahmen"), variable=self.var_border,
                                         command=app.toggle_active_border)
        self.var_completions = tk.BooleanVar(value=app.settings["completions"])
        self.chk_completions = tk.Checkbutton(self, text=tr("Vorschläge"),
                                              variable=self.var_completions,
                                              command=app.toggle_completions)
        self.lbl_spell = tk.Label(self, padx=8, cursor="hand2", text=app.spell_label())
        self.lbl_mic = tk.Label(self, padx=8, cursor="hand2", text=app.mic_label())
        self.lbl_pos = tk.Label(self, anchor="e", padx=10, cursor="hand2")
        self.lbl_counts = tk.Label(self, anchor="e", padx=10, cursor="hand2")
        self.lbl_newline = tk.Label(self, anchor="e", padx=8, cursor="hand2")
        self.lbl_enc = tk.Label(self, anchor="e", padx=8, cursor="hand2")
        self.lbl_fmt = tk.Label(self, anchor="e", padx=10)

        self.lbl_file.pack(side="left")
        self.lang_menu.pack(side="left")
        self.chk_border.pack(side="left", padx=(6, 0))
        self.chk_completions.pack(side="left", padx=(6, 0))
        if app.spell_available():
            self.lbl_spell.pack(side="left", padx=(6, 0))
            self.lbl_spell.bind("<Button-1>", lambda e: app.toggle_spell())
            for seq in ("<Button-3>", "<Button-2>"):
                self.lbl_spell.bind(seq, app.popup_spell_menu)
        if app.speech_available():
            self.lbl_mic.pack(side="left", padx=(2, 0))
            self.lbl_mic.bind("<Button-1>", lambda e: app.toggle_dictation())
        for w in (self.lbl_pos, self.lbl_counts, self.lbl_newline, self.lbl_enc, self.lbl_fmt):
            w.pack(side="right")
        self.lbl_enc.bind("<Button-1>", app.popup_encoding_menu)
        self.lbl_newline.bind("<Button-1>", app.popup_newline_menu)
        self.lbl_counts.bind("<Button-1>", lambda e: app.show_text_stats())
        self.lbl_pos.bind("<Button-1>", lambda e: app.show_text_stats())

    @staticmethod
    def _lang_label(key):
        return tr(LANGUAGES[key]["label"])   # nur „Keine Färbung“ ist deutsch

    def _lang_labels(self):
        return [AUTO_LABEL] + [self._lang_label(k) for k in LANG_ORDER]

    def _on_lang(self, label):
        key = None
        for k in LANG_ORDER:
            if self._lang_label(k) == label:
                key = k
        self.app.on_language_choice(key)

    def set_language(self, key, auto: bool):
        if auto:
            self.var_lang.set(f"{AUTO_LABEL}: {self._lang_label(key)}" if key != "plain"
                              else AUTO_LABEL)
        else:
            self.var_lang.set(self._lang_label(key))

    def show(self, name, dirty, read_only, position, counts, encoding, newline):
        state = tr("geändert") if dirty else tr("gespeichert")
        lock = tr("  [nur lesen]") if read_only else ""
        self.lbl_file.configure(text=f"{name}  ({state}){lock}")
        self.lbl_pos.configure(text=position)
        self.lbl_counts.configure(text=counts)
        self.lbl_enc.configure(text=tr(ENCODINGS[encoding][2]))
        self.lbl_newline.configure(text=newline)

    def retranslate(self):
        """Nach Sprachwechsel: Beschriftungen neu setzen (Rest kommt mit update_status())."""
        self.chk_border.configure(text=tr("Rahmen"))
        self.chk_completions.configure(text=tr("Vorschläge"))
        self.lbl_mic.configure(text=self.app.mic_label())
        menu = self.lang_menu["menu"]
        menu.delete(0, "end")
        for label in self._lang_labels():
            menu.add_command(label=label, command=tk._setit(self.var_lang, label, self._on_lang))
        self.set_language(self.app.lang, auto=self.app.manual_lang is None)

    def set_spell(self, text: str):
        self.lbl_spell.configure(text=text)

    def set_mic(self, text: str):
        self.lbl_mic.configure(text=text)

    def set_format(self, text: str):
        if time.monotonic() < self._msg_until:     # eine Meldung bleibt kurz stehen
            return
        self.lbl_fmt.configure(text=text)

    def show_message(self, text: str, ms: int = MESSAGE_MS):
        """Meldung rechts anzeigen; Format-Info kommt danach von selbst zurück."""
        self._msg_until = time.monotonic() + ms / 1000
        self.lbl_fmt.configure(text=text)
        self.after(ms + 50, self.app.update_format_info)

    def apply_theme(self, c):
        self.configure(bg=c["status_bg"])
        font = ("Segoe UI", 9)
        for w in (self.lbl_file, self.lbl_pos, self.lbl_counts, self.lbl_newline,
                  self.lbl_enc, self.lbl_fmt, self.lbl_spell, self.lbl_mic):
            w.configure(bg=c["status_bg"], fg=c["status_fg"], font=font)
        self.lang_menu.configure(bg=c["status_bg"], fg=c["status_fg"], font=font,
                                 activebackground=c["border"], activeforeground=c["status_fg"],
                                 highlightthickness=0, bd=0)
        self.lang_menu["menu"].configure(bg=c["panel_bg"], fg=c["panel_fg"],
                                         activebackground=c["select_bg"],
                                         activeforeground=c["select_fg"])
        self.chk_border.configure(bg=c["status_bg"], fg=c["status_fg"], font=font,
                                  selectcolor=c["status_bg"], activebackground=c["border"],
                                  activeforeground=c["status_fg"], highlightthickness=0, bd=0)
        self.chk_completions.configure(bg=c["status_bg"], fg=c["status_fg"], font=font,
                                       selectcolor=c["status_bg"], activebackground=c["border"],
                                       activeforeground=c["status_fg"], highlightthickness=0, bd=0)
