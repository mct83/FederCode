# -*- coding: utf-8 -*-
"""
diff_logic.py – Dateivergleich OHNE GUI (voll testbar), mit difflib aus Python.

Ergebnis ist eine Liste gleich langer „Zeilenpaare“ (Row) für zwei Spalten:
links Datei A, rechts Datei B. Fehlt auf einer Seite eine Zeile, ist sie None
(die Anzeige zeigt dort eine graue Leerzeile, damit beide Seiten auf gleicher
Höhe bleiben). Geänderte Zeilen bekommen zusätzlich die Zeichenbereiche, die
sich innerhalb der Zeile unterscheiden (Wort-/Zeichen-Unterschiede).

Schnittstelle:
    DiffOptions(ignore_ws=False, ignore_case=False)
    split_lines(text) -> list[str]           – "\\n" am Ende erzeugt keine Extra-Zeile
    compute_diff(a, b, optionen) -> DiffResult   (a/b: Text oder Liste von Zeilen)
        .rows   – list[Row]; Row.kind: "equal" | "insert" | "delete" | "replace"
                  Row.left_no/right_no (1-basiert oder None), Row.left/right (Text/None)
                  Row.left_spans/right_spans: [(anfang, ende), …] nur bei "replace"
        .hunks  – [(erste_row, letzte_row_plus_1), …] = die einzelnen Unterschiede
        .added / .removed / .changed – Anzahl Zeilen
        .count  – Anzahl Unterschiede (= len(hunks)), .identical
    inline_spans(a, b, optionen) -> (spans_a, spans_b)
    next_hunk(hunks, row, rückwärts=False) -> Index in hunks oder None (springt im Kreis)
    summary(result) -> deutscher Text für die Anzeige
Benutzt von: diff_window.py
"""

import difflib
import re
from dataclasses import dataclass, field

from .i18n import tr

TOKEN = re.compile(r"\w+|\s+|[^\w\s]")
MAX_INLINE_TOKENS = 4000   # sehr lange Zeilen: ganze Zeile markieren (schneller)


@dataclass
class DiffOptions:
    ignore_ws: bool = False     # Leerzeichen/Tabs: Anzahl egal, am Rand egal
    ignore_case: bool = False   # Groß-/Kleinschreibung egal


@dataclass
class Row:
    kind: str
    left_no: int | None
    left: str | None
    right_no: int | None
    right: str | None
    left_spans: list = field(default_factory=list)
    right_spans: list = field(default_factory=list)


@dataclass
class DiffResult:
    rows: list
    hunks: list
    added: int = 0
    removed: int = 0
    changed: int = 0

    @property
    def count(self) -> int:
        return len(self.hunks)

    @property
    def identical(self) -> bool:
        return not self.hunks


def split_lines(text: str) -> list:
    if text == "":
        return []
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()
    return lines


def _norm(s: str, opts: DiffOptions) -> str:
    if opts.ignore_ws:
        s = " ".join(s.split())
    if opts.ignore_case:
        s = s.casefold()
    return s


def _token_key(tok: str, opts: DiffOptions) -> str:
    if opts.ignore_ws and tok.isspace():
        return " "
    return tok.casefold() if opts.ignore_case else tok


def _merge(spans):
    out = []
    for a, b in spans:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        elif b > a:
            out.append((a, b))
    return out


def _char_spans(wa: str, wb: str, opts: DiffOptions):
    """Zeichen-Unterschiede in zwei ähnlichen Wörtern („Katze“/„Kater“).
    None, wenn die Wörter zu verschieden sind (dann ganzes Wort markieren)."""
    ka = wa.casefold() if opts.ignore_case else wa
    kb = wb.casefold() if opts.ignore_case else wb
    m = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    if len(wa) < 3 or len(wb) < 3 or m.ratio() < 0.6:
        return None, None
    sa, sb = [], []
    for tag, i1, i2, j1, j2 in m.get_opcodes():
        if tag != "equal":
            sa.append((i1, i2))
            sb.append((j1, j2))
    return sa, sb


def inline_spans(a: str, b: str, opts: DiffOptions | None = None):
    """Welche Zeichen unterscheiden sich innerhalb einer geänderten Zeile?
    Verglichen wird Wort für Wort (Wörter, Leerraum, Satzzeichen einzeln)."""
    opts = opts or DiffOptions()
    ta, tb = list(TOKEN.finditer(a)), list(TOKEN.finditer(b))
    if len(ta) + len(tb) > MAX_INLINE_TOKENS:
        return [(0, len(a))] if a else [], [(0, len(b))] if b else []
    ka = [_token_key(m.group(), opts) for m in ta]
    kb = [_token_key(m.group(), opts) for m in tb]
    sa, sb = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and i2 - i1 == 1 and j2 - j1 == 1:
            # genau ein Wort gegen ein Wort: wenn ähnlich, Zeichen genau markieren
            ca, cb = _char_spans(ta[i1].group(), tb[j1].group(), opts)
            if ca is not None:
                sa += [(ta[i1].start() + x, ta[i1].start() + y) for x, y in ca]
                sb += [(tb[j1].start() + x, tb[j1].start() + y) for x, y in cb]
                continue
        if i2 > i1:
            sa.append((ta[i1].start(), ta[i2 - 1].end()))
        if j2 > j1:
            sb.append((tb[j1].start(), tb[j2 - 1].end()))
    if opts.ignore_ws:  # reine Leerraum-Bereiche nicht markieren
        sa = [(x, y) for x, y in sa if a[x:y].strip()]
        sb = [(x, y) for x, y in sb if b[x:y].strip()]
    return _merge(sa), _merge(sb)


def compute_diff(a, b, opts: DiffOptions | None = None) -> DiffResult:
    opts = opts or DiffOptions()
    la = split_lines(a) if isinstance(a, str) else list(a)
    lb = split_lines(b) if isinstance(b, str) else list(b)
    na, nb = [_norm(x, opts) for x in la], [_norm(x, opts) for x in lb]
    rows, hunks = [], []
    res = DiffResult(rows, hunks)
    matcher = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        start = len(rows)
        if tag == "equal":
            for k in range(i2 - i1):
                rows.append(Row("equal", i1 + k + 1, la[i1 + k], j1 + k + 1, lb[j1 + k]))
            continue
        n = max(i2 - i1, j2 - j1)
        for k in range(n):
            i, j = i1 + k, j1 + k
            has_a, has_b = i < i2, j < j2
            if has_a and has_b:
                sa, sb = inline_spans(la[i], lb[j], opts)
                rows.append(Row("replace", i + 1, la[i], j + 1, lb[j], sa, sb))
                res.changed += 1
            elif has_a:
                rows.append(Row("delete", i + 1, la[i], None, None))
                res.removed += 1
            else:
                rows.append(Row("insert", None, None, j + 1, lb[j]))
                res.added += 1
        hunks.append((start, len(rows)))
    return res


def next_hunk(hunks, row: int, backwards: bool = False):
    """Nächster (bzw. vorheriger) Unterschied ab Zeilenpaar `row`, im Kreis."""
    if not hunks:
        return None
    if backwards:
        for idx in range(len(hunks) - 1, -1, -1):
            if hunks[idx][0] < row:
                return idx
        return len(hunks) - 1
    for idx, (start, _end) in enumerate(hunks):
        if start > row:
            return idx
    return 0


def summary(res: DiffResult) -> str:
    if res.identical:
        return tr("Keine Unterschiede")
    word = tr("Unterschied") if res.count == 1 else tr("Unterschiede")
    return tr("{count} {word} – Zeilen: {changed} geändert, {added} hinzugefügt, "
              "{removed} entfernt", count=res.count, word=word, changed=res.changed,
              added=res.added, removed=res.removed)
