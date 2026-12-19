# -*- coding: utf-8 -*-
"""
settings_tab_ai.py – Einstellungs-Reiter „KI & MCP“ mit editierbaren Provider-Profilen (3.0.0).

Zweck:     Erlaubt die Wahl und vollständige Anpassung aller 7 KI-Provider-Profile
           (URL, Modell, Protokoll, API-Key, System-Prompt, Timeout), das Zurücksetzen
           einzelner oder aller Profile auf Werkseinstellungen, einen Live-Verbindungstest
           und das Anzeigen/Kopieren der MCP-Server-Konfiguration.
Schnittstelle:
    add_ai_settings_tab(app, nb, prefix, c, lbl_kw) -> collect_ai_updates()
Benutzt von: settings_tabs.py.
"""

import copy
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .ai_client import test_connection
from .ai_providers import (
    PROTOCOL_LABELS, PROTOCOL_ORDER, PROVIDER_LABELS, PROVIDER_ORDER,
    default_profile, get_profile, mcp_config_snippet,
)
from .i18n import tr
from .settings_tabs import style_btn, style_opt, style_spin
from .window_utils import style_toplevel


def _show_mcp_dialog(parent, c: dict, workspace: str | None = None, app=None) -> tk.Toplevel:
    snippet = mcp_config_snippet(workspace)
    win = tk.Toplevel(parent)
    win.title(tr("MCP-Server-Konfiguration (Grok Bot, Claude, Hermes, Strata)"))
    win.configure(bg=c["panel_bg"])
    win.transient(parent)
    win.resizable(True, True)
    win.minsize(680, 460)

    tk.Label(
        win,
        text=tr("Kopiere dieses JSON-Snippet in die MCP-Konfiguration deines Clients "
                "(z. B. Grok Bot, Claude Desktop, Hermes Agent oder Strata):"),
        bg=c["panel_bg"], fg=c["panel_fg"], wraplength=780, justify="left",
    ).pack(anchor="w", padx=12, pady=(10, 6))

    box = tk.Text(
        win, height=12, wrap="none", bg=c["bg"], fg=c["fg"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        highlightthickness=1, highlightbackground=c["border"], relief="flat",
    )
    box.insert("1.0", snippet)
    box.configure(state="disabled")
    box.pack(fill="both", expand=True, padx=12, pady=4)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")

    def _copy():
        win.clipboard_clear()
        win.clipboard_append(snippet)
        messagebox.showinfo(tr("MCP-Konfiguration"), tr("MCP-JSON wurde in die Zwischenablage kopiert."), parent=win)

    b_copy = tk.Button(bar, text=tr("JSON kopieren"), command=_copy)
    b_close = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b_copy, c)
    style_btn(b_close, c)
    b_copy.pack(side="left")
    b_close.pack(side="right")
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, width=840, height=620, focus_widget=box)
    return win


def add_ai_settings_tab(app, nb, prefix: str, c: dict, lbl_kw: dict):
    """Fügt den Reiter „KI & MCP“ zum Einstellungs-Notebook hinzu."""
    s = app.settings
    tab = ttk.Frame(nb, style=f"{prefix}.TFrame", padding=12)
    nb.add(tab, text=tr("KI & MCP"))

    # Arbeitskopie aller 7 Profile (so gehen Änderungen beim Anbieterwechsel nicht verloren)
    draft_profiles = {pid: copy.deepcopy(get_profile(s, pid)) for pid in PROVIDER_ORDER}
    current_pid = [s.get("ai_active_provider", "strata")]
    if current_pid[0] not in PROVIDER_ORDER:
        current_pid[0] = "strata"

    prov_labels = {pid: tr(PROVIDER_LABELS[pid]) for pid in PROVIDER_ORDER}
    prov_rev = {v: k for k, v in prov_labels.items()}
    proto_labels = {p: tr(PROTOCOL_LABELS[p]) for p in PROTOCOL_ORDER}
    proto_rev = {v: k for k, v in proto_labels.items()}

    v_prov = tk.StringVar(value=prov_labels[current_pid[0]])
    v_proto = tk.StringVar()
    v_url = tk.StringVar()
    v_model = tk.StringVar()
    v_key = tk.StringVar()
    v_sys = tk.StringVar()
    v_timeout = tk.IntVar(value=45)
    v_show_key = tk.BooleanVar(value=False)
    v_status = tk.StringVar(value="")

    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat")

    def _save_fields_to_draft(pid: str):
        try:
            to = max(5, min(300, int(v_timeout.get())))
        except (ValueError, tk.TclError):
            to = 45
        draft_profiles[pid] = {
            "protocol": proto_rev.get(v_proto.get(), "openai_compat"),
            "url": v_url.get().strip(),
            "model": v_model.get().strip(),
            "api_key": v_key.get().strip(),
            "system_prompt": v_sys.get(),
            "timeout": to,
        }

    def _load_draft_to_fields(pid: str):
        p = draft_profiles[pid]
        v_proto.set(proto_labels.get(p["protocol"], proto_labels["openai_compat"]))
        v_url.set(p["url"])
        v_model.set(p["model"])
        v_key.set(p["api_key"])
        v_sys.set(p["system_prompt"])
        v_timeout.set(int(p["timeout"]))

    def _on_provider_change(*_):
        new_pid = prov_rev.get(v_prov.get(), "strata")
        if new_pid != current_pid[0]:
            _save_fields_to_draft(current_pid[0])
            current_pid[0] = new_pid
            _load_draft_to_fields(new_pid)
            v_status.set("")

    tk.Label(tab, text=tr("Aktiver KI-Anbieter:"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=3)
    om_prov = tk.OptionMenu(tab, v_prov, *prov_labels.values(), command=lambda _: _on_provider_change())
    style_opt(om_prov, c)
    om_prov.grid(row=0, column=1, sticky="ew", pady=3)

    tk.Label(tab, text=tr("API-Protokoll:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=3)
    om_proto = tk.OptionMenu(tab, v_proto, *proto_labels.values())
    style_opt(om_proto, c)
    om_proto.grid(row=1, column=1, sticky="ew", pady=3)

    tk.Label(tab, text=tr("Endpunkt-URL:"), **lbl_kw).grid(row=2, column=0, sticky="w", pady=3)
    tk.Entry(tab, textvariable=v_url, width=46, **ent_kw).grid(row=2, column=1, sticky="ew", pady=3)

    tk.Label(tab, text=tr("Modellname:"), **lbl_kw).grid(row=3, column=0, sticky="w", pady=3)
    tk.Entry(tab, textvariable=v_model, width=46, **ent_kw).grid(row=3, column=1, sticky="ew", pady=3)

    tk.Label(tab, text=tr("API-Key (nicht im Export):"), **lbl_kw).grid(row=4, column=0, sticky="w", pady=3)
    key_row = tk.Frame(tab, bg=c["panel_bg"])
    key_row.grid(row=4, column=1, sticky="ew", pady=3)
    e_key = tk.Entry(key_row, textvariable=v_key, show="•", width=36, **ent_kw)
    e_key.pack(side="left", fill="x", expand=True)
    tk.Checkbutton(
        key_row, text=tr("Zeigen"), variable=v_show_key,
        command=lambda: e_key.configure(show="" if v_show_key.get() else "•"),
        bg=c["panel_bg"], fg=c["panel_fg"], selectcolor=c["bg"],
        activebackground=c["panel_bg"], activeforeground=c["panel_fg"],
    ).pack(side="left", padx=(6, 0))

    tk.Label(tab, text=tr("System-Prompt:"), **lbl_kw).grid(row=5, column=0, sticky="w", pady=3)
    tk.Entry(tab, textvariable=v_sys, width=46, **ent_kw).grid(row=5, column=1, sticky="ew", pady=3)

    tk.Label(tab, text=tr("Timeout (Sekunden):"), **lbl_kw).grid(row=6, column=0, sticky="w", pady=3)
    sp_to = tk.Spinbox(tab, from_=5, to=300, textvariable=v_timeout, width=8)
    style_spin(sp_to, c)
    sp_to.grid(row=6, column=1, sticky="w", pady=3)

    def _reset_one():
        pid = current_pid[0]
        draft_profiles[pid] = default_profile(pid)
        _load_draft_to_fields(pid)
        v_status.set(tr("Profil auf Werkseinstellungen zurückgesetzt."))

    def _reset_all():
        if not messagebox.askyesno(
            tr("KI-Profile zurücksetzen"),
            tr("Alle 7 KI-Provider-Profile auf Werkseinstellungen zurücksetzen?"),
            parent=tab.winfo_toplevel(),
        ):
            return
        for pid in PROVIDER_ORDER:
            draft_profiles[pid] = default_profile(pid)
        _load_draft_to_fields(current_pid[0])
        v_status.set(tr("Alle KI-Profile wurden zurückgesetzt."))

    def _test_conn():
        _save_fields_to_draft(current_pid[0])
        prof = copy.deepcopy(draft_profiles[current_pid[0]])
        v_status.set(tr("Teste Verbindung …"))

        def _worker():
            ok, msg = test_connection(prof)
            try:
                tab.after(0, lambda: v_status.set(("✓ " if ok else "✗ ") + msg))
            except tk.TclError:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    from .settings_tab_v35 import add_v35_ai_controls
    collect_v35 = add_v35_ai_controls(
        app, tab, c, lbl_kw, 7, draft_profiles,
        lambda: _save_fields_to_draft(current_pid[0]),
        lambda: _load_draft_to_fields(current_pid[0]),
        v_status,
    )

    btn_row = tk.Frame(tab, bg=c["panel_bg"])
    btn_row.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(8, 4))
    for text, cmd in (
        (tr("Verbindung testen"), _test_conn),
        (tr("Profil zurücksetzen"), _reset_one),
        (tr("Alle Profile zurücksetzen"), _reset_all),
        (tr("MCP-Konfiguration …"), lambda: _show_mcp_dialog(tab.winfo_toplevel(), c, app=app)),
    ):
        b = tk.Button(btn_row, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))

    tk.Label(tab, textvariable=v_status, bg=c["panel_bg"], fg=c["panel_fg"],
             wraplength=540, justify="left").grid(row=11, column=0, columnspan=2, sticky="w", pady=(4, 0))

    tab.columnconfigure(1, weight=1)
    _load_draft_to_fields(current_pid[0])

    def collect():
        _save_fields_to_draft(current_pid[0])
        out = {
            "ai_active_provider": current_pid[0],
            "ai_profiles": copy.deepcopy(draft_profiles),
        }
        out.update(collect_v35())
        return out

    return collect
