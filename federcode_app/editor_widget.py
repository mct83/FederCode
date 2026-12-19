# -*- coding: utf-8 -*-
"""
editor_widget.py – das eigentliche Eingabefeld: Text + Zeilennummern + Scrollbalken.

Warum neu (gegenüber 1.4.1): Früher lag das Text-Widget in einer Canvas und
wurde auf die VOLLE Dokumenthöhe aufgezogen (20.000 Zeilen ≈ 340.000 Pixel).
Fenster dürfen unter Windows/X11 aber höchstens ca. 32.767 Pixel hoch sein –
darüber zeichnet Tk Teile nicht mehr („Text fehlt beim Scrollen und kommt
wieder“). Jetzt scrollt das Text-Widget selbst (yscrollcommand) und die
Zeilennummern werden nur für die SICHTBAREN Zeilen gezeichnet (dlineinfo).

Schnittstelle:
    CodeEditor(master, on_change, on_view, on_zoom)
        .text                    – das tk.Text (für Tags, Indizes, Bindungen)
        .astral_units            – 1 oder 2 (Emoji-Zählweise von Tk, siehe textindex.py)
        .apply_theme(farben) / .set_font(font) / .set_wrap(bool)
        .set_tab_width(n) / .show_line_numbers(bool)
        .redraw_gutter()         – Zeilennummern neu zeichnen (läuft automatisch)
        with editor.undo_block(): …  – mehrere Änderungen = EIN Rückgängig-Schritt
    Rückrufe: on_change() nach jeder Textänderung (insert/delete/replace),
              on_view() nach jedem Scrollen/Größenändern,
              on_zoom(+1/-1) bei Strg+Mausrad.
Benutzt von: app.py
"""

import sys
import tkinter as tk
from contextlib import contextmanager

from .platform_keys import key_seq


class CodeEditor(tk.Frame):
    def __init__(self, master, on_change=None, on_view=None, on_zoom=None):
        super().__init__(master, bd=0, highlightthickness=0)
        self.on_change = on_change or (lambda: None)
        self.on_view = on_view or (lambda: None)
        self.on_zoom = on_zoom or (lambda step: None)
        self._numbers = True
        self._gutter_job = None
        self._colors = {}
        self._font = None
        self._bookmark_provider = None
        self._fold_provider = None
        self._fold_click_handler = None

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.gutter = tk.Canvas(self, width=40, highlightthickness=0, bd=0)
        self.text = tk.Text(self, undo=True, maxundo=-1, wrap="char", borderwidth=0,
                            highlightthickness=0, padx=8, pady=4)
        self.vbar = tk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.hbar = tk.Scrollbar(self, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=self._on_yscroll, xscrollcommand=self.hbar.set)
        self.gutter.grid(row=0, column=0, sticky="ns")
        self.text.grid(row=0, column=1, sticky="nsew")
        self.vbar.grid(row=0, column=2, sticky="ns")
        self.hbar.grid(row=1, column=1, sticky="ew")

        self.astral_units = self._probe_astral()
        self._install_proxy()
        self.text.bind("<Configure>", lambda e: self._view_changed(), add="+")
        self.gutter.bind("<Button-1>", self._on_gutter_click)
        for seq, step in (("<Control-MouseWheel>", 0), ("<Control-Button-4>", 1),
                          ("<Control-Button-5>", -1)):
            self.text.bind(key_seq(seq), lambda e, s=step: self._zoom(e, s))  # Mac: ⌘+Mausrad

    # ------------------------------------------------------------ Technik
    def _probe_astral(self) -> int:
        """Zählt Tk ein Emoji als 1 oder 2 Zeichen? (Tk 8.6: 2, Tk 9: 1)"""
        self.text.insert("1.0", "\U0001F600")
        units = int(self.text.index("1.end").split(".")[1])
        self.text.delete("1.0", "end")
        self.text.edit_reset()
        self.text.edit_modified(False)   # Test-Eingabe zählt nicht als Änderung (Fehler in 2.0.0)
        return 2 if units == 2 else 1

    def _install_proxy(self):
        """Fängt insert/delete/replace des Text-Widgets ab und meldet Änderungen.

        Der Vermittler ist ein kleines TCL-Programm (kein Python-Befehl!). Grund (Fehler bis
        2.2.0, Absturz bei Strg+V unter Windows): Tks Einfügen macht
        `catch {$w delete sel.first sel.last}` – ohne Auswahl ist der Fehler dort gewollt und
        wird von catch geschluckt. Ein als Python-Funktion eingehängter Befehl hat den Fehler
        aber zusätzlich als Python-Ausnahme gemerkt und aus mainloop() geworfen – die EXE
        (ohne Konsole) beendete sich. Das TCL-Programm gibt Ergebnis, Fehler und Fehlercode
        unverändert weiter; Python wird nur nach ERFOLGREICHEN Änderungen benachrichtigt."""
        self._orig = self.text._w + "_orig"
        self._notify_name = self.text._w + "_notify"
        self.tk.call("rename", self.text._w, self._orig)
        self.tk.createcommand(self._notify_name, self._notify)
        self.tk.eval("""
            if {[info procs ::federcode_proxy] eq ""} {
                proc ::federcode_proxy {orig notify args} {
                    set rc [catch {$orig {*}$args} result options]
                    if {$rc == 0 && [lindex $args 0] in {insert delete replace}} {
                        catch {$notify}
                    }
                    return -options $options $result
                }
            }""")
        self.tk.call("interp", "alias", "", self.text._w, "", "::federcode_proxy",
                     self._orig, self._notify_name)

    def _notify(self):
        """Nach erfolgreichem insert/delete/replace. Fehler hier dürfen den Text nicht
        blockieren und nicht aus mainloop() fliegen: an den Fehlerbehandler melden."""
        try:
            self.on_change()
            self.schedule_gutter()
        except Exception:
            self._root().report_callback_exception(*sys.exc_info())

    def destroy(self):
        for name in (self.text._w, self._notify_name):
            try:
                self.tk.deletecommand(name)
            except tk.TclError:
                pass
        super().destroy()

    def _on_yscroll(self, first, last):
        self.vbar.set(first, last)
        self._view_changed()

    def _view_changed(self):
        self.schedule_gutter()
        self.on_view()

    def _zoom(self, event, step):
        if step == 0:
            step = 1 if event.delta > 0 else -1
        self.on_zoom(step)
        return "break"

    def _on_gutter_click(self, event):
        """Klick auf Pfeil faltet Block; Klick auf Zeilennummer markiert die ganze Zeile."""
        idx = self.text.index(f"@0,{event.y}")
        line = int(idx.split(".")[0])
        if self._fold_click_handler is not None:
            width = int(self.gutter.cget("width"))
            if event.x >= width - 20 and self._fold_click_handler(line):
                return "break"
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", f"{line}.0", f"{line}.0+1l")
        self.text.mark_set("insert", f"{line}.0+1l")
        self.text.focus_set()

    @contextmanager
    def undo_block(self):
        """Alles innerhalb des with-Blocks wird mit Strg+Z auf einmal zurückgenommen.
        (Tk setzt sonst bei jedem Wechsel Löschen/Einfügen eine eigene Undo-Grenze.)"""
        self.text.configure(autoseparators=False)
        self.text.edit_separator()
        try:
            yield
        finally:
            self.text.edit_separator()
            self.text.configure(autoseparators=True)

    # ------------------------------------------------------- Einstellungen
    def apply_theme(self, c: dict):
        self._colors = c
        self.configure(bg=c["bg"])
        self.text.configure(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                            selectbackground=c["select_bg"], selectforeground=c["select_fg"],
                            inactiveselectbackground=c["select_bg"])
        self.gutter.configure(bg=c["gutter_bg"])
        for bar in (self.vbar, self.hbar):
            bar.configure(troughcolor=c["bg"], background=c["border"],
                          activebackground=c["gutter_fg"], borderwidth=0,
                          highlightthickness=0, relief="flat")
        self.schedule_gutter()

    def set_font(self, font):
        self._font = font
        self.text.configure(font=font)
        self._update_gutter_width(force=True)
        self.schedule_gutter()

    def set_wrap(self, wrap: bool):
        self.text.configure(wrap="char" if wrap else "none")
        if wrap:
            self.hbar.grid_remove()
        else:
            self.hbar.grid()
        self.schedule_gutter()

    def set_tab_width(self, width: int):
        width = max(1, int(width))
        if self._font is not None:
            px = self._font.measure(" " * width)
            self.text.configure(tabs=(px,), tabstyle="wordprocessor")

    def set_bookmark_provider(self, provider):
        """Registriert eine Funktion () -> Menge von Lesezeichen-Zeilen."""
        self._bookmark_provider = provider
        self.schedule_gutter()

    def set_fold_provider(self, provider, click_handler=None):
        """Registriert Pfeil-Provider () -> {zeile: gefaltet} & Klick-Handler (zeile) -> bool."""
        self._fold_provider = provider
        self._fold_click_handler = click_handler
        self._update_gutter_width(force=True)
        self.schedule_gutter()

    def show_line_numbers(self, show: bool):
        self._numbers = show
        if show:
            self.gutter.grid()
        else:
            self.gutter.grid_remove()
        self.schedule_gutter()

    # -------------------------------------------------------- Zeilennummern
    def schedule_gutter(self):
        if self._gutter_job is None:
            self._gutter_job = self.after_idle(self.redraw_gutter)

    def _update_gutter_width(self, force=False):
        if self._font is None:
            return
        digits = max(3, len(self.text.index("end-1c").split(".")[0]))
        if force or digits != getattr(self, "_digits", 0):
            self._digits = digits
            extra = 36 if self._fold_provider else 24
            self.gutter.configure(width=self._font.measure("0" * digits) + extra)

    def redraw_gutter(self):
        """Nur sichtbare Zeilen: von der obersten bis zur untersten Bildschirmzeile."""
        self._gutter_job = None
        g = self.gutter
        g.delete("all")
        if not self._numbers or not self._colors:
            return
        self._update_gutter_width()
        c = self._colors
        width = int(g.cget("width"))
        height = self.text.winfo_height()
        current = int(self.text.index("insert").split(".")[0])
        last = int(self.text.index("end-1c").split(".")[0])
        bookmarks = set(self._bookmark_provider()) if self._bookmark_provider else set()
        folds = self._fold_provider() if self._fold_provider else {}
        num_x = width - 18 if folds else width - 8
        line = int(self.text.index("@0,0").split(".")[0])
        first = True
        while line <= last:
            info = self.text.dlineinfo(f"{line}.0")
            if info is None:
                if first:  # Zeilenanfang liegt oberhalb (umgebrochene Zeile)
                    first, line = False, line + 1
                    continue
                if any(t.startswith("fc_fold_") for t in self.text.tag_names(f"{line}.0")):
                    line += 1
                    continue
                break
            first = False
            if info[1] > height:
                break
            color = c["gutter_fg_active"] if line == current else c["gutter_fg"]
            if line in bookmarks:
                g.create_text(4, info[1], anchor="nw", text="●",
                              fill=c.get("bookmark_fg", c["active_border"]), font=self._font)
            g.create_text(num_x, info[1], anchor="ne", text=str(line),
                          fill=color, font=self._font)
            if line in folds:
                arrow = "▸" if folds[line] else "▾"
                aclr = c.get("active_border", c["gutter_fg_active"]) if folds[line] else c["gutter_fg_active"]
                g.create_text(width - 4, info[1], anchor="ne", text=arrow, fill=aclr, font=self._font)
            line += 1
        g.create_line(width - 1, 0, width - 1, max(height, 1), fill=c["gutter_line"])
