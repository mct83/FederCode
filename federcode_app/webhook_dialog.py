# -*- coding: utf-8 -*-
"""
webhook_dialog.py – Konfigurations- und Testdialog für Webhook & Home Assistant (3.3.0).

Zweck:     Erlaubt die Einrichtung von ausgehender Webhook-URL, Bearer-Token (maskiert,
           nie im JSON-Export), Auto-Webhook beim Speichern sowie dem lokalen HTTP-
           Befehls-Listener (127.0.0.1, Port, optionales Shared-Secret-Token).
Schnittstelle:
    open_webhook_dialog(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, settings_tab_v33.py.
"""

import tkinter as tk
from tkinter import messagebox

from .i18n import tr
from .settings import save_settings
from .settings_tabs import style_btn, style_spin


def open_webhook_dialog(app) -> tk.Toplevel:
    """Öffnet den Dialog für Webhook & Home-Assistant-Brücke."""
    c, s = app.c, app.settings
    win = tk.Toplevel(app.root)
    win.title(tr("Webhook & Home Assistant"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(False, False)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {
        "bg": c["panel_bg"], "fg": c["panel_fg"],
        "activebackground": c["panel_bg"], "activeforeground": c["fg"],
        "selectcolor": c["bg"],
    }
    ent_kw = {
        "bg": c["bg"], "fg": c["fg"], "insertbackground": c["cursor"],
        "relief": "flat", "highlightthickness": 1, "highlightbackground": c["border"],
        "width": 44,
    }

    body = tk.Frame(win, bg=c["panel_bg"], padx=14, pady=12)
    body.pack(fill="both", expand=True)

    # Ausgehender Webhook
    tk.Label(body, text=tr("Ausgehender Webhook (z. B. Home Assistant):"),
             anchor="w", **lbl_kw).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
    tk.Label(body, text=tr("Webhook-URL:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=3)
    v_url = tk.StringVar(value=s.get("webhook_url", ""))
    tk.Entry(body, textvariable=v_url, **ent_kw).grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=3)

    tk.Label(body, text=tr("Bearer-Token (optional):"), **lbl_kw).grid(row=2, column=0, sticky="w", pady=3)
    v_tok = tk.StringVar(value=s.get("webhook_token", ""))
    tk.Entry(body, textvariable=v_tok, show="*", **ent_kw).grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=3)

    v_on_save = tk.BooleanVar(value=bool(s.get("webhook_on_save", False)))
    tk.Checkbutton(body, text=tr("Beim Speichern automatisch Webhook feuern"),
                   variable=v_on_save, **chk_kw).grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 10))

    # Eingehender Listener
    tk.Label(body, text=tr("Eingehender Befehls-Listener (nur lokal 127.0.0.1):"),
             anchor="w", **lbl_kw).grid(row=4, column=0, columnspan=2, sticky="w", pady=(4, 4))
    v_listen = tk.BooleanVar(value=bool(s.get("webhook_listener_enabled", False)))
    tk.Checkbutton(body, text=tr("Lokalen HTTP-Befehls-Listener aktivieren"),
                   variable=v_listen, **chk_kw).grid(row=5, column=0, columnspan=2, sticky="w", pady=2)

    tk.Label(body, text=tr("Port (1024–65535):"), **lbl_kw).grid(row=6, column=0, sticky="w", pady=3)
    v_port = tk.IntVar(value=int(s.get("webhook_listener_port", 18765)))
    sp_port = tk.Spinbox(body, from_=1024, to=65535, textvariable=v_port, width=8)
    style_spin(sp_port, c)
    sp_port.grid(row=6, column=1, sticky="w", padx=(8, 0), pady=3)

    tk.Label(body, text=tr("Shared-Secret-Token (X-FederCode-Token):"), **lbl_kw).grid(
        row=7, column=0, sticky="w", pady=3)
    v_ltok = tk.StringVar(value=s.get("webhook_listener_token", ""))
    tk.Entry(body, textvariable=v_ltok, show="*", **ent_kw).grid(row=7, column=1, sticky="ew", padx=(8, 0), pady=3)

    running = getattr(app, "webhook_server", None) and app.webhook_server.is_running
    st_txt = tr("Listener aktiv auf 127.0.0.1:{port}", port=app.webhook_server.actual_port) if running else tr("Listener gestoppt")
    v_status = tk.StringVar(value=st_txt)
    tk.Label(body, textvariable=v_status, anchor="w", **lbl_kw).grid(
        row=8, column=0, columnspan=2, sticky="w", pady=(8, 2))
    body.columnconfigure(1, weight=1)

    def _save_values() -> bool:
        try:
            port = max(1024, min(65535, int(v_port.get())))
        except (tk.TclError, ValueError):
            port = 18765
        s["webhook_url"] = v_url.get().strip()
        s["webhook_token"] = v_tok.get().strip()
        s["webhook_on_save"] = bool(v_on_save.get())
        s["webhook_listener_enabled"] = bool(v_listen.get())
        s["webhook_listener_port"] = port
        s["webhook_listener_token"] = v_ltok.get().strip()
        save_settings(s)
        app.sync_webhook_listener()
        if app.webhook_server and app.webhook_server.is_running:
            v_status.set(tr("Listener aktiv auf 127.0.0.1:{port}", port=app.webhook_server.actual_port))
        else:
            v_status.set(tr("Listener gestoppt"))
        return True

    def _send_now():
        _save_values()
        if not s["webhook_url"]:
            messagebox.showinfo(tr("Webhook & Home Assistant"), tr("Bitte zuerst eine Webhook-URL angeben."), parent=win)
            return
        app.send_webhook_now(event="manual_test")
        v_status.set(tr("Webhook wird im Hintergrund gesendet …"))

    def _ok():
        _save_values()
        win.destroy()

    bar = tk.Frame(win, bg=c["panel_bg"], padx=14, pady=8)
    bar.pack(fill="x")
    b_send = tk.Button(bar, text=tr("Webhook jetzt senden"), command=_send_now)
    style_btn(b_send, c)
    b_send.pack(side="left")
    for txt, fn in ((tr("OK"), _ok), (tr("Abbrechen"), win.destroy)):
        b = tk.Button(bar, text=txt, width=11, command=fn)
        style_btn(b, c)
        b.pack(side="right", padx=(6, 0))

    win.bind("<Escape>", lambda e: win.destroy())
    return win
