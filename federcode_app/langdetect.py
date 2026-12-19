# -*- coding: utf-8 -*-
"""
langdetect.py – Sprache (für die Färbung) automatisch erkennen.

Zweck:     1. über die Dateiendung (aus languages.LANGUAGES[..]["exts"]),
           2. über besondere Dateinamen (Dockerfile, .gitignore …),
           3. über den Inhalt (Shebang "#!", "<?xml", "<!DOCTYPE html",
              JSON-Anfang, "@echo off", "Windows Registry Editor", Log-Zeitstempel).
Schnittstelle:
    detect_language(pfad_oder_None, text) -> Sprach-Schlüssel ("plain" wenn unbekannt)
    language_for_extension(pfad) -> Schlüssel | None
Ohne GUI testbar. Benutzt von view_updates.py.
"""

import json
import os
import re

from .languages import LANGUAGES

EXT_MAP = {ext: key for key, lang in LANGUAGES.items() for ext in lang["exts"]}

SPECIAL_NAMES = {
    "dockerfile": "shell", "makefile": "shell", ".bashrc": "shell", ".zshrc": "shell",
    ".gitignore": "ini", ".gitattributes": "ini", ".npmrc": "ini", ".env": "ini",
    "cmakelists.txt": "shell",
}

_SHEBANG = (
    (re.compile(r"python"), "python"),
    (re.compile(r"\b(?:bash|sh|zsh|ksh|dash)\b"), "shell"),
    (re.compile(r"\b(?:node|deno|bun)\b"), "javascript"),
    (re.compile(r"\b(?:pwsh|powershell)\b"), "powershell"),
    (re.compile(r"\bphp\b"), "php"),
)
_LOG_LINE = re.compile(r"^\s*\[?(?:\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}|\d{2}:\d{2}:\d{2})")


def language_for_extension(path: str | None):
    if not path:
        return None
    name = os.path.basename(path).lower()
    if name in SPECIAL_NAMES:
        return SPECIAL_NAMES[name]
    return EXT_MAP.get(os.path.splitext(name)[1])


def detect_from_content(text: str) -> str:
    head = text[:4000].lstrip("\ufeff \t\r\n")
    low = head[:300].lower()
    if head.startswith("#!"):
        first = head.split("\n", 1)[0]
        for rx, key in _SHEBANG:
            if rx.search(first):
                return key
    if low.startswith("<?php"):
        return "php"
    if low.startswith("<?xml"):
        return "html" if "<html" in low else "xml"
    if low.startswith("<!doctype html") or low.startswith("<html"):
        return "html"
    if low.startswith("<svg"):
        return "xml"
    if head.startswith(("Windows Registry Editor", "REGEDIT4")):
        return "reg"
    if low.startswith("@echo off"):
        return "batch"
    if head[:1] in "{[" and head:
        if len(text) > 2_000_000:
            return "json"
        try:
            json.loads(text.lstrip("\ufeff"))
            return "json"
        except ValueError:
            pass
    lines = [ln for ln in head.split("\n")[:15] if ln.strip()]
    if len(lines) >= 3 and sum(1 for ln in lines if _LOG_LINE.match(ln)) >= len(lines) * 0.6:
        return "log"
    return "plain"


def detect_language(path: str | None, text: str) -> str:
    return language_for_extension(path) or detect_from_content(text)
