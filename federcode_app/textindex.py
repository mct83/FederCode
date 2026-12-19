# -*- coding: utf-8 -*-
"""
textindex.py – Umrechnung Python-Textposition <-> Tk-Index "Zeile.Spalte".

Warum: search.py, highlight.py und brackets.py arbeiten auf einem normalen
Python-String (Position = Zeichennummer ab 0). Das Tk-Text-Widget erwartet
"Zeile.Spalte" (Zeile ab 1, Spalte ab 0). Achtung: Tk 8.6 zählt Zeichen
außerhalb der BMP (z. B. Emojis 😀) als ZWEI Spalten – das wird hier
berücksichtigt (astral_units=2), sonst wären Markierungen nach einem Emoji
um ein Zeichen verschoben.

Schnittstelle:
    LineIndex(text, base_line=1, astral_units=1)
        .to_index(pos) -> "zeile.spalte"
        .to_pos(zeile, spalte) -> pos
    Ohne GUI testbar. Benutzt von editor_widget.py, highlight.py, findbar.py.
"""

import bisect
import re

_ASTRAL = re.compile("[\U00010000-\U0010FFFF]")


class LineIndex:
    def __init__(self, text: str, base_line: int = 1, astral_units: int = 1):
        self.text = text
        self.base_line = base_line
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        # Nur wenn wirklich Emojis o. Ä. vorkommen, wird langsamer gerechnet
        self.astral = astral_units == 2 and _ASTRAL.search(text) is not None

    def to_index(self, pos: int) -> str:
        i = bisect.bisect_right(self.starts, pos) - 1
        col = pos - self.starts[i]
        if self.astral:
            col += len(_ASTRAL.findall(self.text, self.starts[i], pos))
        return f"{i + self.base_line}.{col}"

    def to_pos(self, line: int, col: int) -> int:
        i = min(max(line - self.base_line, 0), len(self.starts) - 1)
        start = self.starts[i]
        if not self.astral:
            return min(start + col, len(self.text))
        pos, units = start, 0
        while units < col and pos < len(self.text) and self.text[pos] != "\n":
            units += 2 if self.text[pos] > "\uffff" else 1
            pos += 1
        return pos


def count_chars(text_widget, start: str = "1.0", end: str = "end-1c") -> int:
    """Zeichenanzahl zwischen zwei Tk-Indizes. Text.count() liefert je nach
    Python-Version ein Tupel, eine Zahl oder None (bei 0) – hier immer int."""
    result = text_widget.count(start, end, "chars")
    if not result:
        return 0
    if isinstance(result, tuple):
        return int(result[0])
    return int(result)
