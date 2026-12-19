# -*- coding: utf-8 -*-
"""
completion_popup.py – Das kleine Vorschlags-Fenster unter dem Cursor (2.4.0).

Zweck:     Zeigt Vorschläge als randloses Fenster (Listbox) unter dem Cursor.
           Navigation und Übernahme steuert completion_actions.py über Tasten am
           Textfeld – das Fenster nimmt dem Textfeld deshalb nie den Tastatur-Fokus.
Schnittstelle:
    CompletionPopup(root, on_accept)   on_accept(index) bei Klick/Doppelklick
    .show(x, y, width, height, items)  items: Liste von (einfüge_text, art, anzeige)
    .hide() / .is_open() / .move(delta) / .selected_index() / .reposition(x, y)
    .apply_theme(colors, font)         Farben je Vorschlags-Art aus dem Theme
    .set_font(font)                    Schrift nach Zoom/Einstellung anpassen
Benutzt von: completion_actions.py.
"""
import tkinter as tk

MAX_VISIBLE = 8      # höchstens so viele Zeilen sichtbar (Pfeiltasten blättern)


class CompletionPopup(tk.Toplevel):
    def __init__(self, root, on_accept=None):
        super().__init__(root)
        self.on_accept = on_accept or (lambda index: None)
        self.withdraw()
        self.overrideredirect(True)
        self._items = ()
        self._sel = 0
        self._open = False
        self._kind_colors = {}
        self._default_fg = "#000000"
        self.listbox = tk.Listbox(self, borderwidth=0, highlightthickness=1,
                                  activestyle="none", exportselection=False,
                                  selectmode="browse")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<Button-1>", self._clicked)

    def apply_theme(self, colors, font):
        """Fenster- und Zeilenfarben für das aktuelle Theme (ruft app.apply_theme)."""
        self._kind_colors = {
            "kw": colors["syn_keyword"], "builtin": colors["syn_builtin"],
            "snippet": colors["syn_tag"], "doc": colors["syn_var"],
            "jsonkey": colors["syn_key"],
        }
        self._default_fg = colors["panel_fg"]
        self.configure(bg=colors["border"])
        self.listbox.configure(bg=colors["panel_bg"], fg=colors["panel_fg"], font=font,
                               selectbackground=colors["select_bg"],
                               selectforeground=colors["select_fg"],
                               highlightbackground=colors["border"],
                               highlightcolor=colors["border"])
        self._paint()

    def set_font(self, font):
        """Listbox-Schrift nach Zoom oder Schriftänderung nachführen."""
        self.listbox.configure(font=font)

    def _paint(self):
        """Jede Zeile in der Farbe ihrer Vorschlags-Art färben."""
        for index, (_einfuege, art, _anzeige) in enumerate(self._items):
            self.listbox.itemconfig(index, foreground=self._kind_colors.get(art, self._default_fg))

    def show(self, x, y, width, height, items):
        """Fenster an Bildschirmposition (x, y) mit den Vorschlägen zeigen."""
        self._items = tuple(items)
        self._sel = 0
        self.listbox.delete(0, "end")
        for _einfuege, _art, anzeige in self._items:
            self.listbox.insert("end", anzeige)
        self._paint()
        self.listbox.selection_set(0)
        self.listbox.activate(0)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self._open = True
        self.deiconify()

    def hide(self):
        self._open = False
        self.withdraw()

    def is_open(self):
        return self._open

    def move(self, delta):
        """Auswahl eine Zeile hoch/runter (an den Enden bleibt sie stehen)."""
        count = len(self._items)
        if not count:
            return
        self._sel = min(max(self._sel + delta, 0), count - 1)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(self._sel)
        self.listbox.activate(self._sel)
        self.listbox.see(self._sel)

    def selected_index(self):
        return self._sel

    def reposition(self, x, y):
        """Fenster versetzen (nach Scrollen/Zoomen) – Größe bleibt."""
        self.geometry(f"{self.winfo_width()}x{self.winfo_height()}+{x}+{y}")

    def _clicked(self, event):
        """Klick in eine Zeile: markieren und sofort übernehmen."""
        index = self.listbox.nearest(event.y)
        if 0 <= index < len(self._items):
            self._sel = index
            self.on_accept(index)