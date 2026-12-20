# -*- coding: utf-8 -*-
"""
highlight.py – Syntax-Hervorhebung mit Viewport-Modus & Langzeilen-Schutz (3.6.0).

Teil 1 (ohne GUI, testbar):  Lexer / get_lexer / tokenize
    tokenize(text, sprache) -> [(tag, anfang, ende), ...]   Positionen ab 0,
    nicht überlappend, von links nach rechts (siehe Regeln in languages.py).
Teil 2 (für das Tk-Text-Widget): Highlighter
    Highlighter(text_widget, astral_units)
        .run(sprache, trailing_ws=False)  – färbt das ganze Dokument (klein)
                                            oder nur den sichtbaren Bereich ± Rand (groß)
        .needs_update() -> bool           – nach dem Scrollen: ist der sichtbare
                                            Bereich schon gefärbt?
        .invalidate()                     – nach Textänderungen aufrufen
Schnittstelle:
    FULL_CHARS, MARGIN_LINES, MAX_LINE_CHARS, Lexer, get_lexer, tokenize, Highlighter
Warum nur der sichtbare Bereich? Bei großen Dateien (z. B. 156 KB HTML) dauert das
komplette Neu-Färben bei jedem Tastendruck zu lange. Ab FULL_CHARS (35 KB) oder
FULL_LINES (450 Zeilen) wird nur der sichtbare Bereich ± MARGIN_LINES (120 Zeilen)
gefärbt; extrem lange/minifizierte Zeilen (> MAX_LINE_CHARS) werden begrenzt gelext.
Benutzt von: view_updates.py, brackets.py (tokenize für Strings/Kommentare).
"""

import re

from .languages import LANGUAGES
from .textindex import LineIndex, count_chars
from .themes import SYN_TAGS

FULL_CHARS = 35_000        # ab ~35 KB nur sichtbaren Bereich ± MARGIN_LINES färben
FULL_LINES = 450           # Schnellprüfung: ab hier direkt Viewport-Modus ohne count_chars
MARGIN_LINES = 120         # sichtbarer Bereich ± so viele Zeilen
MAX_LINE_CHARS = 4_000     # Langzeilen-Schutz: Einzelzeilen darüber begrenzt lexen
MAX_CHUNK_CHARS = 600_000  # Sicherheitsgrenze für extrem große Chunks
BATCH = 1500               # so viele Bereiche pro tag_add-Aufruf (schneller)
_TRAILING = re.compile(r"[ \t]+$", re.MULTILINE)

_cache = {}


class Lexer:
    """Baut aus den Regeln einer Sprache einen einzigen Regex (Alternativen)."""

    def __init__(self, key: str):
        self.rules = LANGUAGES[key]["rules"]
        parts = [f"(?P<r{i}>{rule[1]})" for i, rule in enumerate(self.rules)]
        self.master = re.compile("|".join(parts), re.MULTILINE) if parts else None

    def tokens(self, text: str, base: int = 0, out: list | None = None) -> list:
        out = [] if out is None else out
        if self.master is None:
            return out
        for m in self.master.finditer(text):
            s, e = m.span()
            if s == e:
                continue
            rule = self.rules[int(m.lastgroup[1:])]
            if len(rule) > 2:  # Unter-Sprache (z. B. <script> -> JavaScript)
                get_lexer(rule[2]).tokens(text[s:e], base + s, out)
            elif rule[0]:
                out.append((rule[0], base + s, base + e))
        return out


def get_lexer(key: str) -> Lexer:
    if key not in _cache:
        _cache[key] = Lexer(key)
    return _cache[key]


def tokenize(text: str, key: str) -> list:
    if key not in LANGUAGES:
        return []
    return get_lexer(key).tokens(text)


def _tokenize_safe(lexer: Lexer, chunk: str) -> list:
    """Lext chunk sicher; Einzelzeilen > MAX_LINE_CHARS werden auf MAX_LINE_CHARS begrenzt."""
    if len(chunk) <= MAX_LINE_CHARS:
        return lexer.tokens(chunk)
    lines = chunk.splitlines(keepends=True)
    if all(len(ln) <= MAX_LINE_CHARS for ln in lines):
        return lexer.tokens(chunk) if len(chunk) <= MAX_CHUNK_CHARS else []
    out: list = []
    pos = 0
    buf: list[str] = []
    buf_start = 0

    def _flush():
        if buf:
            lexer.tokens("".join(buf), base=buf_start, out=out)
            buf.clear()

    for ln in lines:
        ln_len = len(ln)
        if ln_len > MAX_LINE_CHARS:
            _flush()
            lexer.tokens(ln[:MAX_LINE_CHARS], base=pos, out=out)
        else:
            if not buf:
                buf_start = pos
            buf.append(ln)
        pos += ln_len
    _flush()
    return out


class Highlighter:
    def __init__(self, text_widget, astral_units: int = 1):
        self.text = text_widget
        self.astral_units = astral_units
        self.done = None  # (erste_zeile, letzte_zeile) des zuletzt gefärbten Bereichs

    def invalidate(self):
        self.done = None

    def _visible_lines(self):
        first = int(self.text.index("@0,0").split(".")[0])
        h = max(1, int(self.text.winfo_height()))
        last = int(self.text.index(f"@0,{h}").split(".")[0])
        return first, last

    def needs_update(self) -> bool:
        if self.done is None:
            return True
        first, last = self._visible_lines()
        return first < self.done[0] or last > self.done[1]

    def clear(self, start="1.0", end="end"):
        for tag in SYN_TAGS + ("trailing_ws",):
            self.text.tag_remove(tag, start, end)

    def run(self, key: str | None, trailing_ws: bool = False):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        is_large = total_lines > FULL_LINES
        if not is_large:
            is_large = count_chars(self.text, "1.0", "end-1c") > FULL_CHARS
        if not is_large:
            first, last = 1, total_lines
        else:
            vis_first, vis_last = self._visible_lines()
            first = max(1, vis_first - MARGIN_LINES)
            last = min(total_lines, vis_last + MARGIN_LINES)
        start, end = f"{first}.0", f"{last}.0 lineend"
        self.clear(start, end)
        self.done = (first, last) if is_large else (1, total_lines)
        chunk = self.text.get(start, end)
        idx = LineIndex(chunk, base_line=first, astral_units=self.astral_units)
        if key and key in LANGUAGES:
            groups = {}
            for tag, s, e in _tokenize_safe(get_lexer(key), chunk):
                groups.setdefault(tag, []).extend((idx.to_index(s), idx.to_index(e)))
            if LANGUAGES[key].get("header_line") and first == 1:
                groups.setdefault("syn_header", []).extend(("1.0", "1.0 lineend"))
            for tag, ranges in groups.items():
                self._add(tag, ranges)
        if trailing_ws and len(chunk) <= MAX_CHUNK_CHARS:
            ranges = []
            for m in _TRAILING.finditer(chunk):
                ranges.extend((idx.to_index(m.start()), idx.to_index(m.end())))
            self._add("trailing_ws", ranges)

    def _add(self, tag, ranges):
        step = BATCH * 2
        for i in range(0, len(ranges), step):
            self.text.tag_add(tag, *ranges[i:i + step])
