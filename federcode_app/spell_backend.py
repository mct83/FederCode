# -*- coding: utf-8 -*-
"""
spell_backend.py – Rechtschreibprüfung ohne Fenster: Sprachen, Prüf-Backends, was geprüft wird.

Backends (alle mit .check(text) -> [(start, länge, aktion, ersatz)], .suggest(wort),
.add(wort), .ignore(wort), .close()):
    spell_com.WinSpellChecker  – echte Windows-Prüfung (nur Windows, siehe spell_com.py)
    FakeSpellChecker           – kleine eingebaute Wortliste; für Tests und Bildschirmfotos
    CombinedChecker            – „Deutsch + Englisch“: ein Wort gilt nur als falsch, wenn es
                                 in BEIDEN Sprachen falsch ist (praktisch für Code-Kommentare)
Was geprüft wird (mask_text): Text und Markdown komplett (außer Code und Links); in allen
anderen Sprachen (Python, JSON, HTML …) nur Kommentare und Strings. Alles andere wird durch
Leerzeichen ersetzt – so bleiben die Positionen gleich. Links, Mail-Adressen, Escape-Folgen
(\\n) und Platzhalter ({name}, %s) werden ebenfalls ausgeblendet; Wörter mit Ziffern,
Unterstrich oder BinnenGroßbuchstaben (camelCase) gelten nie als Fehler (skip_word).
Schnittstelle:
    SPELL_MODES, MODE_SHORT, mode_languages(modus)
    open_checker(modus, fake=False, available=None) -> (checker, sprachen, fehlende)
    mask_text(text, sprach_schlüssel) -> str           skip_word(wort) -> bool
    check_lines(checker, maskierter_text, cache) -> [(position, länge, wort, aktion, ersatz)]
Benutzt von: spell_actions.py, spell_selftest.py.
"""

import difflib
import re

from .highlight import tokenize
from .i18n import N_

SPELL_MODES = {"de-DE": N_("Deutsch"), "en-US": N_("Englisch"),
               "de-DE+en-US": N_("Deutsch + Englisch")}
MODE_SHORT = {"de-DE": "DE", "en-US": "EN", "de-DE+en-US": "DE+EN"}
PROSE_LANGS = ("plain", "markdown")
CHECK_TAGS = ("syn_comment", "syn_string")
PROSE_SKIP_TAGS = ("syn_code", "syn_link")
MAX_CACHE = 5000
MAX_LINE = 2000                      # längere Zeilen (Daten, minifiziert) werden nicht geprüft

_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
_NOISE = re.compile(r"(?:https?://|ftp://|www\.)\S+|[\w.+-]+@[\w-]+\.[\w.]+"
                    r"|\\[nrtbfv0'\"\\]|\\x[0-9A-Fa-f]{2}|\\u[0-9A-Fa-f]{4}"
                    r"|%[-+0-9.]*[sdifrxX]|\{[^{}\s]*\}|&\w+;")
_CAMEL = re.compile(r"[a-zäöüß][A-ZÄÖÜ]")


def mode_languages(mode: str) -> list:
    return [m for m in mode.split("+") if m in SPELL_MODES] or ["de-DE"]


def skip_word(word: str) -> bool:
    return (len(word) < 2 or any(ch.isdigit() or ch == "_" for ch in word)
            or _CAMEL.search(word) is not None)


def _blank(chars: list, start: int, end: int):
    for i in range(start, min(end, len(chars))):
        if chars[i] != "\n":
            chars[i] = " "


def mask_text(text: str, lang: str | None) -> str:
    """Nur die zu prüfenden Teile behalten, Rest -> Leerzeichen (gleiche Länge, gleiche Zeilen)."""
    lang = lang or "plain"
    if lang in PROSE_LANGS:
        chars = list(text)
        for tag, s, e in tokenize(text, lang):
            if tag in PROSE_SKIP_TAGS:
                _blank(chars, s, e)
    else:
        chars = [ch if ch == "\n" else " " for ch in text]
        for tag, s, e in tokenize(text, lang):
            if tag in CHECK_TAGS:
                chars[s:e] = text[s:e]
    masked = "".join(chars)
    return _NOISE.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), masked)


def check_lines(checker, masked: str, cache: dict) -> list:
    """Zeilenweise prüfen (Zwischenspeicher: unveränderte Zeilen kosten nichts)."""
    if len(cache) > MAX_CACHE:
        cache.clear()
    found, offset = [], 0
    for line in masked.split("\n"):
        if len(line) <= MAX_LINE and _WORD.search(line):
            hits = cache.get(line)
            if hits is None:
                hits = cache[line] = [
                    (s, n, line[s:s + n], a, r) for s, n, a, r in checker.check(line)
                    if 0 <= s < s + n <= len(line) and not skip_word(line[s:s + n])]
            found.extend((offset + s, n, w, a, r) for s, n, w, a, r in hits)
        offset += len(line) + 1
    return found


class CombinedChecker:
    """Mehrere Sprachen: Fehler nur, wenn alle Sprachen das Wort ablehnen."""

    def __init__(self, checkers: list):
        self.checkers = checkers

    def check(self, text: str) -> list:
        results = [c.check(text) for c in self.checkers]
        common = set.intersection(*({(s, n) for s, n, _a, _r in res} for res in results))
        return [hit for hit in results[0] if (hit[0], hit[1]) in common]

    def suggest(self, word: str) -> list:
        out = []
        for c in self.checkers:
            out += [w for w in c.suggest(word) if w not in out]
        return out

    def add(self, word: str):
        for c in self.checkers:
            c.add(word)

    def ignore(self, word: str):
        for c in self.checkers:
            c.ignore(word)

    def close(self):
        for c in self.checkers:
            c.close()


_FAKE_WORDS = {
    "de-DE": """der die das und ist ein eine einen nicht mit für auf im in zu es ich du wir sie
        hallo welt text datei dateien öffnen speichern prüfen fehler wort wörter rechtschreibung
        beispiel kommentar zeile zeilen schnell gut neu alt hier dort wird werden kann können
        diese dieser test tests heute morgen editor programm noch nur auch aus bei vom kein""",
    "en-US": """the a an and is are not with for on in to it i you we they hello world text file
        files open save check error word words spelling example comment line lines quick good
        new old here there will can this that test tests today editor program only also from
        brown fox jumps over lazy dog return value""",
}


class FakeSpellChecker:
    """Kleine Wortliste statt Windows – damit Tests und Bildschirmfotos überall laufen."""

    def __init__(self, language: str):
        self.language = language
        self.words = set(_FAKE_WORDS.get(language, "").split())
        self.ignored = set()

    def check(self, text: str) -> list:
        out = []
        for m in _WORD.finditer(text):
            w = m.group().lower()
            if w not in self.words and w not in self.ignored:
                out.append((m.start(), len(m.group()), 1, ""))
        return out

    def suggest(self, word: str) -> list:
        hits = difflib.get_close_matches(word.lower(), sorted(self.words), n=5, cutoff=0.6)
        return [h.capitalize() if word[:1].isupper() else h for h in hits]

    def add(self, word: str):
        self.words.add(word.lower())

    def ignore(self, word: str):
        self.ignored.add(word.lower())

    def close(self):
        pass


def open_checker(mode: str, fake: bool = False, available=None):
    """Prüfer für einen Modus öffnen. available = Sprachen, die der Selbsttest bestätigt hat.
    Gibt (prüfer, benutzte_sprachen, fehlende_sprachen) zurück; prüfer None = keine Sprache."""
    wanted = mode_languages(mode)
    use = [lg for lg in wanted if available is None or lg in available]
    missing = [lg for lg in wanted if lg not in use]
    if not use:
        return None, [], missing
    if fake:
        made = [FakeSpellChecker(lg) for lg in use]
    else:
        from .spell_com import WinSpellChecker
        made = []
        try:
            for lg in use:
                made.append(WinSpellChecker(lg))
        except Exception:
            for c in made:
                c.close()
            raise
    return (made[0] if len(made) == 1 else CombinedChecker(made)), use, missing
