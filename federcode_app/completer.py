# -*- coding: utf-8 -*-
"""
completer.py – Reine Logik für die Code-Vorschläge (AutoVervollständigung, 2.4.0).

Zweck:     Baut aus vier Quellen die Vorschlagsliste auf und sortiert sie:
           Sprach-Schlüsselwörter/-Eingebautes, „fertige Bausteine“ (Snippets),
           Wörter aus dem aktuellen Dokument und – für JSON – Schlüssel, die im
           Dokument schon vorkommen. Hier gibt es KEINE GUI; das Fenster sitzt in
           completion_popup.py.
Schnittstelle:
    word_prefix(line_vor_cursor, lang="") -> str letztes Wortzeichen-Präfix ("" keins)
    doc_words(text) -> Tuple                     Dokumentwörter (ab 2 Zeichen)
    json_doc_keys(text) -> Tuple                 Schlüssel aus "schlüssel": Mustern
    suggest(prefix, lang, doc_words=(), json_keys=(), limit=10)
        -> Liste von (einfüge_text, art, anzeige); art: "kw", "builtin", "snippet",
           "doc" oder "jsonkey"; Bestes zuerst, exakt Volltipptes ausgeschlossen.
Benutzt von: completion_actions.py. Daten: completion_data.py.
"""
import re

from . import completion_data

WORD_RX = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
PREFIX_RX = re.compile(r"[A-Za-z0-9_]*$")
HYPHEN_PREFIX_RX = re.compile(r"[A-Za-z0-9_-]*$")
HYPHEN_LANGS = frozenset(("css", "powershell", "html", "xml", "json"))
JSON_KEY_RX = re.compile(r"\"((?:[^\"\\\n]|\\.)*)\"\s*:")
MAX_SCAN = 2_000_000      # größere Dokumente werden nur bis hierher durchsucht
MIN_WORD_LEN = 2
LIMIT = 10


def word_prefix(line_vor_cursor, lang=""):
    """Letztes Wortzeichen-Präfix direkt vor dem Cursor ("" wenn keines).
    In CSS/PowerShell/HTML/XML/JSON zählt auch „-“ dazu (z. B. background-color, -eq)."""
    rx = HYPHEN_PREFIX_RX if lang in HYPHEN_LANGS else PREFIX_RX
    match = rx.search(line_vor_cursor)
    return match.group(0) if match else ""


def doc_words(text):
    """Alle Wortzeichen-Fragmente des Dokuments (ab 2 Zeichen), dedupliziert, alphabetisch."""
    words = {w for w in WORD_RX.findall(text[:MAX_SCAN]) if len(w) >= MIN_WORD_LEN}
    return tuple(sorted(words, key=str.lower))


def json_doc_keys(text):
    """Schlüssel, die im Dokument schon als \"schlüssel\": vorkommen (dedupliziert,
    in Reihenfolge des Erscheinens); \\\" und \\\\ werden wieder aufgelöst."""
    keys = (raw.replace('\\"', '"').replace('\\\\', '\\')
            for raw in JSON_KEY_RX.findall(text[:MAX_SCAN]))
    return tuple(dict.fromkeys(keys))


def suggest(prefix, lang, doc_words=(), json_keys=(), limit=LIMIT):
    """Beste Treffer, Bestes zuerst. Exakt Volltipptes wird ausgelassen, Snippets
    (anderer Einfügetext als der Name) bleiben auch dann erhalten."""
    prefix_low = prefix.lower()
    pools = []
    if lang == "json":
        pools.append((0, ((k, "jsonkey", k, k) for k in json_keys)))
    pools.append((1, ((w, art, w, w) for w, art in completion_data.LANG_WORDS.get(lang, ()))))
    pools.append((2, ((name, "snippet", name + " …", text)
                      for name, text in completion_data.SNIPPETS.get(lang, ()))))
    pools.append((3, ((w, "doc", w, w) for w in doc_words)))
    found, seen = [], set()
    for rang, pool in pools:
        for word, art, anzeige, einfuege in pool:
            low = word.lower()
            if art != "snippet" and low == prefix_low:
                continue                      # ist bereits vollständig getippt
            if prefix_low and not low.startswith(prefix_low):
                continue
            if einfuege in seen:
                continue                      # derselbe Einfügetext steht schon dabei
            seen.add(einfuege)
            found.append((rang, low, einfuege, art, anzeige))
    found.sort(key=lambda item: (item[0], item[1]))
    return [(einfuege, art, anzeige) for _rang, _low, einfuege, art, anzeige in found[:limit]]