# -*- coding: utf-8 -*-
"""
edit_tools.py – kleine Text-Werkzeuge ohne GUI (voll testbar).

Schnittstelle:
    toggle_comment(zeilen, zeilen_kommentar=None, block=None) -> neue Zeilen
        – Strg+/: alle Zeilen auskommentieren bzw. wieder freigeben
    indent_lines(zeilen, einrückung) / dedent_lines(zeilen, tabbreite) -> neue Zeilen
    next_indent(zeile, tabtext, öffner) -> Einrückung für die nächste Zeile (Auto-Einrückung)
    format_json(text, einrückung) -> (True, formatiert) | (False, Fehlermeldung)
    doc_counts(text) -> (zeilen, wörter, zeichen)
    format_info(text, sprache, endung) -> kurzer Text für die Statusleiste
    parse_goto(eingabe) -> (zeile, spalte) | None      – "120" oder "120:5"
Benutzt von: edit_actions.py, view_updates.py.
"""

import csv
import io
import json
import re

from .i18n import tr

_INDENT = re.compile(r"[ \t]*")


def toggle_comment(lines, line_comment=None, block=None):
    if line_comment:
        prefix = line_comment.rstrip()
        content = [ln for ln in lines if ln.strip()]
        all_commented = bool(content) and all(ln.lstrip().startswith(prefix) for ln in content)
        out = []
        if all_commented:
            for ln in lines:
                ind = _INDENT.match(ln).group(0)
                rest = ln[len(ind):]
                if rest.startswith(prefix):
                    rest = rest[len(prefix):]
                    if rest.startswith(" "):  # ein Leerzeichen nach "#" mit entfernen
                        rest = rest[1:]
                out.append(ind + rest)
            return out
        # Kommentarzeichen auf die kleinste gemeinsame Einrückung setzen
        min_ind = min((len(_INDENT.match(ln).group(0)) for ln in content), default=0)
        sep = "" if line_comment.endswith(" ") else " "  # "# text", "REM text"
        for ln in lines:
            if ln.strip():
                out.append(ln[:min_ind] + line_comment + sep + ln[min_ind:])
            else:
                out.append(ln)
        return out
    if block:
        start, end = block
        joined = "\n".join(lines)
        stripped = joined.strip()
        if stripped.startswith(start) and stripped.endswith(end):
            i = joined.index(start)
            j = joined.rindex(end)
            inner = joined[i + len(start):j]
            inner = inner[1:] if inner.startswith(" ") else inner
            inner = inner[:-1] if inner.endswith(" ") else inner
            return (joined[:i] + inner + joined[j + len(end):]).split("\n")
        ind = _INDENT.match(joined).group(0)
        return (ind + start + " " + joined[len(ind):] + " " + end).split("\n")
    return list(lines)


def indent_lines(lines, unit):
    return [unit + ln if ln.strip() else ln for ln in lines]


def dedent_lines(lines, tab_width):
    out = []
    for ln in lines:
        if ln.startswith("\t"):
            out.append(ln[1:])
        else:
            n = len(ln) - len(ln.lstrip(" "))
            out.append(ln[min(n, tab_width):])
    return out


def next_indent(line: str, unit: str, openers=("{", "[", "(")) -> str:
    """Einrückung übernehmen; endet die Zeile auf einem der openers: eine Stufe mehr."""
    ind = _INDENT.match(line).group(0)
    if openers and line.rstrip().endswith(tuple(openers)):
        ind += unit
    return ind


def format_json(text: str, indent: int = 4):
    stripped = text.strip()
    if not stripped:
        return False, tr("Der Text ist leer.")
    try:
        data = json.loads(stripped)
    except json.JSONDecodeError as e:
        return False, tr("{msg}\nZeile {line}, Spalte {col}", msg=e.msg, line=e.lineno, col=e.colno)
    return True, json.dumps(data, indent=indent, ensure_ascii=False)


def doc_counts(text: str, count_words: bool = True):
    lines = text.count("\n") + 1
    words = len(text.split()) if count_words else None
    return lines, words, len(text)


def format_info(text: str, lang: str, ext: str) -> str:
    if len(text) > 2_000_000:
        return ""
    if lang == "csv":
        first = text.split("\n", 1)[0]
        delim = "\t" if ext in (".tsv", ".tab") or "\t" in first else (
            ";" if first.count(";") > first.count(",") else ",")
        rows = [r for r in csv.reader(io.StringIO(text), delimiter=delim)
                if any(c.strip() for c in r)]
        cols = max((len(r) for r in rows[:1000]), default=0)
        return tr("CSV: {rows} Zeilen, {cols} Spalten", rows=len(rows), cols=cols)
    if lang == "json":
        try:
            json.loads(text)
            return tr("JSON: gültig")
        except json.JSONDecodeError as e:
            return tr("JSON: Fehler in Zeile {line}", line=e.lineno)
    if lang == "markdown":
        n = sum(1 for ln in text.splitlines() if re.match(r"#{1,6}\s", ln))
        return tr("Markdown: {n} Überschriften", n=n)
    if lang in ("html", "xml"):
        return tr("{lang}: {n} Tags", lang=lang.upper(), n=len(re.findall(r"<[A-Za-z][^>]*>", text)))
    return ""


def parse_goto(value: str):
    m = re.fullmatch(r"\s*(\d+)\s*(?:[:,.]\s*(\d+))?\s*", value or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 1)
