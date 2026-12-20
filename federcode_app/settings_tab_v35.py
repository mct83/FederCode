# -*- coding: utf-8 -*-
"""
settings_tab_v35.py – UI-Bausteine für 3.5.0-Einstellungen (Speicherpfad, DPAPI, PC-Umzug, KI-Sprache).

Zweck:     Lagert die neuen 3.5.0-Steuerelemente aus settings_tabs.py und
           settings_tab_ai.py aus, damit alle Module kompakt unter 300 Zeilen bleiben:
           1) Konfigurations-Speicherort (Standard / eigener Ordner) im Reiter Allgemein.
           2) KI-Antwortsprache (DE/EN), MCP-API-Key und passwortgeschützter
              API-Schlüssel-Export/-Import (.fckeys) im Reiter KI & MCP.
Schnittstelle:
    add_config_location_controls(tab, c, lbl_kw, start_row) -> apply_config_location(settings)
    add_v35_ai_controls(app, tab, c, lbl_kw, start_row, draft_profiles, save_current_fn,
                        reload_current_fn, status_var) -> collect_v35_ai()
Benutzt von: settings_tabs.py, settings_tab_ai.py.
"""

import tkinter as tk
from tkinter import filedialog, messagebox

from .config_store import get_custom_config_dir, resolve_settings_file, set_custom_config_dir
from .i18n import tr
from .key_migration import KeyMigrationError, count_secrets, export_keys_file, import_keys_file
from .secret_store import apply_secrets
from .settings import save_settings
from .window_utils import style_toplevel


def _style_btn(btn: tk.Button, c: dict):
    btn.configure(bg=c["bg"], fg=c["fg"], activebackground=c["border"],
                  activeforeground=c["fg"], highlightthickness=1,
                  highlightbackground=c["border"])


def _ask_migration_password(parent, c: dict, title: str, confirm: bool, app=None) -> str | None:
    """Öffnet einen zentrierten Passwort-Dialog für API-Key-Export/-Import."""
    result: list[str | None] = [None]
    win = tk.Toplevel(parent)
    win.withdraw()
    win.title(title)
    win.configure(bg=c["panel_bg"])
    win.transient(parent)
    win.resizable(False, False)

    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat", show="•")
    lbl_kw = dict(bg=c["panel_bg"], fg=c["panel_fg"])

    body = tk.Frame(win, bg=c["panel_bg"], padx=14, pady=12)
    body.pack(fill="both", expand=True)

    v_pw1 = tk.StringVar()
    v_pw2 = tk.StringVar()
    tk.Label(body, text=tr("Passwort (mind. 4 Zeichen):"), **lbl_kw).grid(row=0, column=0, sticky="w", pady=4)
    e1 = tk.Entry(body, textvariable=v_pw1, width=32, **ent_kw)
    e1.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=4)

    if confirm:
        tk.Label(body, text=tr("Passwort bestätigen:"), **lbl_kw).grid(row=1, column=0, sticky="w", pady=4)
        tk.Entry(body, textvariable=v_pw2, width=32, **ent_kw).grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=4)

    def _ok(_event=None):
        pw = v_pw1.get()
        if len(pw) < 4:
            messagebox.showerror(title, tr("Bitte ein Passwort mit mindestens 4 Zeichen angeben."), parent=win)
            return
        if confirm and pw != v_pw2.get():
            messagebox.showerror(title, tr("Die beiden Passwörter stimmen nicht überein."), parent=win)
            return
        result[0] = pw
        win.destroy()

    # WICHTIG: Widget-Optionen wollen EINZELwerte – ein Tuple hier (pady=(0, 12)) wirft
    # TclError: bad screen distance "0 12". Tupel-Padding nur in pack()/grid() verwenden!
    bar = tk.Frame(win, bg=c["panel_bg"], padx=14)
    bar.pack(fill="x", pady=(0, 12))
    b_ok = tk.Button(bar, text=tr("OK"), width=10, command=_ok)
    b_cancel = tk.Button(bar, text=tr("Abbrechen"), width=10, command=win.destroy)
    _style_btn(b_ok, c)
    _style_btn(b_cancel, c)
    b_cancel.pack(side="right", padx=(6, 0))
    b_ok.pack(side="right")

    body.columnconfigure(1, weight=1)
    win.bind("<Return>", _ok)
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, width=440, height=(170 if confirm else 135), focus_widget=e1)
    win.grab_set()
    win.wait_window()
    return result[0]


def add_config_location_controls(tab: tk.Frame, c: dict, lbl_kw: dict, start_row: int):
    """Fügt im Reiter Allgemein die Wahl des Konfigurations-Speicherorts hinzu."""
    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat")
    initial_custom = get_custom_config_dir()
    v_dir = tk.StringVar(value=initial_custom)
    v_active = tk.StringVar(value="")

    def _refresh_hint(*_):
        custom = v_dir.get().strip()
        if custom:
            v_active.set(tr("Aktiv: {path}", path=f"{custom}/federcode_settings.json"))
        else:
            v_active.set(tr("Standard: {path}", path=str(resolve_settings_file())))

    tk.Label(tab, text=tr("Speicherort der Konfiguration:"), **lbl_kw).grid(
        row=start_row, column=0, sticky="w", pady=(10, 2))
    row_f = tk.Frame(tab, bg=c["panel_bg"])
    row_f.grid(row=start_row, column=1, sticky="ew", padx=(10, 0), pady=(10, 2))
    tk.Entry(row_f, textvariable=v_dir, **ent_kw).pack(side="left", fill="x", expand=True)

    def _browse():
        chosen = filedialog.askdirectory(
            parent=tab.winfo_toplevel(),
            title=tr("Ordner für Konfigurationsdatei wählen"),
            initialdir=v_dir.get().strip() or str(resolve_settings_file().parent),
        )
        if chosen:
            v_dir.set(chosen)

    def _reset_dir():
        v_dir.set("")

    b_pick = tk.Button(row_f, text=tr("Ordner wählen …"), command=_browse)
    b_def = tk.Button(row_f, text=tr("Standard wiederherstellen"), command=_reset_dir)
    _style_btn(b_pick, c)
    _style_btn(b_def, c)
    b_pick.pack(side="left", padx=(6, 0))
    b_def.pack(side="left", padx=(6, 0))

    tk.Label(tab, textvariable=v_active, bg=c["panel_bg"], fg=c["panel_fg"],
             anchor="w", wraplength=540, justify="left").grid(
        row=start_row + 1, column=0, columnspan=2, sticky="w", pady=(0, 4))

    v_dir.trace_add("write", _refresh_hint)
    _refresh_hint()

    def apply_config_location(settings: dict):
        new_dir = v_dir.get().strip()
        if new_dir != initial_custom:
            set_custom_config_dir(new_dir)
            save_settings(settings)

    return apply_config_location


def add_v35_ai_controls(
    app,
    tab,
    c: dict,
    lbl_kw: dict,
    start_row: int,
    draft_profiles: dict,
    save_current_fn,
    reload_current_fn,
    status_var: tk.StringVar,
):
    """Ergänzt den Reiter KI & MCP um Antwortsprache (DE/EN), MCP-API-Key & PC-Umzug."""
    s = app.settings
    chk_kw = dict(bg=c["panel_bg"], fg=c["panel_fg"], selectcolor=c["bg"],
                  activebackground=c["panel_bg"], activeforeground=c["fg"], highlightthickness=0)
    ent_kw = dict(bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
                  highlightthickness=1, highlightbackground=c["border"], relief="flat")

    v_ai_lang = tk.StringVar(value=s.get("ai_response_language", "de"))
    v_mcp_key = tk.StringVar(value=s.get("mcp_api_key", ""))
    v_show_mcp = tk.BooleanVar(value=False)

    tk.Label(tab, text=tr("KI-Antwortsprache:"), **lbl_kw).grid(row=start_row, column=0, sticky="w", pady=3)
    lang_row = tk.Frame(tab, bg=c["panel_bg"])
    lang_row.grid(row=start_row, column=1, sticky="w", pady=3)
    tk.Radiobutton(lang_row, text=tr("Deutsch"), value="de", variable=v_ai_lang, **chk_kw).pack(side="left", padx=(0, 12))
    tk.Radiobutton(lang_row, text=tr("Englisch"), value="en", variable=v_ai_lang, **chk_kw).pack(side="left")

    tk.Label(tab, text=tr("MCP-API-Schlüssel (DPAPI):"), **lbl_kw).grid(row=start_row + 1, column=0, sticky="w", pady=3)
    mcp_row = tk.Frame(tab, bg=c["panel_bg"])
    mcp_row.grid(row=start_row + 1, column=1, sticky="ew", pady=3)
    e_mcp = tk.Entry(mcp_row, textvariable=v_mcp_key, show="•", width=36, **ent_kw)
    e_mcp.pack(side="left", fill="x", expand=True)
    tk.Checkbutton(
        mcp_row, text=tr("Zeigen"), variable=v_show_mcp,
        command=lambda: e_mcp.configure(show="" if v_show_mcp.get() else "•"),
        **chk_kw,
    ).pack(side="left", padx=(6, 0))

    def _export_keys():
        save_current_fn()
        merged = {**s, "ai_profiles": draft_profiles, "mcp_api_key": v_mcp_key.get().strip()}
        pw = _ask_migration_password(tab.winfo_toplevel(), c, tr("API-Schlüssel exportieren"), confirm=True, app=app)
        if not pw:
            return
        path = filedialog.asksaveasfilename(
            parent=tab.winfo_toplevel(),
            title=tr("API-Schlüssel exportieren (PC-Umzug)"),
            defaultextension=".fckeys",
            initialfile="federcode-keys.fckeys",
            filetypes=[(tr("FederCode-Schlüsseldatei"), "*.fckeys"), (tr("Alle Dateien"), "*.*")],
        )
        if not path:
            return
        try:
            n = export_keys_file(merged, path, pw)
            status_var.set(tr("{n} API-Schlüssel verschlüsselt exportiert.", n=n))
            messagebox.showinfo(tr("API-Schlüssel exportieren"),
                                tr("{n} API-Schlüssel wurden verschlüsselt gespeichert.", n=n),
                                parent=tab.winfo_toplevel())
        except (KeyMigrationError, OSError) as exc:
            messagebox.showerror(tr("API-Schlüssel exportieren"), str(exc), parent=tab.winfo_toplevel())

    def _import_keys():
        path = filedialog.askopenfilename(
            parent=tab.winfo_toplevel(),
            title=tr("API-Schlüssel importieren (PC-Umzug)"),
            filetypes=[(tr("FederCode-Schlüsseldatei"), "*.fckeys"), (tr("Alle Dateien"), "*.*")],
        )
        if not path:
            return
        pw = _ask_migration_password(tab.winfo_toplevel(), c, tr("API-Schlüssel importieren"), confirm=False, app=app)
        if not pw:
            return
        try:
            imported = import_keys_file(path, pw)
        except KeyMigrationError as exc:
            messagebox.showerror(tr("API-Schlüssel importieren"), str(exc), parent=tab.winfo_toplevel())
            return
        save_current_fn()
        n = count_secrets(imported)
        ai_keys = imported.get("ai_profiles") or {}
        for pid, key in ai_keys.items():
            if pid in draft_profiles and isinstance(key, str) and key.strip():
                draft_profiles[pid]["api_key"] = key.strip()
        if isinstance(imported.get("mcp_api_key"), str) and imported["mcp_api_key"].strip():
            v_mcp_key.set(imported["mcp_api_key"].strip())
        updated = apply_secrets({**s, "ai_profiles": draft_profiles, "mcp_api_key": v_mcp_key.get().strip()}, imported)
        s.update(updated)
        save_settings(s)
        reload_current_fn()
        status_var.set(tr("{n} API-Schlüssel importiert & lokal verschlüsselt gespeichert.", n=n))
        messagebox.showinfo(tr("API-Schlüssel importieren"),
                            tr("{n} API-Schlüssel wurden importiert und lokal geschützt gespeichert.", n=n),
                            parent=tab.winfo_toplevel())

    mig_row = tk.Frame(tab, bg=c["panel_bg"])
    mig_row.grid(row=start_row + 2, column=0, columnspan=2, sticky="ew", pady=(6, 2))
    for text, cmd in (
        (tr("API-Schlüssel exportieren (PC-Umzug) …"), _export_keys),
        (tr("API-Schlüssel importieren (PC-Umzug) …"), _import_keys),
    ):
        b = tk.Button(mig_row, text=text, command=cmd)
        _style_btn(b, c)
        b.pack(side="left", padx=(0, 6))

    def collect_v35():
        return {
            "ai_response_language": v_ai_lang.get() if v_ai_lang.get() in ("de", "en") else "de",
            "mcp_api_key": v_mcp_key.get().strip(),
        }

    return collect_v35
