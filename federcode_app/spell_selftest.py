# -*- coding: utf-8 -*-
"""
spell_selftest.py – Selbsttest der Windows-Rechtschreibprüfung in einem EIGENEN Prozess.

Warum ein eigener Prozess? Die COM-Anbindung (spell_com.py) ruft Windows-Funktionen über
Methodennummern auf. Geht dabei etwas grundlegend schief (falsche Nummer, defekte
Windows-Komponente), stürzt der Prozess ab, ohne dass Python das abfangen kann. Stürzt der
Test-Prozess ab, bleibt FederCode selbst heil und die Prüfung einfach ausgeschaltet.

Ablauf: FederCode startet sich selbst mit  --spell-selftest <ergebnis.json> [--fake]
(EXE: FederCode.exe …, sonst: python federcode.py …). Der Kindprozess prüft Deutsch und
Englisch mit einem absichtlich falschen Wort, holt Vorschläge und schreibt das Ergebnis als
JSON. Fehlt die Datei (Absturz) oder dauert es zu lange, gilt der Test als fehlgeschlagen.
Schnittstelle:
    child_main(args) -> int                    im Kindprozess (aufgerufen von main.py)
    selftest_command(out_path, fake) -> list   Befehlszeile für den Kindprozess
    run_selftest(fake=False, timeout=30, command=None) -> dict
        {"ok": bool, "languages": [...], "error": str}   (blockiert – im Thread aufrufen)
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ARG = "--spell-selftest"
SAMPLES = {"de-DE": ("Das ist ein Tesst.", "Tesst"), "en-US": ("This is a tesst.", "tesst")}


def _test_language(lang: str, fake: bool) -> str:
    """Leerer Text = Sprache funktioniert, sonst Grund."""
    from .spell_backend import open_checker
    checker, used, _missing = open_checker(lang, fake=fake)
    if checker is None:
        return "nicht verfügbar"
    try:
        sentence, wrong = SAMPLES[lang]
        hits = checker.check(sentence)
        start = sentence.index(wrong)
        if not any(s <= start < s + n for s, n, _a, _r in hits):
            return "Testwort nicht erkannt"
        checker.suggest(wrong)
        checker.check("😀 " + sentence)     # Emoji: UTF-16-Umrechnung
        return ""
    finally:
        checker.close()


def child_main(args) -> int:
    out = args[0] if args else ""
    fake = "--fake" in args
    result = {"ok": False, "languages": [], "error": ""}
    errors = []
    for lang in SAMPLES:
        try:
            why = _test_language(lang, fake)
        except Exception as err:          # z. B. COM-Fehler, Sprache nicht installiert
            why = str(err) or type(err).__name__
        if why:
            errors.append(f"{lang}: {why}")
        else:
            result["languages"].append(lang)
    result["ok"] = bool(result["languages"])
    result["error"] = "; ".join(errors)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(result, f)
    return 0 if result["ok"] else 1


def selftest_command(out_path: str, fake: bool = False) -> list:
    if getattr(sys, "frozen", False):          # EXE / Mac-App: sich selbst starten
        cmd = [sys.executable]
    else:
        cmd = [sys.executable, str(Path(__file__).resolve().parent.parent / "federcode.py")]
    return cmd + [ARG, out_path] + (["--fake"] if fake else [])


def run_selftest(fake: bool = False, timeout: float = 30, command=None) -> dict:
    fd, out = tempfile.mkstemp(prefix="federcode-spell-", suffix=".json")
    os.close(fd)
    os.remove(out)
    cmd = command(out) if command else selftest_command(out, fake)
    flags = 0x08000000 if sys.platform == "win32" else 0     # CREATE_NO_WINDOW
    try:
        proc = subprocess.run(cmd, timeout=timeout, creationflags=flags,
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
        if not os.path.exists(out):
            return {"ok": False, "languages": [],
                    "error": f"Testprozess abgestürzt (Code {proc.returncode})"}
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        return {"ok": bool(data.get("ok")), "languages": list(data.get("languages", [])),
                "error": str(data.get("error", ""))}
    except subprocess.TimeoutExpired:
        return {"ok": False, "languages": [], "error": "Zeitüberschreitung"}
    except (OSError, ValueError) as err:
        return {"ok": False, "languages": [], "error": str(err)}
    finally:
        try:
            os.remove(out)
        except OSError:
            pass
