# -*- coding: utf-8 -*-
"""
diff_window.py – Fenster „Dateien vergleichen“ (nur Anzeige, nicht bearbeitbar).

Aufbau: Werkzeugleiste (◀ / ▶ Unterschied, Layout umschalten, Ignorieren-Optionen,
Aktualisieren, Anzahl) und zwei Textfelder in einem PanedWindow – nebeneinander
(„side“) oder untereinander („stacked“). Die letzte Wahl steht in den Einstellungen.
Beide Seiten haben gleich viele Zeilen (Lücken = graue Leerzeilen) und scrollen
gemeinsam. Grün = hinzugefügt, Rot = entfernt, Gelb = geändert; innerhalb
geänderter Zeilen sind die abweichenden Wörter/Zeichen kräftiger markiert.
Die Rechenarbeit macht diff_logic.py.

Tasten: F7 / Umschalt+F7 nächster/vorheriger Unterschied, F5 aktualisieren,
        Strg+L (Mac: ⌘L) Layout umschalten, Esc schließen.
Schnittstelle:
    DiffWindow(app, links: DiffSource, rechts: DiffSource)
        .result (DiffResult), .current (Index des markierten Unterschieds oder None)
        .goto_next(), .goto_prev(), .toggle_layout(), .set_layout("side"|"stacked"),
        .refresh(neu_laden=True), .texts (die zwei tk.Text), .paned
Erwartet in app: root, c (Farben), settings, editor_font, editor.astral_units.
"""

import tkinter as tk

from .diff_logic import DiffOptions, compute_diff, next_hunk, summary
from .i18n import N_, tr
from .platform_keys import accel, key_seq
from .settings import save_settings

LAYOUT_TEXT = {"side": N_("Untereinander anzeigen"), "stacked": N_("Nebeneinander anzeigen")}
BATCH = 400


class DiffWindow(tk.Toplevel):
    def __init__(self, app, left, right):
        super().__init__(app.root)
        self.app, self.sources = app, (left, right)
        self.result, self.current = None, None
        c, s = app.c, app.settings
        self.title(tr("Vergleich: {a} ↔ {b}", a=left.label, b=right.label))
        self.geometry("1100x650")
        self.configure(bg=c["bg"])
        layout = s["diff_layout"] if s["diff_layout"] in LAYOUT_TEXT else "side"
        self.var_ws = tk.BooleanVar(value=s["diff_ignore_ws"])
        self.var_case = tk.BooleanVar(value=s["diff_ignore_case"])
        self._build_toolbar(c)
        self.paned = tk.PanedWindow(self, orient="horizontal", sashwidth=6, bd=0,
                                    bg=c["border"], sashrelief="flat")
        self.paned.pack(fill="both", expand=True)
        self.headers, self.texts = [], []
        for idx in (0, 1):
            self._build_pane(idx, c)
        self.set_layout(layout, save=False)
        for seq, func in (("<F7>", self.goto_next), ("<Shift-F7>", self.goto_prev),
                          ("<F5>", self.refresh), (key_seq("<Control-l>"), self.toggle_layout),
                          ("<Escape>", lambda: self.destroy())):
            self.bind(seq, lambda e, f=func: (f(), "break")[1])
        self.refresh(reload=False)
        self.focus_force()   # F7/F5/Strg+L gelten sofort, auch wenn ein anderes Fenster aktiv war

    # ---------------------------------------------------------- Aufbau
    def _build_toolbar(self, c):
        bar = tk.Frame(self, bg=c["panel_bg"], padx=6, pady=4)
        bar.pack(side="top", fill="x")
        style = {"bg": c["panel_bg"], "fg": c["panel_fg"], "activebackground": c["panel_bg"],
                 "selectcolor": c["panel_bg"]}
        tk.Button(bar, text=tr("◀ Vorheriger"), command=self.goto_prev).pack(side="left")
        tk.Button(bar, text=tr("Nächster ▶"), command=self.goto_next).pack(side="left", padx=(4, 10))
        self.btn_layout = tk.Button(bar, command=self.toggle_layout)
        self.btn_layout.pack(side="left")
        for text, var in ((tr("Leerzeichen ignorieren"), self.var_ws),
                          (tr("Groß/klein ignorieren"), self.var_case)):
            tk.Checkbutton(bar, text=text, variable=var, command=self._options_changed,
                           **style).pack(side="left", padx=(10, 0))
        tk.Button(bar, text=tr("Aktualisieren (F5)"), command=self.refresh).pack(side="left", padx=10)
        # Anzahl der Unterschiede in eigener Zeile (passt so auch in schmale Fenster)
        self.info = tk.Label(self, anchor="w", bg=c["panel_bg"], fg=c["panel_fg"], padx=8)
        self.info.pack(side="top", fill="x")

    def _build_pane(self, idx, c):
        frame = tk.Frame(self.paned, bg=c["bg"])
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)
        head = tk.Label(frame, anchor="w", bg=c["panel_bg"], fg=c["panel_fg"], padx=6)
        head.grid(row=0, column=0, columnspan=2, sticky="ew")
        text = tk.Text(frame, wrap="none", font=self.app.editor_font, bg=c["bg"], fg=c["fg"],
                       selectbackground=c["select_bg"], selectforeground=c["select_fg"],
                       inactiveselectbackground=c["select_bg"], insertwidth=0,
                       borderwidth=0, highlightthickness=0, padx=4, cursor="arrow")
        vbar = tk.Scrollbar(frame, orient="vertical", command=text.yview)
        hbar = tk.Scrollbar(frame, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=lambda f, l, i=idx, b=vbar: self._on_y(i, b, f, l),
                       xscrollcommand=lambda f, l, i=idx, b=hbar: self._on_x(i, b, f, l))
        text.grid(row=1, column=0, sticky="nsew")
        vbar.grid(row=1, column=1, sticky="ns")
        hbar.grid(row=2, column=0, sticky="ew")
        for tag, opts in (("d_num", {"foreground": c["diff_num_fg"]}),
                          ("d_add", {"background": c["diff_add_bg"]}),
                          ("d_del", {"background": c["diff_del_bg"]}),
                          ("d_chg", {"background": c["diff_chg_bg"]}),
                          ("d_empty", {"background": c["diff_empty_bg"]}),
                          ("d_word_add", {"background": c["diff_add_word"]}),
                          ("d_word_del", {"background": c["diff_del_word"]}),
                          ("d_cur", {"relief": "solid", "borderwidth": 1})):
            text.tag_configure(tag, **opts)
        text.tag_raise("sel")
        self.paned.add(frame, stretch="always", minsize=120)
        self.headers.append(head)
        self.texts.append(text)

    # ---------------------------------------------------- gemeinsames Scrollen
    def _on_y(self, idx, bar, first, last):
        bar.set(first, last)
        self._follow(self.texts[1 - idx].yview, self.texts[1 - idx].yview_moveto, first)

    def _on_x(self, idx, bar, first, last):
        bar.set(first, last)
        self._follow(self.texts[1 - idx].xview, self.texts[1 - idx].xview_moveto, first)

    def _follow(self, get_view, move_to, first):
        """Andere Seite nachziehen – aber nur, wenn sie wirklich woanders steht.
        (Tk meldet die Position verzögert zurück; ohne diese Prüfung schaukeln sich
        beide Seiten gegenseitig um Bruchteile einer Zeile hin und her.)"""
        rows = len(self.result.rows) if self.result else 1
        if abs(get_view()[0] - float(first)) > 0.4 / max(1, rows):
            move_to(first)

    # ------------------------------------------------------------- Layout
    def set_layout(self, layout, save=True):
        self.layout = layout
        self.paned.configure(orient="horizontal" if layout == "side" else "vertical")
        self.btn_layout.configure(text=f"{tr(LAYOUT_TEXT[layout])} ({accel('Strg+L')})")
        self.update_idletasks()
        size = self.paned.winfo_width() if layout == "side" else self.paned.winfo_height()
        if size > 10:
            self.paned.sash_place(0, *((size // 2, 0) if layout == "side" else (0, size // 2)))
        if save:
            self.app.settings["diff_layout"] = layout
            save_settings(self.app.settings)

    def toggle_layout(self):
        self.set_layout("stacked" if self.layout == "side" else "side")

    def _options_changed(self):
        s = self.app.settings
        s["diff_ignore_ws"], s["diff_ignore_case"] = bool(self.var_ws.get()), bool(self.var_case.get())
        save_settings(s)
        self.refresh(reload=False)

    # ------------------------------------------------------------ Anzeige
    def refresh(self, reload=True):
        if reload:
            try:
                for src in self.sources:
                    src.reload(self.app)
            except OSError as e:
                self.info.configure(text=tr("Fehler beim Neuladen: {err}", err=e))
                return
        left, right = self.sources
        opts = DiffOptions(bool(self.var_ws.get()), bool(self.var_case.get()))
        self.result = compute_diff(left.text, right.text, opts)
        self.current = None
        rows = self.result.rows
        width = len(str(max([r.left_no or 0 for r in rows] + [r.right_no or 0 for r in rows] + [1])))
        for idx, src in enumerate(self.sources):
            self.headers[idx].configure(text=f"{'AB'[idx]}: {src.path or src.label}"
                                             f"{tr('  (Editor-Inhalt)') if src.from_editor else ''}"
                                             f"   [{src.encoding}, {src.newline}]")
            self._fill(self.texts[idx], idx, rows, width)
        self._update_info()

    def _fill(self, text, side, rows, width):
        units = getattr(self.app.editor, "astral_units", 1)
        lines, tags = [], {"d_num": [], "d_add": [], "d_del": [], "d_chg": [], "d_empty": [],
                           "d_word_add": [], "d_word_del": []}
        word_tag = "d_word_del" if side == 0 else "d_word_add"
        line_tag = {"delete": "d_del", "insert": "d_add", "replace": "d_chg"}
        for n, row in enumerate(rows, 1):
            no = row.left_no if side == 0 else row.right_no
            content = row.left if side == 0 else row.right
            if no is None:
                lines.append("")
                tags["d_empty"] += [f"{n}.0", f"{n + 1}.0"]
                continue
            prefix = f"{no:>{width}}  "
            lines.append(prefix + content)
            tags["d_num"] += [f"{n}.0", f"{n}.{len(prefix)}"]
            if row.kind != "equal":
                tags[line_tag[row.kind]] += [f"{n}.0", f"{n + 1}.0"]
            for a, b in (row.left_spans if side == 0 else row.right_spans):
                a2, b2 = self._tk_col(content, a, units), self._tk_col(content, b, units)
                tags[word_tag] += [f"{n}.{len(prefix) + a2}", f"{n}.{len(prefix) + b2}"]
        text.configure(state="normal")
        text.delete("1.0", "end")
        text.insert("1.0", "\n".join(lines))
        for tag, idx in tags.items():
            for k in range(0, len(idx), BATCH * 2):
                text.tag_add(tag, *idx[k:k + BATCH * 2])
        text.configure(state="disabled")

    @staticmethod
    def _tk_col(s, offset, units):
        """Python-Spalte -> Tk-Spalte (Tk 8.6 zählt Emoji doppelt, siehe textindex.py)."""
        if units == 1:
            return offset
        return offset + sum(1 for ch in s[:offset] if ord(ch) > 0xFFFF)

    def _update_info(self):
        res = self.result
        text = summary(res)
        if self.current is not None:
            text = tr("Unterschied {n} von {total}", n=self.current + 1, total=res.count) + "  ·  " + text
        left, right = self.sources
        if res.identical and left.newline != right.newline:
            text += tr("  (nur Zeilenende verschieden: {a} ↔ {b})", a=left.newline, b=right.newline)
        self.info.configure(text=text)

    # --------------------------------------------------------- Navigation
    def goto_next(self):
        self._goto(backwards=False)

    def goto_prev(self):
        self._goto(backwards=True)

    def _goto(self, backwards):
        hunks = self.result.hunks if self.result else []
        if not hunks:
            self._update_info()
            return
        if self.current is not None:
            base = hunks[self.current][0]
        else:
            base = int(self.texts[0].index("@0,0").split(".")[0]) - 1 - (0 if backwards else 1)
        self.current = next_hunk(hunks, base, backwards)
        start, end = hunks[self.current]
        for text in self.texts:
            text.tag_remove("d_cur", "1.0", "end")
            text.tag_add("d_cur", f"{start + 1}.0", f"{end + 1}.0")
        first = self.texts[0]   # 3 Zeilen Luft über dem Unterschied; die andere Seite folgt
        first.yview_moveto(0)
        first.yview_scroll(max(0, start - 3), "units")
        self._update_info()
