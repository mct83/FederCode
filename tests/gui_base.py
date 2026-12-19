# -*- coding: utf-8 -*-
"""
gui_base.py – gemeinsame Grundlage der GUI-Tests (echtes Tk-Fenster).

Laufen unter Windows direkt, unter Linux mit Bildschirm oder headless mit:
    xvfb-run -a python -m unittest discover -s tests -t .
Ohne Bildschirm/tkinter werden sie übersprungen. Dialoge werden per mock ersetzt.
Schnittstelle: GuiTestCase (setUp/tearDown, pump, press, write, content), big_html(), EXAMPLES
"""
import gc
import os
import tempfile
import time
import unittest
from unittest import mock

try:
    import tkinter as tk
    _root_probe = tk.Tk()
    _root_probe.destroy()
    HAVE_TK = True
except Exception:  # kein tkinter oder kein Bildschirm
    HAVE_TK = False

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(os.path.dirname(HERE), "Beispiele")


def big_html(lines=25_000):
    rows = ["<!DOCTYPE html>", "<html>", "<body>"]
    for i in range(lines):
        rows.append(f'  <div class="zeile" id="z{i}"><span>Zeile {i}</span> '
                    f'<a href="https://example.com/{i}">Link</a> Text mit Umlauten äöü</div>')
    rows += ["</body>", "</html>"]
    return "\n".join(rows)


@unittest.skipUnless(HAVE_TK, "kein tkinter/Bildschirm verfügbar")
class GuiTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {"APPDATA": self.tmp.name, "XDG_CONFIG_HOME": self.tmp.name, "FEDERCODE_CONFIG_DIR": self.tmp.name})
        self.env.start()
        from federcode_app.app import FederCodeApp
        self.root = tk.Tk()
        self.app = FederCodeApp(self.root)
        self.text = self.app.text
        self.pump()

    def tearDown(self):
        self.app.dirty = False
        self.app.cancel_pending()
        self.root.destroy()
        gc.collect()   # Tk-Objekte im Hauptthread aufräumen (siehe test_gui_diff.TestPreview)
        self.env.stop()
        self.tmp.cleanup()

    def pump(self, ms=0):
        """Ereignisse abarbeiten, inkl. der verzögerten Aktualisierungen."""
        end = time.time() + ms / 1000
        while True:
            self.root.update()
            if time.time() >= end:
                break
            time.sleep(0.01)

    def press(self, widget, sequence, **kw):
        """Tastendruck simulieren – robust gegen fehlenden Fenster-Fokus.

        event_generate() für Tasten wird von Tk an das Widget mit dem Tastaturfokus
        umgeleitet; hat die Anwendung keinen Fokus (z. B. weil unter Windows ein
        anderes Fenster, etwa die Konsole des Builds, im Vordergrund ist), geht der
        Tastendruck stillschweigend verloren. Darum wird der Fokus erst erzwungen
        und geprüft; gelingt das nicht, schlägt der Test mit klarer Meldung fehl."""
        top = widget.winfo_toplevel()
        for _ in range(25):
            top.lift()
            top.focus_force()
            widget.focus_set()
            self.pump(20)
            if widget.focus_get() is widget:
                widget.event_generate(sequence, **kw)
                self.pump(20)
                return
        self.fail(f"Fenster bekommt keinen Tastaturfokus – {sequence} nicht sendbar "
                  "(anderes Programm im Vordergrund?)")

    def write(self, name, data: bytes):
        path = os.path.join(self.tmp.name, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def content(self):
        return self.text.get("1.0", "end-1c")
