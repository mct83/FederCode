# -*- coding: utf-8 -*-
"""
line_frame.py – farbiger Rahmen um die aktive Zeile („Rahmen“ in der Statusleiste).

Warum nicht als Text-Tag? Ein Tk-Tag kann zwar „relief=solid“, aber die Rahmenfarbe
lässt sich nicht einstellen: Tk nimmt dafür einen Ton, der aus der Hintergrundfarbe
abgeleitet ist – im Dark Mode praktisch schwarz auf dunkelgrau, also unsichtbar
(Fehler bis 2.1.1). Darum zeichnet dieses Modul den Rahmen selbst aus vier 1-Pixel-Linien
(kleine Frames, die über das Textfeld gelegt werden) in der Themenfarbe „active_border“.

Schnittstelle:
    LineFrame(text)
        .configure(color, enabled)   Farbe und An/Aus
        .update()                    Lage neu berechnen (aufrufen nach Cursor-Bewegung,
                                     Scrollen, Größenänderung, Textänderung)
        .visible                     True, wenn der Rahmen gerade angezeigt wird
        .box                         (x, y0, x1, y1) des Rahmens oder None
Umgebrochene Zeilen: der Rahmen umschließt alle Bildschirmzeilen der logischen Zeile.
Ist der Anfang/das Ende der Zeile weggescrollt, fehlt die obere/untere Kante.
Benutzt von: app.py, view_updates.py
"""

import tkinter as tk


class LineFrame:
    def __init__(self, text: tk.Text):
        self.text = text
        self.color = "#1b8ad4"
        self.enabled = False
        self.box = None
        self._edges = {name: tk.Frame(text, bd=0, highlightthickness=0, bg=self.color)
                       for name in ("top", "bottom", "left", "right")}

    @property
    def visible(self) -> bool:
        return self.box is not None

    def configure(self, color: str, enabled: bool):
        self.color, self.enabled = color, bool(enabled)
        for frame in self._edges.values():
            frame.configure(bg=color)
        self.update()

    def hide(self):
        self.box = None
        for frame in self._edges.values():
            frame.place_forget()

    def _inset(self):
        """(links, oben): Rand + Innenabstand des Textfelds in Pixeln."""
        t = self.text
        edge = int(t.cget("borderwidth")) + int(t.cget("highlightthickness"))
        return edge + int(t.tk.call("winfo", "pixels", t, t.cget("padx"))), \
            edge + int(t.tk.call("winfo", "pixels", t, t.cget("pady")))

    def _line_span(self):
        """(y_oben, y_unten, oben_sichtbar, unten_sichtbar) der Cursorzeile oder None."""
        t = self.text
        line = t.index("insert").split(".")[0]
        first = t.dlineinfo(f"{line}.0")
        last = t.dlineinfo(f"{line}.end")
        if first is None and last is None:
            return None if t.dlineinfo("insert") is None else (0, t.winfo_height(), False, False)
        y0 = first[1] if first else 0
        y1 = last[1] + last[3] if last else t.winfo_height()
        return y0, y1, first is not None, last is not None

    def update(self):
        if not self.enabled:
            self.hide()
            return
        span = self._line_span()
        width = self.text.winfo_width()
        if span is None or width < 4:
            self.hide()
            return
        y0, y1, top_ok, bottom_ok = span
        height = max(y1 - y0, 2)
        self.box = (0, y0, width, y1)
        # place() zählt von INNEN (hinter Rand und padx/pady des Textfelds), dlineinfo()
        # von der Fenster-Ecke: den Innenabstand abziehen (sonst sitzt der Rahmen versetzt).
        ox, oy = self._inset()
        e = self._edges
        e["left"].place(x=-ox, y=y0 - oy, width=1, height=height)
        e["right"].place(x=width - 1 - ox, y=y0 - oy, width=1, height=height)
        for name, ok, y in (("top", top_ok, y0), ("bottom", bottom_ok, y1 - 1)):
            if ok:
                e[name].place(x=-ox, y=y - oy, width=width, height=1)
            else:
                e[name].place_forget()
        for frame in e.values():
            frame.lift()
