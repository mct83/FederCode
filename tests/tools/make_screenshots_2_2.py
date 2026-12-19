# -*- coding: utf-8 -*-
"""
Bildschirmfotos für 2.2.0: Dark Mode mit sichtbarem Zeilenrahmen, Hilfe-Fenster,
Änderungsprotokoll, englische Oberfläche. Nur Linux mit Xvfb (und Pillow):
    xvfb-run -a -s "-screen 0 1280x800x24" python tests/tools/make_screenshots_2_2.py
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ["APPDATA"] = tempfile.mkdtemp()

from PIL import ImageGrab  # noqa: E402

from federcode_app.app import FederCodeApp  # noqa: E402
from federcode_app.i18n import set_language  # noqa: E402

import tkinter as tk  # noqa: E402

OUT = os.path.join(ROOT, "screenshots")
SAMPLE = '''def begruessung(name):
    """Gibt eine Begrüßung zurück."""
    if not name:
        return "Hallo, Welt!"
    return f"Hallo, {name}!"


for i in range(3):
    print(begruessung("Basti"), i)   # Kommentar
'''


def grab(widget, name, pause=500):
    widget.update()
    widget.after(pause)
    widget.update()
    x, y, w, h = widget.winfo_rootx(), widget.winfo_rooty(), widget.winfo_width(), widget.winfo_height()
    ImageGrab.grab(bbox=(x, y, x + w, y + h), xdisplay=os.environ["DISPLAY"]).save(
        os.path.join(OUT, name))
    print("gespeichert:", name)


def main():
    root = tk.Tk()
    root.geometry("1200x620+0+0")
    app = FederCodeApp(root)
    root.geometry("1200x620+0+0")
    app.settings.update(theme="dark", active_line_border=True, language="de")
    app.apply_all_settings()
    app.text.insert("1.0", SAMPLE)
    app.text.mark_set("insert", "4.8")
    app.on_cursor_moved()
    root.update()
    grab(root, "federcode2.2_dunkel_NACHHER.png")

    app.show_help()
    win = app._aux_windows[-1]
    win.geometry("980x620+30+30")
    win.var_q.set("Kodierung")
    grab(win, "federcode2.2_hilfe_fenster.png")
    win.close()

    app.show_changelog()
    win = app._aux_windows[-1]
    win.geometry("980x620+30+30")
    grab(win, "federcode2.2_aenderungsprotokoll.png")
    win.close()

    app.settings["language"] = "en"
    app.apply_all_settings()
    app.findbar.show(replace=True)
    app.findbar.var_find.set("Hallo")
    root.geometry("1250x620+0+0")
    root.update()
    grab(root, "federcode2.2_englisch_hauptfenster.png")
    app.show_help()
    win = app._aux_windows[-1]
    win.geometry("980x620+30+30")
    grab(win, "federcode2.2_englisch_hilfe.png")
    win.close()
    app.dirty = False
    root.destroy()
    set_language("de")


if __name__ == "__main__":
    main()
