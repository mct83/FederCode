# -*- coding: utf-8 -*-
"""
diff_open.py – Menü „Extras → Dateien vergleichen …“: Dateien auswählen und das
Vergleichsfenster (diff_window.py) öffnen.

Zwei Wege:
  * aktueller Editor-Inhalt (auch ungespeichert) gegen eine andere Datei
  * zwei beliebige Dateien
Schnittstelle:
    DiffSource(label, path=None, text="", newline="LF", encoding="utf-8", from_editor=False)
        .reload(app)   – Datei neu lesen bzw. Editor-Inhalt neu holen (Knopf „Aktualisieren“)
    source_from_file(pfad) -> DiffSource       (wirft OSError)
    source_from_editor(app) -> DiffSource
    compare_files(app) -> DiffWindow | None    – fragt den Weg ab, wählt Dateien, öffnet Fenster
Erwartet in app: root, path, text, newline, encoding.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox

from . import file_io
from .i18n import tr
from .file_actions import filetypes


@dataclass
class DiffSource:
    label: str
    path: str | None = None
    text: str = ""
    newline: str = "LF"
    encoding: str = "utf-8"
    from_editor: bool = False

    def reload(self, app):
        if self.from_editor:
            new = source_from_editor(app)
        elif self.path:
            new = source_from_file(self.path)
        else:
            return
        self.text, self.newline, self.encoding = new.text, new.newline, new.encoding


def source_from_file(path: str) -> DiffSource:
    loaded = file_io.load_file(path)
    return DiffSource(Path(path).name, path, loaded.text, loaded.newline, loaded.encoding)


def source_from_editor(app) -> DiffSource:
    name = Path(app.path).name if app.path else tr("Neu")
    return DiffSource(tr("{name} (Editor)", name=name), app.path, app.text.get("1.0", "end-1c"),
                      app.newline, app.encoding, from_editor=True)


def _ask_file(app, title):
    folder = os.path.dirname(app.path) if app.path else None
    return filedialog.askopenfilename(parent=app.root, title=title, filetypes=filetypes(),
                                      initialdir=folder)


def compare_files(app):
    has_editor = bool(app.path) or bool(app.text.get("1.0", "end-1c"))
    use_editor = False
    if has_editor:
        name = Path(app.path).name if app.path else tr("Neuer Text")
        answer = messagebox.askyesnocancel(
            tr("Dateien vergleichen"),
            tr("„{name}“ (Inhalt im Editor) mit einer anderen Datei vergleichen?\n\n"
               "Ja = Editor-Inhalt mit einer Datei vergleichen\n"
               "Nein = zwei beliebige Dateien auswählen", name=name), parent=app.root)
        if answer is None:
            return None
        use_editor = answer
    try:
        if use_editor:
            other = _ask_file(app, tr("Vergleichen mit …"))
            if not other:
                return None
            left, right = source_from_editor(app), source_from_file(other)
        else:
            first = _ask_file(app, tr("Erste Datei (links bzw. oben)"))
            if not first:
                return None
            second = _ask_file(app, tr("Zweite Datei (rechts bzw. unten)"))
            if not second:
                return None
            left, right = source_from_file(first), source_from_file(second)
    except OSError as e:
        messagebox.showerror(tr("Dateien vergleichen"),
                             tr("Datei konnte nicht gelesen werden:\n{err}", err=e),
                             parent=app.root)
        return None
    from .diff_window import DiffWindow
    return DiffWindow(app, left, right)
