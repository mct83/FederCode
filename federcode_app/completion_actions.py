# -*- coding: utf-8 -*-
"""
completion_actions.py – Code-Vorschläge und Auto-Schließen (Einbindung, 2.4.0).

Zweck:     Verbindet die reine Logik (completer.py, autoclose.py) mit dem Editor:
           Timer beim Tippen, Tasten (Tab/Enter/Pfeile/Esc/Strg+Leertaste), den
           Schalter „Vorschläge“ und das positionsrichtige Fenster.
Mixin-Klasse für app.FederCodeApp. Erwartet in self:
    root, text, editor, settings, statusbar, lang, read_only, version, editor_font
Schnittstelle (wird von anderen Modulen aufgerufen):
    _init_completion()        – einmal beim Start (app.__init__, nach dem Editor)
    toggle_completions()      – Statusleisten-Schalter (statusbar.py)
    trigger_completion()      – Strg+Leertaste (menus.py)
    on_typed_key(event)       – <Key>-Bindung am Textfeld (Auto-Schließen)
    comp_popup_open()         – edit_actions.py (Tab/Enter mit offenem Fenster?)
    schedule_completion()     – view_updates._on_text_change
    comp_cursor_check()       – view_updates.on_cursor_moved
    comp_reposition()         – view_updates._on_view_change
Benutzt von: app.py, menus.py, edit_actions.py, view_updates.py, statusbar.py.
"""
from . import autoclose, completer
from .completion_popup import CompletionPopup, MAX_VISIBLE
from .settings import save_settings
from .textindex import count_chars

DELAY_COMPLETION = 250     # ms nach dem letzten Tastendruck
MIN_PREFIX_AUTO = 2        # automatisch erst ab dieser Präfix-Länge
MAX_SUGGESTIONS = 10


class CompletionActions:
    def _init_completion(self):
        """Vorschlags-Fenster und Tasten-Bindungen anlegen (einmal aus app.__init__)."""
        self.comp_popup = CompletionPopup(self.root, on_accept=self._completion_accept_index)
        self.comp_items = ()
        self.comp_anchor = None        # Cursor-Index, bei dem das Fenster offen ist
        self.comp_size = (0, 0)        # letzte Popup-Größe (für Randprüfung beim Scrollen)
        self.comp_cache = None         # (version, lang, Dokumentwörter, JSON-Schlüssel)
        t = self.text
        t.bind("<Up>", self._completion_nav_key, add="+")
        t.bind("<Down>", self._completion_nav_key, add="+")
        t.bind("<Escape>", self._completion_escape, add="+")
        t.bind("<Key>", self.on_typed_key, add="+")
        self.root.bind("<FocusOut>", self._completion_focus_out, add="+")

    # ------------------------------------------------------------- Schalter
    def toggle_completions(self):
        """Statusleisten-Schalter „Vorschläge“: Einstellung sichern, Fenster zu."""
        on = bool(self.statusbar.var_completions.get())
        self.settings["completions"] = on
        save_settings(self.settings)
        if not on:
            self._hide_completions()

    # ------------------------------------------------------------- Vorschläge
    def schedule_completion(self):
        """Aus view_updates: nach Textänderungen das Fenster mit Verzögerung zeigen."""
        self._debounce("completion", DELAY_COMPLETION, self._completion_auto)

    def _completion_auto(self):
        if self.read_only or not self.statusbar.var_completions.get():
            self._hide_completions()
            return
        prefix = self._completion_prefix()
        if len(prefix) < MIN_PREFIX_AUTO:
            self._hide_completions()
            return
        self._completion_show(prefix)

    def trigger_completion(self, event=None):
        """Strg+Leertaste: Vorschläge von Hand zeigen (ohne Präfix: Sprachliste)."""
        if self.read_only or not self.statusbar.var_completions.get():
            return "break"
        self._completion_show(self._completion_prefix())
        return "break"

    def _completion_prefix(self):
        """Letztes Wortzeichen-Präfix direkt vor dem Cursor ("" wenn keines)."""
        return completer.word_prefix(self.text.get("insert linestart", "insert"), self.lang)

    def _completion_show(self, prefix):
        """Vorschläge berechnen und das Fenster unter den Cursor setzen."""
        words, keys = self._completion_doc_data()
        items = completer.suggest(prefix, self.lang, doc_words=words, json_keys=keys,
                                  limit=MAX_SUGGESTIONS)
        rect = self._completion_anchor_rect()
        if not items or rect is None:
            self._hide_completions()
            return
        font = self.editor_font
        width = max(font.measure(d) for _i, _k, d in items) + 28
        rows = min(len(items), MAX_VISIBLE)
        height = rows * font.metrics("linespace") + 6
        x, y = self._clamp_popup_xy(*rect, width, height)
        self.comp_items = items
        self.comp_anchor = self.text.index("insert")
        self.comp_size = (width, height)
        self.comp_popup.show(x, y, width, height, items)

    def _completion_anchor_rect(self):
        """Cursor-Spalte und Zeilenkanten (x, y_oben, y_unten) auf dem Bildschirm."""
        box = self.text.bbox("insert")
        if box:
            bx, by, _bw, bh = box
        else:
            info = self.text.dlineinfo("insert")
            if not info:
                return None
            bx, by, bh = info[0], info[1], info[3]
        rx, ry = self.text.winfo_rootx(), self.text.winfo_rooty()
        return rx + bx, ry + by, ry + by + bh

    def _clamp_popup_xy(self, x, y_top, y_bottom, width, height):
        """Fenster innerhalb der Bildschirmgrenzen halten (rechts und unten/oben)."""
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        y = y_top - height if y_bottom + height > sh else y_bottom
        y = max(0, min(y, max(0, sh - height)))
        x = max(0, min(x, max(0, sw - width)))
        return x, y

    def _completion_doc_data(self):
        """Dokumentwörter und JSON-Schlüssel – nur bei Dokument- oder Sprachwechsel neu."""
        if (self.comp_cache and self.comp_cache[0] == self.version
                and self.comp_cache[1] == self.lang):
            return self.comp_cache[2], self.comp_cache[3]
        end = "end-1c" if count_chars(self.text) <= completer.MAX_SCAN else "500.0"
        content = self.text.get("1.0", end)
        words = completer.doc_words(content)
        keys = completer.json_doc_keys(content) if self.lang == "json" else ()
        self.comp_cache = (self.version, self.lang, words, keys)
        return words, keys

    # ------------------------------------------------------------- Fenster-Steuerung
    def _hide_completions(self):
        self.comp_anchor = None
        self.comp_popup.hide()

    def comp_popup_open(self):
        return self.comp_popup.is_open()

    def comp_cursor_check(self):
        """Aus view_updates.on_cursor_moved: Cursor vom Fenster weg → schließen."""
        if self.comp_popup.is_open() and self.text.index("insert") != self.comp_anchor:
            self._hide_completions()

    def comp_reposition(self):
        """Aus view_updates._on_view_change: Fenster nach Scrollen/Zoomen mitnehmen."""
        if not self.comp_popup.is_open():
            return
        rect = self._completion_anchor_rect()
        if rect is None:
            self._hide_completions()
        else:
            w = self.comp_popup.winfo_width() or self.comp_size[0]
            h = self.comp_popup.winfo_height() or self.comp_size[1]
            self.comp_popup.reposition(*self._clamp_popup_xy(*rect, w, h))

    def _completion_nav_key(self, event):
        if self.comp_popup.is_open():
            self.comp_popup.move(-1 if event.keysym == "Up" else 1)
            return "break"
        return None

    def _completion_escape(self, event):
        if self.comp_popup.is_open():
            self._hide_completions()
            return "break"
        return None

    def _completion_focus_out(self, event):
        """Fokus verlässt das Anwendungsfenster → Vorschlags-Fenster schließen.

        Ein Fokuswechsel INNERHALB der App (z. B. zu einem Menü) oder der kurze
        Verlust beim Fensterwechsel soll es nicht schließen – deshalb wird erst
        nach dem Abarbeiten der Ereignisse nachgesehen, ob der Fokus wirklich weg ist.
        Klicks INS das Vorschlags-Fenster zählen nie als Verlust."""
        if not self.comp_popup.is_open():
            return
        if event.widget.winfo_toplevel() is self.comp_popup:
            return                          # Klick in das Vorschlags-Fenster selbst
        self.root.after_idle(self._completion_focus_check)

    def _completion_focus_check(self):
        if self.comp_popup.is_open() and self.root.focus_get() is None:
            self._hide_completions()

    def _completion_accept_index(self, index):
        """Markierten Vorschlag einfügen; Snippets setzen den Cursor ans {|}.

        Das getippte Präfix wird dabei ersetzt (nicht angehängt)."""
        self._hide_completions()
        if self.read_only or not (0 <= index < len(self.comp_items)):
            return
        einfuege, _art, _anzeige = self.comp_items[index]
        prefix = self._completion_prefix()
        line = self.text.get("insert linestart", "insert")
        indent = line[:len(line) - len(line.lstrip(" \t"))]
        if indent and "\n" in einfuege:
            einfuege = "\n".join((indent + ln if ln else "") if i else ln
                                 for i, ln in enumerate(einfuege.split("\n")))
        self.text.focus_set()          # ein Klick ins Fenster darf den Fokus nicht klauen
        with self.editor.undo_block():
            if prefix:
                self.text.delete(f"insert -{len(prefix)} chars", "insert")
            if "{|}" in einfuege:
                davor, danach = einfuege.split("{|}", 1)
                start = self.text.index("insert")
                self.text.insert("insert", davor + danach)
                self.text.mark_set("insert", f"{start}+{len(davor)} chars")
            else:
                self.text.insert("insert", einfuege)
        self.text.see("insert")

    # ------------------------------------------------------------- Auto-Schließen
    def on_typed_key(self, event):
        """<Key>-Bindung: Paare und HTML-Endtags automatisch ergänzen (vor Tk-Einfügen)."""
        if self.read_only or not self.statusbar.var_completions.get():
            return
        ch = event.char or ""
        if not ch or not ch.isprintable() or autoclose.is_shortcut_state(event.state):
            return
        if ch not in autoclose.CHARS:
            return
        has_sel = bool(self.text.tag_ranges("sel"))
        next_char = self.text.get("insert", "insert +1c")
        before = self.text.get("insert linestart - 100 lines", "insert")
        action = autoclose.action_for(ch, next_char, before, has_sel, self.lang)
        if action is None:
            return
        art = action[0]
        with self.editor.undo_block():
            if art == "pair":
                self.text.insert("insert", ch + action[1])
                self.text.mark_set("insert", "insert -1 chars")
            elif art == "skip":
                self.text.mark_set("insert", "insert +1 chars")
            elif art == "wrap":
                markierung = self.text.get("sel.first", "sel.last")
                self.text.delete("sel.first", "sel.last")
                start = self.text.index("insert")   # nach dem Löschen, vor dem Einfügen
                self.text.insert("insert", ch + markierung + action[1])
                self.text.tag_add("sel", f"{start}+1 chars", f"{start}+{1 + len(markierung)} chars")
            elif art == "html_close":
                name = action[1]
                line = self.text.get("insert linestart", "insert")
                einrueck = line[:len(line) - len(line.lstrip())]
                schliess = f"</{name}>"
                self.text.insert("insert", ">" + "\n" + einrueck + schliess)
                self.text.mark_set("insert", f"insert -{len(schliess)} chars")
        return "break"