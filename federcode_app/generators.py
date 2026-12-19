# -*- coding: utf-8 -*-
"""
generators.py – Passwort-, UUID-, Hash- und Zeitstempel-Generator (3.3.0).

Zweck:     Erzeugt kryptografisch sichere Passwörter (secrets), UUID v4, SHA-256-
           und MD5-Prüfsummen (über Markierung oder ganzes Dokument) sowie Unix-
           und ISO-8601-Zeitstempel und fügt sie direkt an der Cursor-Position ein.
Schnittstelle:
    generate_password(length=16, upper=True, lower=True, digits=True, symbols=True) -> str
    generate_uuid() -> str
    compute_hash(text, algo="sha256") -> str
    current_unix_timestamp() -> str
    current_iso_timestamp() -> str
    open_generators_dialog(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, tests/test_v33_features.py.
"""

from datetime import datetime, timezone
import hashlib
import secrets
import string
import time
import tkinter as tk
import uuid

from .i18n import tr
from .settings_tabs import style_btn, style_spin

_SYMBOLS = "!@#$%^&*()-_=+[]{}.,:?"


def generate_password(
    length: int = 16,
    upper: bool = True,
    lower: bool = True,
    digits: bool = True,
    symbols: bool = True,
) -> str:
    """Erzeugt ein zufälliges Passwort über secrets (garantiert alle gewählten Gruppen)."""
    length = max(4, min(128, int(length)))
    pools = []
    if upper:
        pools.append(string.ascii_uppercase)
    if lower:
        pools.append(string.ascii_lowercase)
    if digits:
        pools.append(string.digits)
    if symbols:
        pools.append(_SYMBOLS)
    if not pools:
        pools = [string.ascii_letters, string.digits]
    chars = [secrets.choice(p) for p in pools[:length]]
    combined = "".join(pools)
    while len(chars) < length:
        chars.append(secrets.choice(combined))
    rng = secrets.SystemRandom()
    rng.shuffle(chars)
    return "".join(chars)


def generate_uuid() -> str:
    """Erzeugt eine neue UUID v4 als Kleinbuchstaben-String."""
    return str(uuid.uuid4())


def compute_hash(text: str, algo: str = "sha256") -> str:
    """Berechnet SHA-256 oder MD5 (UTF-8) als Hex-String."""
    data = (text or "").encode("utf-8")
    if algo.lower() == "md5":
        return hashlib.md5(data).hexdigest()
    return hashlib.sha256(data).hexdigest()


def current_unix_timestamp() -> str:
    """Aktueller Unix-Zeitstempel in ganzen Sekunden."""
    return str(int(time.time()))


def current_iso_timestamp() -> str:
    """Aktueller ISO-8601-Zeitstempel in lokaler Zeitzone."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _active_text(app) -> str:
    try:
        return app.text.get("sel.first", "sel.last")
    except tk.TclError:
        return app.text.get("1.0", "end-1c")


def _insert_at_cursor(app, value: str):
    if not value or app.read_only:
        return
    app.text.edit_separator()
    app.text.insert("insert", value)
    app.text.edit_separator()
    app.statusbar.show_message(tr("Eingefügt: {val}", val=value[:40]))


def open_generators_dialog(app) -> tk.Toplevel:
    """Öffnet den Dialog für Passwörter, UUIDs, Hashes und Zeitstempel."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Generatoren (Passwort / UUID / Hash)"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("540x360")
    win.minsize(460, 320)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {
        "bg": c["panel_bg"], "fg": c["panel_fg"],
        "activebackground": c["panel_bg"], "activeforeground": c["fg"],
        "selectcolor": c["bg"],
    }

    body = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=10)
    body.pack(fill="both", expand=True)

    # Passwort-Optionen
    pw_row = tk.Frame(body, bg=c["panel_bg"])
    pw_row.pack(fill="x", pady=(0, 6))
    tk.Label(pw_row, text=tr("Passwort-Länge:"), **lbl_kw).pack(side="left")
    v_len = tk.IntVar(value=16)
    sp = tk.Spinbox(pw_row, from_=4, to=128, textvariable=v_len, width=5)
    style_spin(sp, c)
    sp.pack(side="left", padx=(6, 12))
    v_up = tk.BooleanVar(value=True)
    v_lo = tk.BooleanVar(value=True)
    v_di = tk.BooleanVar(value=True)
    v_sy = tk.BooleanVar(value=True)
    for txt, var in ((tr("A-Z"), v_up), (tr("a-z"), v_lo), (tr("0-9"), v_di), (tr("Sonderzeichen"), v_sy)):
        tk.Checkbutton(pw_row, text=txt, variable=var, **chk_kw).pack(side="left", padx=(0, 6))

    # Ergebnis-Zeile
    tk.Label(body, text=tr("Erzeugter Wert:"), anchor="w", **lbl_kw).pack(fill="x", pady=(6, 2))
    v_out = tk.StringVar()
    ent = tk.Entry(
        body, textvariable=v_out, bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font,
    )
    ent.pack(fill="x", pady=(0, 10))

    def _set(val: str):
        v_out.set(val)

    def _mk_pw():
        try:
            n = int(v_len.get())
        except (tk.TclError, ValueError):
            n = 16
        _set(generate_password(n, v_up.get(), v_lo.get(), v_di.get(), v_sy.get()))

    grid = tk.Frame(body, bg=c["panel_bg"])
    grid.pack(fill="x", pady=4)
    actions = [
        (tr("Passwort erzeugen"), _mk_pw),
        (tr("UUID v4 erzeugen"), lambda: _set(generate_uuid())),
        (tr("SHA-256 (Text/Markierung)"), lambda: _set(compute_hash(_active_text(app), "sha256"))),
        (tr("MD5 (Text/Markierung)"), lambda: _set(compute_hash(_active_text(app), "md5"))),
        (tr("Unix-Timestamp"), lambda: _set(current_unix_timestamp())),
        (tr("ISO-8601-Zeitstempel"), lambda: _set(current_iso_timestamp())),
    ]
    for i, (label, fn) in enumerate(actions):
        b = tk.Button(grid, text=label, command=fn)
        style_btn(b, c)
        b.grid(row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4)
    grid.columnconfigure(0, weight=1)
    grid.columnconfigure(1, weight=1)

    def _copy():
        val = v_out.get()
        if val:
            win.clipboard_clear()
            win.clipboard_append(val)
            app.statusbar.show_message(tr("In Zwischenablage kopiert"))

    def _insert():
        val = v_out.get()
        if val:
            _insert_at_cursor(app, val)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    for txt, fn in ((tr("Am Cursor einfügen"), _insert), (tr("Kopieren"), _copy)):
        b = tk.Button(bar, text=txt, command=fn)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    b_cl = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b_cl, c)
    b_cl.pack(side="right")

    _mk_pw()
    win.bind("<Escape>", lambda e: win.destroy())
    return win
