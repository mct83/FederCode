# -*- coding: utf-8 -*-
"""
text_tools.py – Reine Text-Werkzeuge (Groß/Klein, Zeilen, Base64, URL) (2.6.0).

Zweck:     100 % stdlib-only Text-Transformationen ohne GUI-Abhängigkeit.
           Wirkt auf beliebige Strings (Auswahl oder gesamtes Dokument).
Schnittstelle:
    to_upper(text) / to_lower(text) / to_title(text)
    remove_blank_lines(text)
    sort_lines_asc(text) / sort_lines_desc(text)
    remove_duplicate_lines(text)
    base64_encode(text) / base64_decode(text)   (wirft ValueError bei ungültigem Base64)
    url_encode(text) / url_decode(text)
Benutzt von: text_tool_actions.py, tests/test_text_tools.py.
"""

import base64
import binascii
from urllib.parse import quote, unquote


def to_upper(text: str) -> str:
    return text.upper()


def to_lower(text: str) -> str:
    return text.lower()


def to_title(text: str) -> str:
    return text.title()


def _split_trailing_newline(text: str) -> tuple[list[str], bool]:
    """Teilt in Zeilen und merkt sich, ob ein abschließender Zeilenumbruch vorhanden war."""
    if not text:
        return [], False
    has_trailing = text.endswith("\n")
    lines = text.splitlines()
    return lines, has_trailing


def _rejoin(lines: list[str], had_trailing: bool) -> str:
    if not lines:
        return ""
    return "\n".join(lines) + ("\n" if had_trailing else "")


def remove_blank_lines(text: str) -> str:
    """Entfernt leere und nur aus Leerzeichen/Tabs bestehende Zeilen."""
    lines, trailing = _split_trailing_newline(text)
    kept = [ln for ln in lines if ln.strip()]
    return _rejoin(kept, trailing and bool(kept))


def sort_lines_asc(text: str) -> str:
    """Sortiert Zeilen aufsteigend (A -> Z, Groß-/Kleinschreibung als Tie-Breaker)."""
    lines, trailing = _split_trailing_newline(text)
    return _rejoin(sorted(lines, key=lambda s: (s.casefold(), s)), trailing)


def sort_lines_desc(text: str) -> str:
    """Sortiert Zeilen absteigend (Z -> A)."""
    lines, trailing = _split_trailing_newline(text)
    return _rejoin(sorted(lines, key=lambda s: (s.casefold(), s), reverse=True), trailing)


def remove_duplicate_lines(text: str) -> str:
    """Entfernt doppelte Zeilen und behält die Reihenfolge des ersten Vorkommens."""
    lines, trailing = _split_trailing_newline(text)
    seen: set[str] = set()
    out: list[str] = []
    for ln in lines:
        if ln not in seen:
            seen.add(ln)
            out.append(ln)
    return _rejoin(out, trailing)


def base64_encode(text: str) -> str:
    """Kodiert UTF-8-Text als Base64."""
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def base64_decode(text: str) -> str:
    """Dekodiert Base64 zu UTF-8-Text. Wirft ValueError bei ungültigen Daten."""
    cleaned = "".join(text.split())
    if not cleaned:
        return ""
    try:
        raw = base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"Ungültiges Base64: {exc}") from exc
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Dekodierte Daten sind kein gültiges UTF-8: {exc}") from exc


def url_encode(text: str) -> str:
    """Kodiert Text als Prozent-Kodierung für URLs."""
    return quote(text, safe="")


def url_decode(text: str) -> str:
    """Dekodiert URL-Prozent-Kodierung zurück in normalen Text."""
    return unquote(text)
