# -*- coding: utf-8 -*-
"""
i18n.py – Sprachumschaltung Deutsch (Standard) / Englisch für die ganze Oberfläche.

Prinzip: Im Quelltext steht jeder Anzeigetext auf DEUTSCH, eingepackt in tr("…").
Ist die Sprache „en“, wird der Text im Englisch-Wörterbuch (i18n_en*.py) nachgeschlagen;
fehlt er dort, bleibt er deutsch (nie ein Absturz). Platzhalter: tr("{n} Zeilen", n=5).
Ein Test prüft, dass es zu JEDEM tr("…")-Text im Programm eine englische Übersetzung gibt
und dass die Platzhalter übereinstimmen.

Schnittstelle:
    tr(text, **werte) -> str        übersetzter (und formatierter) Text
    N_(text) -> str                 nur markieren (Tabellen), später tr(variable)
    set_language("de"|"en")         unbekannte Codes -> "de"
    get_language() -> str
    LANGUAGES                       {"de": "Deutsch", "en": "English"}
    keys_text(text) -> str          „Strg+“/„Umschalt+“ im Text je nach Sprache (Strg/Ctrl)
Das Wörterbuch wird erst beim ersten Bedarf geladen (kein Import-Zyklus).
Benutzt von: fast allen Modulen mit Anzeigetexten.
"""

LANGUAGES = {"de": "Deutsch", "en": "English"}
_state = {"lang": "de", "en": None}


def set_language(code: str) -> str:
    _state["lang"] = code if code in LANGUAGES else "de"
    return _state["lang"]


def get_language() -> str:
    return _state["lang"]


def _english() -> dict:
    if _state["en"] is None:
        from .i18n_en import EN
        _state["en"] = EN
    return _state["en"]


def tr(text: str, **values) -> str:
    """Text in der eingestellten Sprache; mit Werten: Platzhalter {name} füllen."""
    if _state["lang"] == "en":
        text = _english().get(text, text)
    return text.format(**values) if values else text


def N_(text: str) -> str:
    """Markiert einen Text zum Übersetzen, ohne ihn jetzt zu übersetzen (für Tabellen/Konstanten;
    später mit tr(variable) anzeigen). Der Test findet N_("…") genau wie tr("…")."""
    return text


def keys_text(text: str) -> str:
    """Englisch: „Strg+“ -> „Ctrl+“, „Umschalt+“ -> „Shift+“ (Deutsch bleibt)."""
    if _state["lang"] == "en":
        return text.replace("Strg+", "Ctrl+").replace("Umschalt+", "Shift+")
    return text
