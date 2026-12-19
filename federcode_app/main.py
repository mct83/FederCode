# -*- coding: utf-8 -*-
"""
main.py – Startpunkt: Fenster erzeugen, Datei aus der Befehlszeile öffnen.

Schnittstelle: main(argv=None). Fehlerbehandlung: crash_guard.py. Aufgerufen von ../federcode.py (auch in EXE und Mac-App).
    --spell-selftest <datei> [--fake]: nur Selbsttest der Rechtschreibprüfung (spell_selftest.py)
    start_file_from_argv(argv) -> Pfad | None  (ignoriert „-psn_…“ von alten macOS-Versionen)
Mac: Dateien aus Finder/Dock kommen nicht über argv, sondern über
mac_integration.install_handlers (::tk::mac::OpenDocument).
"""

import sys
import tkinter as tk

from . import crash_guard
from .app import FederCodeApp


def _windows_dpi_awareness():
    """Scharfe Schrift auf Bildschirmen mit Skalierung (125 %, 150 % …)."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def start_file_from_argv(argv):
    for arg in argv[1:]:
        if not arg.startswith("-psn_"):
            return arg
    return None


def main(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) > 1 and argv[1] == "--spell-selftest":   # Kindprozess, siehe spell_selftest.py
        from .spell_selftest import child_main
        sys.exit(child_main(argv[2:]))
    _windows_dpi_awareness()   # nur Windows; Mac/Linux skalieren selbst
    root = tk.Tk(className="FederCode")
    crash_guard.install(root)   # Fehler → crash.log + Meldung statt stilles Beenden (EXE ohne Konsole)
    FederCodeApp(root, start_file=start_file_from_argv(argv))
    crash_guard.run_mainloop(root)
