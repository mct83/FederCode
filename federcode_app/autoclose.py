# -*- coding: utf-8 -*-
"""
autoclose.py – Reine Logik: Auto-Schließen von Klammern/Anführungszeichen und
HTML-Endtags (2.4.0).

Zweck:     Entscheidung treffen, was beim Tippen eines Zeichens an der Cursor-
           stelle passieren soll: Paar einfügen („(" wird "()", Cursor bleibt in
           der Mitte), über ein bestehendes Schließzeichen hinwegspringen, eine
           Markierung einschließen oder in HTML/XML/PHP das Endtag ergänzen. Die
           GUI (completion_actions.py) führt die Entscheidung nur aus.
Schnittstelle:
    is_shortcut_state(state) -> bool
        True bei Tastenkürzeln (Strg ohne AltGr, Win/Cmd); AltGr (Windows: Strg+Alt)
        und Option (macOS) werden für druckbare Zeichen wie { [ ] } durchgelassen.
    action_for(ch, next_char, before_text, has_selection=False, lang="")
        -> None                   Zeichen einfach tippen (Tk-Standard)
        -> ("pair", closer)       ch+closer einfügen, Cursor dazwischen
        -> ("skip",)              über next_char hinwegspringen (== ch)
        -> ("wrap", closer)       Markierung mit ch … closer umschließen
        -> ("html_close", name)   </name> in die nächste Zeile setzen
    next_char    = Zeichen an der Cursorstelle ("" wenn keines)
    before_text  = Text vor der Cursorstelle (letzte Zeilen, für Tag-Erkennung)
    has_selection = True, wenn im Text etwas markiert ist
    lang         = Sprachschlüssel (für das Endtag nur html/xml/php)
Benutzt von: completion_actions.py. Wiederverwendung: VOID aus brackets.py.
"""
import re

from .brackets import VOID

PAIRS = {"(": ")", "[": "]", "{": "}", "\"": "\"", "'": "'", "`": "`"}
CLOSERS = frozenset(PAIRS.values())
QUOTES = frozenset("\"'`")
CHARS = frozenset(PAIRS) | CLOSERS | {">"}   # Zeichen, die die GUI überhaupt prüft
TAG_LANGS = ("html", "xml", "php")
WORD_CH = re.compile(r"[A-Za-z0-9_]")
# Öffnendes Tag direkt vor dem Cursor: <name …Attribute… (kein anderes < oder > dazwischen)
TAG_OPEN_RX = re.compile(r"<([A-Za-z][A-Za-z0-9:._-]*)((?:\"[^\"]*\"|'[^']*'|[^<>\"'])*)$")
CTRL_MASK = 0x0004
ALT_MASK = 0x0008 | 0x20000    # Alt/Option bzw. Alt-Bit von Windows-AltGr (Ctrl+Alt)
META_MASK = 0x0040             # Win / Command (Super/Meta)


def is_shortcut_state(state):
    """True, wenn Tk event.state ein Tastenkürzel (nicht AltGr/Option) anzeigt."""
    if state & META_MASK:
        return True
    if (state & CTRL_MASK) and not (state & ALT_MASK):
        return True
    return False


def action_for(ch, next_char, before_text, has_selection=False, lang=""):
    """Was soll beim Tippen von ch an der Cursorstelle passieren? (Modul-Docstring)"""
    if ch == ">":
        return _html_close(before_text, lang)
    if ch in PAIRS:
        if has_selection:
            return ("wrap", PAIRS[ch])
        closer = PAIRS[ch]
        if ch == closer and next_char == closer:
            return ("skip",)       # nur bei Quotes (Öffner == Schließer), nie bei (( / [[ / {{
        if ch in QUOTES and WORD_CH.match(next_char):
            return None            # z. B. Apostroph in „don't“ – nicht stören
        return ("pair", closer)
    if ch in CLOSERS and next_char == ch:
        return ("skip",)
    return None


def _html_close(before_text, lang):
    """Endtag zum öffnenden Tag direkt vor dem Cursor – oder None."""
    if lang not in TAG_LANGS:
        return None
    match = TAG_OPEN_RX.search(before_text)
    if not match:
        return None
    name, attrs = match.group(1), match.group(2)
    if name.lower() in VOID or attrs.rstrip().endswith("/"):
        return None                # <br>, <img …> oder <br /> – kein Endtag nötig
    return ("html_close", name)