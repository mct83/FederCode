# -*- coding: utf-8 -*-
"""
crash_guard.py – Sicherheitsnetz: unerwartete Fehler protokollieren und anzeigen.

Warum: Die EXE läuft ohne Konsole („windowed“). Ein Python-Fehler im Hintergrund war dort
unsichtbar – oder beendete das Programm still (Fehler bis 2.2.0: Absturz bei Strg+V, siehe
editor_widget.py). Jetzt gilt: Fehler → Eintrag in crash.log + Meldungsfenster, das Programm
läuft weiter.

Schnittstelle:
    crash_log_path() -> Path         %APPDATA%/FederCode/crash.log (Mac/Linux: neben settings.json)
    write_crash_log(exc_type, exc, tb, where="") -> Path | None   (wirft nie)
    install(root)                    sys.excepthook, threading.excepthook und
                                     root.report_callback_exception einhängen
    run_mainloop(root)               root.mainloop(), das nach einem Fehler weiterläuft
    guarded(root, func) -> func'     Python-Funktion für TCL-Befehle (createcommand) absichern
Das Meldungsfenster erscheint höchstens 3-mal pro Sitzung (danach nur noch crash.log), damit
eine Fehlerschleife das Programm nicht lahmlegt.
"""

import datetime
import platform
import sys
import threading
import tkinter as tk
import traceback
from tkinter import messagebox

from . import APP_NAME, VERSION
from .i18n import tr
from .settings import settings_file

MAX_DIALOGS = 3
MAX_LOG_BYTES = 512 * 1024
_state = {"dialogs": 0}


def crash_log_path():
    return settings_file().parent / "crash.log"


def write_crash_log(exc_type, exc, tb, where: str = ""):
    """Eintrag mit Zeit, Version, System und Traceback anhängen. Gibt den Pfad zurück
    (None, wenn selbst das Schreiben scheitert) und wirft nie."""
    try:
        path = crash_log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size > MAX_LOG_BYTES:
            path.replace(path.with_suffix(".old"))
        head = (f"=== {datetime.datetime.now():%Y-%m-%d %H:%M:%S} · {APP_NAME} {VERSION} · "
                f"Python {platform.python_version()} · Tk {tk.TkVersion} · {platform.platform()}")
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{head}\n{('Ort: ' + where + chr(10)) if where else ''}{text}\n")
        return path
    except Exception:
        return None


def _report(exc_type, exc, tb, where=""):
    """Protokollieren und (begrenzt) anzeigen. Fehler im Fehlerbehandler werden verschluckt."""
    if exc_type is not None and issubclass(exc_type, (KeyboardInterrupt, SystemExit)):
        return
    path = write_crash_log(exc_type, exc, tb, where)
    try:
        if _state["dialogs"] >= MAX_DIALOGS or tk._default_root is None:
            return
        _state["dialogs"] += 1
        short = "".join(traceback.format_exception_only(exc_type, exc)).strip()
        messagebox.showerror(
            tr("FederCode – Unerwarteter Fehler"),
            tr("Ein unerwarteter Fehler ist aufgetreten. FederCode läuft weiter, bitte speichere "
               "deine Arbeit bald.\n\n{error}\n\nDetails stehen in:\n{path}",
               error=short[:400], path=path or tr("(konnte nicht geschrieben werden)")))
    except Exception:
        pass


def install(root):
    """Alle Fehlerwege auf _report umleiten."""
    sys.excepthook = lambda t, e, tb: _report(t, e, tb, "sys.excepthook")
    threading.excepthook = lambda a: _report(a.exc_type, a.exc_value, a.exc_traceback,
                                             f"Thread {getattr(a.thread, 'name', '?')}")
    root.report_callback_exception = lambda t, e, tb: _report(t, e, tb, "Tk-Rückruf")


def run_mainloop(root, max_restarts: int = 50):
    """mainloop(), das nach einem Fehler in einem TCL-Befehl wieder einsteigt (Python beendet
    mainloop() bei solchen Fehlern sonst mit einer Ausnahme)."""
    for _ in range(max_restarts):
        try:
            root.mainloop()
            return
        except Exception:
            _report(*sys.exc_info(), where="mainloop")
            try:
                if not root.winfo_exists():
                    return
            except tk.TclError:
                return


def guarded(root, func):
    """func so verpacken, dass Fehler gemeldet statt aus mainloop() geworfen werden."""
    def wrapper(*args):
        try:
            return func(*args)
        except Exception:
            _report(*sys.exc_info(), where=getattr(func, "__name__", "Rückruf"))
    return wrapper
