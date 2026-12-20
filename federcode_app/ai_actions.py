# -*- coding: utf-8 -*-
"""
ai_actions.py – KI-Aktionen im Editor (Zusammenfassen, Umformulieren, Übersetzen, Code prüfen …).

Zweck:     Führt KI-Prompts asynchron im Hintergrund-Thread aus (UI bleibt flüssig)
           und zeigt das Ergebnis in einem großen, zentrierten Vorschau-Dialog mit
           Übernehmen / Einfügen / Kopieren / Weiter im KI-Chat / Immer im Vordergrund.
Schnittstelle:
    AI_PRESETS                      – (key, label_key, instruction_template)
    build_action_prompt(action, text, extra="") -> str
    run_ai_action(app, action_key, custom_prompt="")
    ask_custom_ai_prompt(app)
Benutzt von: v3_wiring.py, menus_v3.py, command_palette.py.
"""

import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

from .ai_client import AIError, run_ai_prompt
from .ai_providers import PROVIDER_LABELS, get_profile
from .i18n import N_, tr
from .settings import save_settings
from .settings_tabs import style_btn
from .window_utils import style_toplevel

AI_PRESETS = (
    ("summarize", N_("Zusammenfassen"),
     "Fasse den folgenden Text kurz, klar und in Stichpunkten zusammen:\n\n{text}"),
    ("rewrite", N_("Umformulieren"),
     "Formuliere den folgenden Text klarer, flüssiger und stilistisch sauberer um, "
     "ohne die Bedeutung zu verändern:\n\n{text}"),
    ("translate", N_("Übersetzen (DE ↔ EN)"),
     "Übersetze den folgenden Text: Ist er auf Deutsch, übersetze ins Englische; "
     "ist er auf Englisch, übersetze ins Deutsche. Gib nur die Übersetzung aus:\n\n{text}"),
    ("explain", N_("Erklären"),
     "Erkläre den folgenden Text oder Code verständlich Schritt für Schritt:\n\n{text}"),
    ("review_code", N_("Code prüfen"),
     "Prüfe den folgenden Code auf Fehler, Randfälle und Verbesserungen. "
     "Antworte kurz und konkret:\n\n{text}"),
)

_PRESET_MAP = {k: (lbl, tmpl) for k, lbl, tmpl in AI_PRESETS}


def build_action_prompt(action_key: str, text: str, custom_prompt: str = "") -> str:
    """Erstellt den vollständigen Benutzer-Prompt für eine KI-Aktion."""
    if action_key == "custom":
        if text.strip():
            return f"{custom_prompt.strip()}\n\n---\n{text}"
        return custom_prompt.strip()
    _, tmpl = _PRESET_MAP.get(action_key, AI_PRESETS[0][1:])
    return tmpl.format(text=text)


def _target_text(app) -> tuple[str, bool]:
    """Liefert (text, is_selection)."""
    try:
        sel = app.text.get("sel.first", "sel.last")
        if sel:
            return sel, True
    except tk.TclError:
        pass
    return app.text.get("1.0", "end-1c"), False


def _show_result_dialog(app, title: str, result_text: str, is_selection: bool,
                        user_prompt: str = "") -> tk.Toplevel:
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(title)
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(640, 440)

    frame = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=10)
    frame.pack(fill="both", expand=True)
    yscroll = tk.Scrollbar(frame)
    yscroll.pack(side="right", fill="y")
    box = tk.Text(
        frame, wrap="word", bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font, yscrollcommand=yscroll.set,
    )
    box.insert("1.0", result_text)
    box.configure(state="disabled")
    box.pack(side="left", fill="both", expand=True)
    yscroll.configure(command=box.yview)

    def _replace():
        if app.read_only:
            messagebox.showwarning(tr("KI-Assistent"), tr("Schreibgeschützt – Einfügen nicht möglich."), parent=win)
            return
        with app.editor.undo_block():
            if is_selection and app.text.tag_ranges("sel"):
                app.text.mark_set("insert", "sel.first")
                app.text.delete("sel.first", "sel.last")
            else:
                app.text.delete("1.0", "end")
            app.text.insert("insert", result_text)
        win.destroy()

    def _insert():
        if app.read_only:
            messagebox.showwarning(tr("KI-Assistent"), tr("Schreibgeschützt – Einfügen nicht möglich."), parent=win)
            return
        with app.editor.undo_block():
            app.text.insert("insert", result_text)
        win.destroy()

    def _copy():
        app.root.clipboard_clear()
        app.root.clipboard_append(result_text)
        app.statusbar.show_message(tr("KI-Antwort in die Zwischenablage kopiert."))

    def _continue_in_chat():
        initial = []
        if user_prompt:
            initial.append({"role": "user", "content": user_prompt})
        initial.append({"role": "assistant", "content": result_text})
        win.destroy()
        app.open_ai_chat(initial_messages=initial)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=6)
    bar.pack(fill="x")
    lbl_rep = tr("Auswahl ersetzen") if is_selection else tr("Dokument ersetzen")
    for text, cmd, disabled in (
        (lbl_rep, _replace, app.read_only),
        (tr("Am Cursor einfügen"), _insert, app.read_only),
        (tr("Im KI-Chat weiterführen"), _continue_in_chat, False),
        (tr("Kopieren"), _copy, False),
        (tr("Schließen"), win.destroy, False),
    ):
        b = tk.Button(bar, text=text, command=cmd, state="disabled" if disabled else "normal")
        style_btn(b, c)
        b.pack(side="right" if cmd is win.destroy else "left", padx=4)

    foot = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=6)
    foot.pack(fill="x")
    v_top = tk.BooleanVar(value=bool(app.settings.get("ai_window_topmost", False)))

    def _toggle_topmost():
        val = bool(v_top.get())
        app.settings["ai_window_topmost"] = val
        save_settings(app.settings)
        try:
            win.attributes("-topmost", val)
        except tk.TclError:
            pass

    tk.Checkbutton(
        foot, text=tr("Immer im Vordergrund"), variable=v_top, command=_toggle_topmost,
        bg=c["panel_bg"], fg=c["panel_fg"], selectcolor=c["bg"],
        activebackground=c["panel_bg"], activeforeground=c["fg"], highlightthickness=0,
    ).pack(side="left")
    if v_top.get():
        try:
            win.attributes("-topmost", True)
        except tk.TclError:
            pass

    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, focus_widget=box, dialog_key="ai_result")
    return win


def run_ai_action(app, action_key: str, custom_prompt: str = "", opener=None):
    """Startet eine KI-Aktion asynchron im Hintergrund-Thread."""
    text, is_sel = _target_text(app)
    if action_key != "custom" and not text.strip():
        app.statusbar.show_message(tr("Kein Text zum Senden an die KI vorhanden."))
        return
    pid = app.settings.get("ai_active_provider", "strata")
    profile = get_profile(app.settings, pid)
    prompt = build_action_prompt(action_key, text, custom_prompt)
    prov_name = tr(PROVIDER_LABELS.get(pid, pid))
    act_name = tr("Freier Prompt") if action_key == "custom" else tr(_PRESET_MAP[action_key][0])
    app.statusbar.show_message(tr("KI ({prov}) arbeitet …", prov=prov_name))

    def _worker():
        try:
            reply = run_ai_prompt(profile, prompt, opener=opener)
            err = None
        except AIError as exc:
            reply, err = None, str(exc)

        def _done():
            if not app.root.winfo_exists():
                return
            if err:
                app.statusbar.show_message(tr("KI-Fehler: {err}", err=err))
                messagebox.showerror(tr("KI-Assistent"), err, parent=app.root)
            else:
                app.statusbar.show_message(tr("KI-Antwort erhalten ({prov}).", prov=prov_name))
                _show_result_dialog(app, f"{tr('KI-Assistent')} – {act_name} ({prov_name})",
                                    reply, is_sel, user_prompt=prompt)

        try:
            app.root.after(0, _done)
        except tk.TclError:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def ask_custom_ai_prompt(app):
    """Fragt nach einem freien Prompt und sendet ihn (mit optionaler Auswahl) an die KI."""
    prompt = simpledialog.askstring(
        tr("KI-Assistent – Freier Prompt"),
        tr("Aufgabe oder Frage an die KI (aktuelle Auswahl wird mitgesendet):"),
        parent=app.root,
    )
    if prompt and prompt.strip():
        run_ai_action(app, "custom", custom_prompt=prompt.strip())
