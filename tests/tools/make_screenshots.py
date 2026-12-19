# -*- coding: utf-8 -*-
"""
Bildschirmfotos von FederCode (hell + dunkel, Dateivergleich in beiden Layouts)
für die Doku erzeugen.
Nur unter Linux mit Xvfb gedacht:
    xvfb-run -a -s "-screen 0 1280x800x24" python tests/tools/make_screenshots.py
Braucht Pillow (nur dieses Hilfsskript, nicht der Editor).
"""
import os
import sys
import tempfile
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ["APPDATA"] = tempfile.mkdtemp()

from PIL import ImageGrab  # noqa: E402

from federcode_app import diff_open  # noqa: E402
from federcode_app.app import FederCodeApp  # noqa: E402
from federcode_app.diff_window import DiffWindow  # noqa: E402
from tests.gui_base import big_html  # noqa: E402

OUT = os.path.join(ROOT, "screenshots")


def shot(root, name):
    root.update()
    root.after(400)
    root.update()
    x, y = root.winfo_rootx(), root.winfo_rooty()
    w, h = root.winfo_width(), root.winfo_height()
    ImageGrab.grab(bbox=(x, y - 0, x + w, y + h), xdisplay=os.environ["DISPLAY"]).save(
        os.path.join(OUT, name))
    print("gespeichert:", name)


DIFF_A = """# Werkstatt-Einstellungen
[allgemein]
name = ASE Auto Service Erkner
öffnungszeit = 7:30 - 17:00
sprache = de

[reifenlager]
plätze = 240
erinnerung_tage = 14
export = csv

[drucker]
modell = Brother HL-L2350
papier = A4
"""

DIFF_B = """# Werkstatt-Einstellungen
[allgemein]
name = ASE Auto Service Erkner GmbH
öffnungszeit = 7:00 - 17:30
sprache = de

[reifenlager]
plätze = 260
export = csv
backup = täglich

[drucker]
modell = Brother HL-L2350
papier = A4
"""


def diff_shots():
    folder = os.environ["APPDATA"]
    pa, pb = os.path.join(folder, "werkstatt_alt.ini"), os.path.join(folder, "werkstatt_neu.ini")
    for path, text in ((pa, DIFF_A), (pb, DIFF_B)):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    root = tk.Tk()
    root.geometry("300x200+0+0")
    app = FederCodeApp(root)
    app.settings["theme"] = "dark"
    app.apply_all_settings(save=False)
    for layout in ("side", "stacked"):
        app.settings["diff_layout"] = layout
        win = DiffWindow(app, diff_open.source_from_file(pa), diff_open.source_from_file(pb))
        win.geometry("1100x620+0+0")
        root.update()
        win.set_layout(layout, save=False)
        win.goto_next()
        win.goto_next()
        name = "nebeneinander" if layout == "side" else "untereinander"
        shot(win, f"federcode2.1_vergleich_{name}.png")
        win.destroy()
    app.dirty = False
    app.cancel_pending()
    root.destroy()


def main():
    os.makedirs(OUT, exist_ok=True)
    big = os.path.join(os.environ["APPDATA"], "gross.html")
    with open(big, "w", encoding="utf-8") as f:
        f.write(big_html())
    for theme in ("dark", "light"):
        root = tk.Tk()
        root.geometry("1100x680+0+0")
        app = FederCodeApp(root)
        app.settings["theme"] = theme
        app.settings["wrap"] = False
        app.apply_all_settings(save=False)
        app.open_path(big, ask=False)
        app.text.yview_moveto(0.5)
        line = int(app.text.index("@0,0").split(".")[0]) + 5
        app.text.mark_set("insert", f"{line}.3")
        app.on_cursor_moved()
        app.findbar.show(replace=True)
        app.findbar.var_find.set("Zeile")
        app.findbar.var_word.set(True)
        app.findbar.schedule_mark(0)
        root.after(500)
        shot(root, f"federcode2_{theme}_grosse_html_50prozent.png")
        app.findbar.hide()
        app.open_path(os.path.join(ROOT, "federcode_app", "brackets.py"), ask=False)
        app.text.mark_set("insert", "70.0")
        app.text.see("60.0")
        app.text.mark_set("insert", app.text.search("(text[p]", "56.0"))  # Klammerpaar zeigen
        app.on_cursor_moved()
        shot(root, f"federcode2_{theme}_python.png")
        app.dirty = False
        app.cancel_pending()
        root.destroy()
    diff_shots()


if __name__ == "__main__":
    main()
