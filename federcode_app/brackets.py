# -*- coding: utf-8 -*-
"""
brackets.py – Klammer- und Tag-Paare finden (ohne GUI, voll testbar).

Zweck:
  * (), [], {} – passende Gegenklammer finden, auch verschachtelt.
    Klammern in Strings und Kommentaren werden ignoriert (dafür liefert
    ignored_spans() die Bereiche aus highlight.tokenize). Steht der Cursor
    selbst IN einem String/Kommentar, wird nur innerhalb davon gesucht.
  * HTML/XML: zu <div …> das passende </div> (und umgekehrt) finden;
    leere Elemente wie <br>, <img> und <tag/> werden übersprungen.
  * Alle unpassenden Klammern eines Textes finden (Menü „Klammern prüfen“).

Schnittstelle (Positionen = Zeichennummer ab 0):
    ignored_spans(text, sprache) -> sortierte Liste [(anfang, ende), ...]
    bracket_near(text, cursor) -> Position einer Klammer am/vor dem Cursor | None
    find_partner(text, pos, spans=()) -> Position der Gegenklammer | None
    find_unmatched(text, spans=()) -> [Position, ...]
    tag_at(text, pos) -> (anfang, ende, name, ist_schließend) | None
    find_tag_partner(text, pos, spans=()) -> ((a, e) eigener Tag, (a, e) Partner) | None
Benutzt von: view_updates.py (Markierung), edit_actions.py (Strg+M, Klammern prüfen).
"""

import bisect
import re

from .highlight import tokenize
from .languages import STRING_TAGS

OPEN = {"(": ")", "[": "]", "{": "}"}
CLOSE = {")": "(", "]": "[", "}": "{"}
_ANY = re.compile(r"[()\[\]{}]")
TAG_RX = re.compile(r"<(/?)([A-Za-z_][\w:.-]*)(?:[^<>\"']|\"[^\"]*\"|'[^']*')*?(/?)>")
VOID = frozenset(("area", "base", "br", "col", "embed", "hr", "img", "input", "link",
                  "meta", "param", "source", "track", "wbr", "!doctype"))
MAX_SCAN = 2_000_000  # weiter wird nicht gesucht (Geschwindigkeit)


def ignored_spans(text: str, lang: str | None) -> list:
    if not lang:
        return []
    return [(s, e) for tag, s, e in tokenize(text, lang) if tag in STRING_TAGS]


def _span_of(spans, pos):
    """Bereich (aus spans), der pos enthält, sonst None."""
    i = bisect.bisect_right(spans, (pos, float("inf"))) - 1
    if i >= 0 and spans[i][0] <= pos < spans[i][1]:
        return spans[i]
    return None


def bracket_near(text: str, cursor: int):
    """Klammer direkt NACH dem Cursor hat Vorrang, sonst die direkt davor."""
    for p in (cursor, cursor - 1):
        if 0 <= p < len(text) and (text[p] in OPEN or text[p] in CLOSE):
            return p
    return None


def find_partner(text: str, pos: int, spans=()):
    ch = text[pos] if 0 <= pos < len(text) else ""
    if ch not in OPEN and ch not in CLOSE:
        return None
    own = _span_of(spans, pos) if spans else None
    lo, hi = (own if own else (0, len(text)))
    skip = [] if own else spans

    def ok(i):
        return not skip or _span_of(skip, i) is None

    depth = 0
    if ch in OPEN:
        for m in _ANY.finditer(text, pos, min(hi, pos + MAX_SCAN)):
            i = m.start()
            if not ok(i):
                continue
            c = text[i]
            depth += 1 if c in OPEN else -1
            if depth == 0:
                return i if OPEN.get(ch) == c else None
        return None
    start = max(lo, pos - MAX_SCAN)
    for i in reversed([m.start() for m in _ANY.finditer(text, start, pos + 1)]):
        if not ok(i):
            continue
        c = text[i]
        depth += 1 if c in CLOSE else -1
        if depth == 0:
            return i if CLOSE.get(ch) == c else None
    return None


def find_unmatched(text: str, spans=()) -> list:
    """Alle Klammern ohne (richtigen) Partner – mit einem Stapel in einem Durchlauf."""
    stack, bad = [], []
    for m in _ANY.finditer(text):
        i = m.start()
        if spans and _span_of(spans, i):
            continue
        c = text[i]
        if c in OPEN:
            stack.append(i)
        elif stack and OPEN[text[stack[-1]]] == c:
            stack.pop()
        else:
            bad.append(i)
    return sorted(bad + stack)


def tag_at(text: str, pos: int):
    """Tag, in dem pos steht (zwischen < und >)."""
    s = text.rfind("<", max(0, pos - 5000), pos + 1)
    if s < 0:
        return None
    m = TAG_RX.match(text, s)
    if not m or pos >= m.end():
        return None
    return m.start(), m.end(), m.group(2).lower(), bool(m.group(1))


def find_tag_partner(text: str, pos: int, spans=()):
    info = tag_at(text, pos)
    if not info:
        return None
    s, e, name, closing = info
    if name in VOID or text[e - 2] == "/":
        return None
    depth = 0
    if not closing:
        for m in TAG_RX.finditer(text, e, min(len(text), e + MAX_SCAN)):
            if m.group(2).lower() != name or m.group(3) or (spans and _span_of(spans, m.start())):
                continue
            depth += -1 if m.group(1) else 1
            if depth < 0:
                return (s, e), (m.start(), m.end())
        return None
    tags = list(TAG_RX.finditer(text, max(0, s - MAX_SCAN), s))
    for m in reversed(tags):
        if m.group(2).lower() != name or m.group(3) or (spans and _span_of(spans, m.start())):
            continue
        depth += 1 if m.group(1) else -1
        if depth < 0:
            return (s, e), (m.start(), m.end())
    return None
