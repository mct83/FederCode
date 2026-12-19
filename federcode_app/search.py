# -*- coding: utf-8 -*-
"""
search.py – Such- und Ersetzen-LOGIK (ohne GUI, voll testbar).

Die Oberfläche dazu ist findbar.py. Alles arbeitet auf einem Python-String;
Positionen sind Zeichennummern ab 0 (Umrechnung für Tk: textindex.py).

Schnittstelle:
    SearchOptions(case=False, whole_word=False, regex=False)
    SearchError                       – verständliche deutsche Fehlermeldung
    build_pattern(suchtext, optionen) -> re.Pattern       (wirft SearchError)
    find_all(text, muster, start=0, end=None) -> [(anfang, ende), ...]
    find_next(text, muster, pos, backwards=False, wrap=True) -> (anfang, ende) | None
    match_at(text, muster, anfang, ende) -> re.Match | None
        – passt genau dieser Bereich (z. B. die aktuelle Auswahl) zum Muster?
    expand(match, ersatz, optionen) -> str
        – Ersatztext; bei Regex mit \\1 bzw. \\g<name>
    replace_all(text, muster, ersatz, optionen, start=0, end=None) -> (neuer_text, anzahl, treffer)
"""

import re
from dataclasses import dataclass

from .i18n import tr


@dataclass
class SearchOptions:
    case: bool = False        # Groß-/Kleinschreibung beachten
    whole_word: bool = False  # nur ganze Wörter
    regex: bool = False       # Suchtext ist ein regulärer Ausdruck


class SearchError(ValueError):
    pass


def build_pattern(query: str, opts: SearchOptions) -> re.Pattern:
    if not query:
        raise SearchError(tr("Bitte einen Suchtext eingeben."))
    body = query if opts.regex else re.escape(query)
    if opts.whole_word:
        # \b reicht nicht, wenn der Suchtext mit Sonderzeichen beginnt/endet
        # (z. B. "€5"); darum: links/rechts darf kein Wortzeichen stehen.
        body = r"(?<!\w)(?:" + body + r")(?!\w)"
    flags = re.MULTILINE
    if not opts.case:
        flags |= re.IGNORECASE
    try:
        return re.compile(body, flags)
    except re.error as e:
        raise SearchError(tr("Ungültiger regulärer Ausdruck: {msg} (Position {pos})",
                             msg=e.msg, pos=e.pos)) from e


def find_all(text: str, pattern: re.Pattern, start: int = 0, end: int | None = None):
    """Alle Treffer ohne Überlappung. Leere Treffer (z. B. bei ^) werden übersprungen."""
    end = len(text) if end is None else end
    return [(m.start(), m.end()) for m in pattern.finditer(text, start, end)
            if m.end() > m.start()]


def find_next(text: str, pattern: re.Pattern, pos: int, backwards: bool = False,
              wrap: bool = True):
    """Nächsten Treffer ab pos suchen (vorwärts: Anfang >= pos;
    rückwärts: Ende <= pos). Mit wrap wird am Dateiende/-anfang umgebrochen."""
    if not backwards:
        for m in pattern.finditer(text, pos):
            if m.end() > m.start():
                return m.start(), m.end()
        if wrap and pos > 0:
            return find_next(text, pattern, 0, False, wrap=False)
        return None
    last = None
    for s, e in find_all(text, pattern):
        if e <= pos:
            last = (s, e)
        else:
            break
    if last is None and wrap:
        hits = find_all(text, pattern, 0)
        return hits[-1] if hits else None
    return last


def match_at(text: str, pattern: re.Pattern, start: int, end: int):
    """Liefert den Treffer, wenn das Muster GENAU den Bereich start..end trifft.
    Der ganze Text wird mitgegeben, damit (?<!\\w) / ^ korrekt geprüft werden."""
    if end <= start:
        return None
    m = pattern.match(text, start)  # gleiche Regel wie find_next -> gleiche Treffer
    return m if m and m.end() == end else None


def expand(match: re.Match, replacement: str, opts: SearchOptions) -> str:
    if not opts.regex:
        return replacement  # wörtlich – kein \\1, kein Escape-Ärger
    try:
        return match.expand(replacement)
    except (re.error, IndexError) as e:
        raise SearchError(tr("Ungültiger Ersatztext: {err}", err=e)) from e


def replace_all(text: str, pattern: re.Pattern, replacement: str, opts: SearchOptions,
                start: int = 0, end: int | None = None):
    """Alle Treffer im Bereich ersetzen. Gibt (neuer_text, anzahl, treffer) zurück;
    treffer = Liste (anfang, ende, ersatz) bezogen auf den ALTEN Text."""
    end = len(text) if end is None else end
    hits = []
    for m in pattern.finditer(text, start, end):
        if m.end() > m.start():
            hits.append((m.start(), m.end(), expand(m, replacement, opts)))
    parts, last = [], 0
    for s, e, new in hits:
        parts.append(text[last:s])
        parts.append(new)
        last = e
    parts.append(text[last:])
    return "".join(parts), len(hits), hits
