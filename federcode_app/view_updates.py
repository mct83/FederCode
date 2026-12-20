# -*- coding: utf-8 -*-
"""
view_updates.py – alles, was nach Tippen/Scrollen/Cursorbewegung neu angezeigt
wird: Statusleiste, Syntax-Färbung, Klammer-Markierung, aktive Zeile (3.6.0).

Zweck:     Hält Tippen, Scrollen und Cursorbewegung auch bei großen Dateien
           (z. B. 156 KB HTML) flüssig durch adaptives Debouncing, Wortzahl-Cache
           pro Dokumentversion und gezieltes Klammer-/Tag-Fenster.
Schnittstelle (wird von anderen Modulen aufgerufen):
    schedule_all()            – nach Laden/Textänderung: alles neu
    schedule_highlight(ms)    – nur Färbung
    update_language()         – Sprache neu bestimmen (Endung/Inhalt/Dropdown)
    on_cursor_moved()         – Cursor/Auswahl hat sich geändert
    update_status()           – Statusleiste sofort aktualisieren
"""

from pathlib import Path

from . import brackets
from .edit_tools import doc_counts, format_info
from .i18n import tr
from .langdetect import detect_language
from .textindex import LineIndex, count_chars

DELAY_STATUS = 150
DELAY_BRACKET = 80
DELAY_HIGHLIGHT = 250
DELAY_SCROLL = 60
BRACKET_WINDOW = 25_000   # bei großen Dateien nur Ausschnitt um den Cursor prüfen
LARGE_DOC_CHARS = 50_000
LARGE_DOC_LINES = 500


class ViewUpdates:
    # ------------------------------------------------------------ Zeitsteuerung
    def _debounce(self, name: str, delay: int, func):
        jobs = self.__dict__.setdefault("_jobs", {})
        if jobs.get(name) is not None:
            self.root.after_cancel(jobs[name])

        def run():
            jobs[name] = None
            func()

        jobs[name] = self.root.after(delay, run)

    def _throttle(self, name: str, delay: int, func):
        """Wie _debounce, aber ein schon geplanter Aufruf wird NICHT verschoben."""
        jobs = self.__dict__.setdefault("_jobs", {})
        if jobs.get(name) is None:
            self._debounce(name, delay, func)

    def _is_large_doc(self) -> bool:
        cache = getattr(self, "_large_cache", None)
        if cache is not None and cache[0] == self.version:
            return cache[1]
        lines = int(self.text.index("end-1c").split(".")[0])
        large = lines > LARGE_DOC_LINES or count_chars(self.text, "1.0", "end-1c") > LARGE_DOC_CHARS
        self._large_cache = (self.version, large)
        return large

    def schedule_all(self):
        large = self._is_large_doc()
        self.schedule_highlight(240 if large else DELAY_HIGHLIGHT)
        self._debounce("status", 220 if large else DELAY_STATUS, self.update_status)
        self._debounce("bracket", 140 if large else DELAY_BRACKET, self.update_brackets)
        self._debounce("format", 700 if large else 600, self.update_format_info)
        if hasattr(self, "bookmarks"):
            self._debounce("bookmarks", 140 if large else DELAY_BRACKET, self.bookmarks.refresh_tags)
        if hasattr(self, "refresh_links"):
            self._debounce("links", 450 if large else 300, self.refresh_links)

    def schedule_highlight(self, delay: int = DELAY_HIGHLIGHT):
        self._debounce("highlight", delay, self.run_highlight)

    # ---------------------------------------------------------- Rückrufe
    def _on_text_change(self):
        """Vom Editor nach jeder Änderung (auch Einfügen per Programm)."""
        self.version += 1
        self.highlighter.invalidate()
        self.schedule_all()
        self.preview_text_changed()   # Browser-Vorschau (preview_actions.py)
        self.schedule_spell()         # Rechtschreibprüfung (spell_actions.py)
        self.schedule_completion()    # Code-Vorschläge (completion_actions.py)
        self.text.after_idle(self.line_frame.update)   # Rahmen der aktiven Zeile nachführen

    def _on_view_change(self):
        """Vom Editor nach Scrollen/Größenänderung: fehlende Färbung nachholen."""
        if self.highlighter.done is not None and self.highlighter.needs_update():
            self._throttle("highlight", DELAY_SCROLL, self.run_highlight)
        self.line_frame.update()
        self.schedule_spell(150)
        self.comp_reposition()        # Vorschlags-Fenster mitnehmen (completion_actions.py)

    def on_cursor_moved(self, event=None):
        self.update_active_line()
        self.editor.schedule_gutter()
        large = self._is_large_doc()
        self._debounce("status", 120 if large else 60, self.update_status)
        self._debounce("bracket", 130 if large else DELAY_BRACKET, self.update_brackets)
        self.comp_cursor_check()      # Vorschlags-Fenster bei Cursorwechsel schließen

    # ------------------------------------------------------------- Sprache
    def update_language(self):
        if self.manual_lang:
            self.lang = self.manual_lang
        else:
            end = "end-1c" if count_chars(self.text) <= 2_000_000 else "500.0"
            self.lang = detect_language(self.path, self.text.get("1.0", end))
        self.statusbar.set_language(self.lang, auto=self.manual_lang is None)
        self.highlighter.invalidate()
        self.schedule_highlight(0)
        self.schedule_spell(0)

    def run_highlight(self):
        lang = self.lang if self.settings["syntax_highlight"] else None
        self.highlighter.run(lang, trailing_ws=self.settings["show_trailing_ws"])
        for tag in ("found", "match", "bad_bracket", "sel"):
            self.text.tag_raise(tag)

    # ---------------------------------------------------- Klammern & Tags
    def _text_window(self):
        """Ganzer Text (klein) oder Ausschnitt um den Cursor (groß)."""
        last = int(self.text.index("end-1c").split(".")[0])
        line, col = (int(x) for x in self.text.index("insert").split("."))
        if last <= 600 and count_chars(self.text, "1.0", "end-1c") <= BRACKET_WINDOW * 2:
            first, end = 1, last
        else:
            first, end = max(1, line - 250), min(last, line + 250)
        chunk = self.text.get(f"{first}.0", f"{end}.0 lineend")
        idx = LineIndex(chunk, first, self.editor.astral_units)
        return chunk, idx, idx.to_pos(line, col)

    def update_brackets(self):
        for tag in ("match", "bad_bracket"):
            self.text.tag_remove(tag, "1.0", "end")
        chunk, idx, cur = self._text_window()
        if len(chunk) > 200_000:
            return
        pos = brackets.bracket_near(chunk, cur)
        is_tag_lang = self.lang in ("html", "xml", "php", "markdown")
        if pos is None and (not is_tag_lang or brackets.tag_at(chunk, cur) is None):
            return
        key = (self.version, self.lang, idx.base_line)
        if getattr(self, "_span_key", None) != key:
            self._span_key = key
            self._spans = brackets.ignored_spans(chunk, self.lang)
        spans = self._spans
        if pos is not None:
            partner = brackets.find_partner(chunk, pos, spans)
            if partner is None:
                self._tag_pos(idx, "bad_bracket", pos, pos + 1)
            else:
                self._tag_pos(idx, "match", pos, pos + 1)
                self._tag_pos(idx, "match", partner, partner + 1)
        elif is_tag_lang:
            pair = brackets.find_tag_partner(chunk, cur, spans)
            if pair:
                for s, e in pair:
                    self._tag_pos(idx, "match", s, e)
        self.text.tag_raise("match")
        self.text.tag_raise("bad_bracket")

    def _tag_pos(self, idx, tag, s, e):
        self.text.tag_add(tag, idx.to_index(s), idx.to_index(e))

    # ------------------------------------------------------- aktive Zeile
    def update_active_line(self):
        self.text.tag_remove("active_line", "1.0", "end")
        if self.settings["highlight_active_line"]:
            line = self.text.index("insert").split(".")[0]
            self.text.tag_add("active_line", f"{line}.0", f"{line}.0+1l")
        self.line_frame.update()

    def apply_active_line_style(self):
        """Hintergrund per Tag; der Rahmen wird von line_frame.py selbst gezeichnet."""
        self.text.tag_configure("active_line", background=self.c["active_bg"])
        self.text.tag_lower("active_line")
        self.line_frame.configure(self.c["active_border"], self.settings["active_line_border"])

    # --------------------------------------------------------- Statusleiste
    def update_status(self):
        line, col = (int(x) for x in self.text.index("insert").split("."))
        sel = ""
        if self.text.tag_ranges("sel"):
            n = count_chars(self.text, "sel.first", "sel.last")
            sel = tr("  |  Auswahl: {n}", n=n)
        cache = getattr(self, "_counts_cache", None)
        if cache is not None and cache[0] == self.version:
            lines, words, chars = cache[1], cache[2], cache[3]
        else:
            chars = count_chars(self.text, "1.0", "end-1c")
            lines = int(self.text.index("end-1c").split(".")[0])
            words = doc_counts(self.text.get("1.0", "end-1c"))[1] if chars <= 1_000_000 else None
            self._counts_cache = (self.version, lines, words, chars)
        if words is not None:
            counts = tr("Zeilen: {lines}  |  Wörter: {words}  |  Zeichen: {chars}",
                        lines=lines, words=words, chars=chars)
        else:
            counts = tr("Zeilen: {lines}  |  Zeichen: {chars}", lines=lines, chars=chars)
        self.statusbar.show(
            name=Path(self.path).name if self.path else tr("Neu"),
            dirty=self.dirty, read_only=self.read_only,
            position=tr("Ln {line}, Sp {col}", line=line, col=col + 1) + sel, counts=counts,
            encoding=self.encoding, newline=self.newline)

    def update_format_info(self):
        ext = Path(self.path).suffix.lower() if self.path else ""
        fkey = (self.version, self.lang, ext)
        fcache = getattr(self, "_format_cache", None)
        if fcache is not None and fcache[0] == fkey:
            return
        if count_chars(self.text, "1.0", "end-1c") > 500_000:
            self._format_cache = (fkey, "")
            self.statusbar.set_format("")
            return
        info = format_info(self.text.get("1.0", "end-1c"), self.lang, ext)
        self._format_cache = (fkey, info)
        self.statusbar.set_format(info)
