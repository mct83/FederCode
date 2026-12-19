# -*- coding: utf-8 -*-
"""
Bildschirmfotos für 2.3.0: Statusleiste mit „ABC“ und „Diktat“, rote Unterstreichung,
Rechtsklick-Vorschläge, Sprachmenü, Einstellungen, „Hört zu …“. Ohne Windows wird die
eingebaute Mini-Wortliste benutzt (FEDERCODE_SPELL_FAKE=1). Nur Linux mit Xvfb (und Pillow):
    xvfb-run -a -s "-screen 0 1280x800x24" python tests/tools/make_screenshots_2_3.py
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["FEDERCODE_SPELL_FAKE"] = "1"

from PIL import ImageGrab  # noqa: E402

from federcode_app.app import FederCodeApp  # noqa: E402

import tkinter as tk  # noqa: E402

OUT = os.path.join(ROOT, "screenshots")
SAMPLE = '''# Hallo Welt: das ist ein Tesst mit Fehlr im Kommentar
def check(userName):
    text = "Ein Beispiel mit Wlt und https://example.com"
    return text   # hier kein Fehler: return, userName
'''


def grab(root, name, bbox=None, pause=400):
    root.update()
    root.after(pause)
    root.update()
    if bbox is None:
        x, y = root.winfo_rootx(), root.winfo_rooty()
        bbox = (x, y, x + root.winfo_width(), y + root.winfo_height())
    ImageGrab.grab(bbox=bbox, xdisplay=os.environ["DISPLAY"]).save(os.path.join(OUT, name))
    print("gespeichert:", name)


def main():
    root = tk.Tk()
    root.geometry("1100x430+0+0")
    app = FederCodeApp(root)
    root.geometry("1100x430+0+0")
    app.settings.update(theme="dark", active_line_border=True, spell_lang="de-DE+en-US")
    app.apply_all_settings()
    app.manual_lang = "python"
    app.update_language()
    app.text.insert("1.0", SAMPLE)
    app.toggle_spell()
    for _ in range(10):
        root.update()
        root.after(80)
    app.text.mark_set("insert", "1.0")
    app.on_cursor_moved()
    grab(root, "federcode2.3_rechtschreibung_dunkel.png")
    sb = app.statusbar
    grab(root, "federcode2.3_statusleiste.png",
         (sb.winfo_rootx(), sb.winfo_rooty(), sb.winfo_rootx() + 720,
          sb.winfo_rooty() + sb.winfo_height()))

    # Rechtsklick-Menü auf „Tesst“
    x, y, _w, h = app.text.bbox("1.27")
    menu = tk.Menu(root, tearoff=0)
    app.add_spell_menu_items(menu, "1.27")
    menu.add_command(label="Ausschneiden")
    menu.add_command(label="Kopieren")
    menu.add_command(label="Einfügen")
    rx, ry = app.text.winfo_rootx() + x, app.text.winfo_rooty() + y + h
    menu.post(rx, ry)
    grab(root, "federcode2.3_vorschlaege_rechtsklick.png",
         (0, 0, root.winfo_width(), root.winfo_rooty() + root.winfo_height()))
    menu.unpost()

    # Sprachmenü (Rechtsklick auf „ABC“)
    lx, ly = sb.lbl_spell.winfo_rootx(), sb.lbl_spell.winfo_rooty()
    app.spell_menu.post(lx, ly - 80)
    grab(root, "federcode2.3_sprachmenue.png",
         (0, root.winfo_rooty() + 200, 700, root.winfo_rooty() + root.winfo_height()))
    app.spell_menu.unpost()

    # Diktat (klassisch) läuft: Statusleiste „● Hört zu …“ (Skript statt Mikrofon)
    app._start_sapi([sys.executable, "-c",
                     "import time; print('READY', flush=True); time.sleep(20)"])
    for _ in range(25):
        root.update()
        root.after(80)
    grab(root, "federcode2.3_diktat_hoert_zu.png",
         (sb.winfo_rootx(), sb.winfo_rooty(), sb.winfo_rootx() + 1100,
          sb.winfo_rooty() + sb.winfo_height()))
    app.stop_dictation()

    # Einstellungen
    app.open_settings()
    root.update()
    dlg = [w for w in root.winfo_children() if isinstance(w, tk.Toplevel)][-1]
    dlg.geometry("+40+20")
    grab(dlg, "federcode2.3_einstellungen.png", pause=600)
    dlg.destroy()
    app.dirty = False
    app.cancel_pending()
    root.destroy()


if __name__ == "__main__":
    main()
