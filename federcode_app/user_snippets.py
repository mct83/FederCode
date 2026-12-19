# -*- coding: utf-8 -*-
"""
user_snippets.py – Eigene Textbausteine (Snippets) mit Verwaltung & JSON-Import/-Export (3.0.0).

Zweck:     Speichert benutzerdefinierte Textbausteine (Kürzel, Name, Inhalt inkl.
           optionalem $CURSOR-Platzhalter) persistent im Konfigurationsordner und
           bietet schnelles Einfügen per Kürzel oder Verwaltungsdialog.
Schnittstelle:
    snippets_file() -> Path
    load_snippets(path=None) -> list[dict]
    save_snippets(items, path=None) -> bool
    export_snippets(items, path) / import_snippets(path, existing=None) -> list[dict]
    expand_snippet_body(body) -> (text, cursor_offset)
    expand_at_cursor(app) -> bool
    open_snippets_dialog(app) -> tk.Toplevel
Benutzt von: v3_wiring.py, menus_v3.py, command_palette.py.
"""

import json
import os
import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from . import APP_NAME
from .i18n import tr
from .platform_keys import config_dir
from .settings_tabs import style_btn

CURSOR_TOKEN = "$CURSOR"
_TRIGGER_RE = re.compile(r"[\w.-]+$")

DEFAULT_SNIPPETS = [
    {"trigger": "mfg", "name": "Grußformel", "body": "Mit freundlichen Grüßen\n$CURSOR"},
    {"trigger": "todo", "name": "TODO-Kommentar", "body": "# TODO: $CURSOR"},
]


def snippets_file() -> Path:
    return config_dir() / APP_NAME / "snippets.json"


def _clean_item(raw) -> dict | None:
    if not isinstance(raw, dict):
        return None
    trig = str(raw.get("trigger", "")).strip()
    name = str(raw.get("name", "")).strip() or trig
    body = raw.get("body")
    if not trig or not isinstance(body, str):
        return None
    return {"trigger": trig, "name": name, "body": body}


def load_snippets(path: Path | str | None = None) -> list[dict]:
    """Lädt gespeicherte Textbausteine (oder legt beim Erststart 2 Beispiele an)."""
    p = Path(path) if path is not None else snippets_file()
    if not p.is_file():
        return [dict(x) for x in DEFAULT_SNIPPETS]
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [dict(x) for x in DEFAULT_SNIPPETS]
    if not isinstance(raw, list):
        return [dict(x) for x in DEFAULT_SNIPPETS]
    return [c for item in raw if (c := _clean_item(item)) is not None]


def save_snippets(items: list[dict], path: Path | str | None = None) -> bool:
    p = Path(path) if path is not None else snippets_file()
    tmp = p.with_suffix(".tmp")
    cleaned = [c for item in items if (c := _clean_item(item)) is not None]
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
        return True
    except OSError:
        return False


def export_snippets(items: list[dict], path) -> None:
    cleaned = [c for item in items if (c := _clean_item(item)) is not None]
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")


def import_snippets(path, existing: list[dict] | None = None) -> list[dict]:
    """Importiert Textbausteine aus JSON und mischt sie per Kürzel auf existing."""
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"Ungültiges JSON: {exc}") from exc
    if not isinstance(raw, list):
        raise ValueError("JSON-Wurzel muss eine Liste von Textbausteinen sein.")
    incoming = [c for item in raw if (c := _clean_item(item)) is not None]
    if not incoming:
        raise ValueError("Keine gültigen Textbausteine gefunden.")
    merged = {x["trigger"]: dict(x) for x in (existing or []) if _clean_item(x)}
    for item in incoming:
        merged[item["trigger"]] = item
    return list(merged.values())


def expand_snippet_body(body: str) -> tuple[str, int]:
    """Entfernt $CURSOR und liefert (text, cursor_offset)."""
    pos = body.find(CURSOR_TOKEN)
    if pos < 0:
        return body, len(body)
    return body[:pos] + body[pos + len(CURSOR_TOKEN) :], pos


def insert_snippet_into_editor(app, body: str) -> bool:
    """Fügt einen Textbaustein am Cursor ein (1 Undo-Schritt, respektiert Schreibschutz)."""
    if app.read_only:
        app.statusbar.show_message(tr("Schreibgeschützt – Einfügen nicht möglich."))
        return False
    text, offset = expand_snippet_body(body)
    with app.editor.undo_block():
        if app.text.tag_ranges("sel"):
            app.text.mark_set("insert", "sel.first")
            app.text.delete("sel.first", "sel.last")
        start = app.text.index("insert")
        app.text.insert(start, text)
        app.text.mark_set("insert", f"{start}+{offset}c")
    app.text.see("insert")
    return True


def expand_at_cursor(app) -> bool:
    """Ersetzt das Kürzel direkt vor dem Cursor durch den passenden Textbaustein."""
    if app.read_only:
        app.statusbar.show_message(tr("Schreibgeschützt – Einfügen nicht möglich."))
        return False
    line_prefix = app.text.get("insert linestart", "insert")
    m = _TRIGGER_RE.search(line_prefix)
    if not m:
        app.statusbar.show_message(tr("Kein Textbaustein-Kürzel vor dem Cursor."))
        return False
    trig = m.group(0)
    items = load_snippets()
    match = next((x for x in items if x["trigger"] == trig), None)
    if not match:
        app.statusbar.show_message(tr("Unbekanntes Kürzel: {trig}", trig=trig))
        return False
    text, offset = expand_snippet_body(match["body"])
    with app.editor.undo_block():
        start = app.text.index(f"insert-{len(trig)}c")
        app.text.delete(start, "insert")
        app.text.insert(start, text)
        app.text.mark_set("insert", f"{start}+{offset}c")
    app.text.see("insert")
    app.statusbar.show_message(tr("Textbaustein „{name}“ eingefügt.", name=match["name"]))
    return True


def open_snippets_dialog(app) -> tk.Toplevel:
    """Öffnet den Verwaltungsdialog für eigene Textbausteine."""
    c = app.c
    items = load_snippets()
    win = tk.Toplevel(app.root)
    win.title(tr("Eigene Textbausteine"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("680x420")
    win.minsize(520, 340)

    body_frame = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=10)
    body_frame.pack(fill="both", expand=True)

    lb = tk.Listbox(
        body_frame, width=26, bg=c["bg"], fg=c["fg"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], highlightthickness=1, highlightbackground=c["border"],
        relief="flat", exportselection=False,
    )
    lb.pack(side="left", fill="y", padx=(0, 10))

    right = tk.Frame(body_frame, bg=c["panel_bg"])
    right.pack(side="left", fill="both", expand=True)
    lbl_kw = dict(bg=c["panel_bg"], fg=c["panel_fg"])
    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat")

    v_trig = tk.StringVar()
    v_name = tk.StringVar()
    tk.Label(right, text=tr("Kürzel (z. B. mfg):"), **lbl_kw).pack(anchor="w")
    tk.Entry(right, textvariable=v_trig, **ent_kw).pack(fill="x", pady=(0, 6))
    tk.Label(right, text=tr("Bezeichnung:"), **lbl_kw).pack(anchor="w")
    tk.Entry(right, textvariable=v_name, **ent_kw).pack(fill="x", pady=(0, 6))
    tk.Label(right, text=tr("Inhalt (optional $CURSOR für Cursor-Position):"), **lbl_kw).pack(anchor="w")
    txt_body = tk.Text(right, height=8, wrap="word", font=app.editor_font, **ent_kw)
    txt_body.pack(fill="both", expand=True, pady=(0, 6))

    def _refresh_list(select_idx=0):
        lb.delete(0, "end")
        for it in items:
            lb.insert("end", f"{it['trigger']}  –  {it['name']}")
        if items and 0 <= select_idx < len(items):
            lb.selection_set(select_idx)
            _load_selected()

    def _load_selected(_event=None):
        sel = lb.curselection()
        if not sel:
            return
        it = items[sel[0]]
        v_trig.set(it["trigger"])
        v_name.set(it["name"])
        txt_body.delete("1.0", "end")
        txt_body.insert("1.0", it["body"])

    def _save_entry():
        trig = v_trig.get().strip()
        if not trig:
            messagebox.showwarning(tr("Eigene Textbausteine"), tr("Bitte ein Kürzel angeben."), parent=win)
            return
        entry = {"trigger": trig, "name": v_name.get().strip() or trig,
                 "body": txt_body.get("1.0", "end-1c")}
        idx = next((i for i, x in enumerate(items) if x["trigger"] == trig), None)
        if idx is not None:
            items[idx] = entry
        else:
            items.append(entry)
            idx = len(items) - 1
        save_snippets(items)
        _refresh_list(idx)

    def _delete_entry():
        sel = lb.curselection()
        if not sel:
            return
        items.pop(sel[0])
        save_snippets(items)
        _refresh_list(max(0, sel[0] - 1))

    def _insert_selected():
        sel = lb.curselection()
        body = items[sel[0]]["body"] if sel else txt_body.get("1.0", "end-1c")
        if body:
            insert_snippet_into_editor(app, body)
            win.destroy()

    def _do_export():
        p = filedialog.asksaveasfilename(
            parent=win, title=tr("Textbausteine exportieren"), defaultextension=".json",
            initialfile="federcode-snippets.json",
            filetypes=[(tr("JSON-Dateien"), "*.json"), (tr("Alle Dateien"), "*.*")],
        )
        if p:
            export_snippets(items, p)
            messagebox.showinfo(tr("Eigene Textbausteine"), tr("Textbausteine exportiert."), parent=win)

    def _do_import():
        p = filedialog.askopenfilename(
            parent=win, title=tr("Textbausteine importieren"),
            filetypes=[(tr("JSON-Dateien"), "*.json"), (tr("Alle Dateien"), "*.*")],
        )
        if not p:
            return
        try:
            merged = import_snippets(p, existing=items)
        except (OSError, ValueError) as exc:
            messagebox.showerror(tr("Eigene Textbausteine"), str(exc), parent=win)
            return
        items[:] = merged
        save_snippets(items)
        _refresh_list(0)

    lb.bind("<<ListboxSelect>>", _load_selected)
    lb.bind("<Double-Button-1>", lambda e: _insert_selected())

    bar = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=8)
    bar.pack(fill="x")
    for text, cmd, right_side in (
        (tr("Speichern / Neu"), _save_entry, False),
        (tr("Löschen"), _delete_entry, False),
        (tr("Einfügen"), _insert_selected, False),
        (tr("Exportieren …"), _do_export, False),
        (tr("Importieren …"), _do_import, False),
        (tr("Schließen"), win.destroy, True),
    ):
        b = tk.Button(bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="right" if right_side else "left", padx=3)

    _refresh_list(0)
    win.bind("<Escape>", lambda e: win.destroy())
    return win
