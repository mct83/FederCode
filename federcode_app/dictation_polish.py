# -*- coding: utf-8 -*-
"""
dictation_polish.py – Diktat → KI-Feinschliff (FederCode 3.1.0).

Zweck:     Verfeinert diktierten Text (oder Auswahl / ganzes Dokument) über den
           konfigurierten KI-Anbieter in 5 Modi: Fließtext, Notiz, Checkliste,
           E-Mail-Entwurf und Protokoll/Zusammenfassung.
Schnittstelle:
    POLISH_MODE_ORDER, POLISH_MODE_LABELS, DICT_MARK_START, DICT_MARK_END
    build_polish_prompt(mode, text, lang=None) -> str
    resolve_polish_target(app) -> tuple[str, str]
    apply_polish_result(app, result_text, source="document", action="replace") -> bool
    run_dictation_polish(app, mode, opener=None, on_done=None) -> bool
    open_dictation_polish(app, opener=None) -> tk.Toplevel
Benutzt von: v3_wiring.py, speech_actions.py, menus_v3.py, menus.py, command_palette.py.
"""

import queue
import threading
import tkinter as tk
from tkinter import messagebox

from .ai_client import AIError, run_ai_prompt
from .ai_providers import PROVIDER_LABELS, get_profile
from .window_utils import focus_after_map, style_toplevel
from .i18n import N_, get_language, tr
from .settings_tabs import style_btn
from .settings_v3 import POLISH_MODE_ORDER

DICT_MARK_START = "fc_dict_start"
DICT_MARK_END = "fc_dict_end"

POLISH_MODE_LABELS = {
    "clean": N_("Bereinigter Fließtext"),
    "note": N_("Strukturierte Notiz"),
    "checklist": N_("To-do- / Checkliste"),
    "email": N_("E-Mail-Entwurf"),
    "minutes": N_("Protokoll / Zusammenfassung"),
}

_PROMPTS = {
    "de": {
        "clean": "Bereinige den folgenden diktierten Text zu sauberem Fließtext. Entferne Füllwörter (z. B. „ähm“, „also“), Wiederholungen und Sprechfehler, korrigiere Satzbau und Zeichensetzung und behalte den Inhalt unverändert bei. Gib nur den bereinigten Text aus:\n\n{text}",
        "note": "Verwandle den folgenden diktierten Text in eine strukturierte Notiz mit klarer Überschrift und prägnanten Stichpunkten. Erhalte alle Fakten und gib nur die Notiz aus:\n\n{text}",
        "checklist": "Erstelle aus dem folgenden diktierten Text eine klare Markdown-Checkliste (jede Aufgabe als „- [ ] …“). Formuliere konkrete Aufgaben und gib nur die Checkliste aus:\n\n{text}",
        "email": "Formuliere aus dem folgenden diktierten Text einen höflichen, klaren E-Mail-Entwurf mit Betreffzeile („Betreff: …“), Anrede, strukturiertem Text und Grußformel. Gib nur den Entwurf aus:\n\n{text}",
        "minutes": "Erstelle aus dem folgenden diktierten Text ein kompaktes Protokoll mit den Abschnitten „Kernpunkte“, „Entscheidungen“ und „Offene Punkte“. Gib nur das Protokoll aus:\n\n{text}",
    },
    "en": {
        "clean": "Clean up the following dictated text into clear, natural prose. Remove filler words (such as 'um', 'uh'), repetitions, and speech slips, fix grammar and punctuation, and keep all facts intact. Output only the cleaned text:\n\n{text}",
        "note": "Turn the following dictated text into a structured note with a clear heading and concise bullet points. Preserve all facts and output only the note:\n\n{text}",
        "checklist": "Convert the following dictated text into a clear Markdown checklist (each task starting with '- [ ] '). Make each item actionable and output only the checklist:\n\n{text}",
        "email": "Draft a polite, clear email from the following dictated text with a subject line ('Subject: ...'), greeting, structured body, and sign-off. Output only the email draft:\n\n{text}",
        "minutes": "Turn the following dictated text into concise meeting minutes with sections 'Key Points', 'Decisions', and 'Open Items'. Output only the minutes:\n\n{text}",
    },
}

_SOURCE_LABELS = {
    "selection": N_("Aktuelle Auswahl"),
    "dictation": N_("Zuletzt diktierter Abschnitt"),
    "document": N_("Gesamtes Dokument"),
}


def build_polish_prompt(mode: str, text: str, lang: str | None = None) -> str:
    """Erstellt den DE- oder EN-Prompt für den gewählten Diktat-Feinschliff-Modus."""
    use_lang = (lang or get_language() or "de").lower()
    table = _PROMPTS["en"] if use_lang.startswith("en") else _PROMPTS["de"]
    return table.get(mode, table["clean"]).format(text=text)


def has_dictated_range(text_widget: tk.Text) -> bool:
    """Prüft, ob ein nicht-leerer zuletzt diktierter Bereich markiert ist."""
    try:
        if text_widget.compare(DICT_MARK_START, "<", DICT_MARK_END):
            return bool(text_widget.get(DICT_MARK_START, DICT_MARK_END).strip())
    except tk.TclError:
        pass
    return False


def resolve_polish_target(app) -> tuple[str, str]:
    """Liefert (text, source) mit source in ('selection', 'dictation', 'document')."""
    try:
        sel = app.text.get("sel.first", "sel.last")
        if sel and sel.strip():
            return sel, "selection"
    except tk.TclError:
        pass
    if has_dictated_range(app.text):
        return app.text.get(DICT_MARK_START, DICT_MARK_END), "dictation"
    return app.text.get("1.0", "end-1c"), "document"


def apply_polish_result(app, result_text: str, source: str = "document",
                        action: str = "replace") -> bool:
    """Übernimmt das KI-Ergebnis im Editor (1-Schritt-Undo + Schreibschutz-Prüfung)."""
    if app.read_only:
        return False
    with app.editor.undo_block():
        if action == "insert":
            app.text.insert("insert", result_text)
        elif source == "selection" and app.text.tag_ranges("sel"):
            app.text.mark_set("insert", "sel.first")
            app.text.delete("sel.first", "sel.last")
            app.text.insert("insert", result_text)
        elif source == "dictation" and has_dictated_range(app.text):
            app.text.mark_set("insert", DICT_MARK_START)
            app.text.delete(DICT_MARK_START, DICT_MARK_END)
            app.text.insert("insert", result_text)
        else:
            app.text.delete("1.0", "end")
            app.text.insert("1.0", result_text)
    app.text.see("insert")
    return True


def show_polish_result_dialog(app, title: str, result_text: str, source: str) -> tk.Toplevel:
    """Zeigt das Feinschliff-Ergebnis im Theme-Dialog mit Ersetzen/Einfügen/Kopieren."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(title)
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("680x440")
    win.minsize(420, 260)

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

    def _do_apply(action: str):
        if not apply_polish_result(app, result_text, source=source, action=action):
            messagebox.showwarning(
                tr("Diktat → KI-Feinschliff"),
                tr("Schreibgeschützt – Einfügen nicht möglich."), parent=win)
            return
        win.destroy()

    def _copy():
        app.root.clipboard_clear()
        app.root.clipboard_append(result_text)
        app.statusbar.show_message(tr("Feinschliff in die Zwischenablage kopiert."))

    bar = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=8)
    bar.pack(fill="x")
    for text, cmd, disabled in (
        (tr("Ersetzen"), lambda: _do_apply("replace"), app.read_only),
        (tr("Am Cursor einfügen"), lambda: _do_apply("insert"), app.read_only),
        (tr("Kopieren"), _copy, False),
        (tr("Schließen"), win.destroy, False),
    ):
        b = tk.Button(bar, text=text, command=cmd, state="disabled" if disabled else "normal")
        style_btn(b, c)
        b.pack(side="right" if cmd is win.destroy else "left", padx=4)

    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, focus_widget=win)
    return win


def run_dictation_polish(app, mode: str, opener=None, on_done=None) -> bool:
    """Startet den KI-Feinschliff asynchron im Hintergrund-Thread."""
    text, source = resolve_polish_target(app)
    if not text.strip():
        app.statusbar.show_message(tr("Kein Text für den Diktat-Feinschliff vorhanden."))
        return False
    pid = app.settings.get("ai_active_provider", "strata")
    profile = get_profile(app.settings, pid)
    prompt = build_polish_prompt(mode, text)
    prov_name = tr(PROVIDER_LABELS.get(pid, pid))
    mode_name = tr(POLISH_MODE_LABELS.get(mode, POLISH_MODE_LABELS["clean"]))
    app.statusbar.show_message(tr("KI ({prov}) verfeinert Diktat …", prov=prov_name))

    result_q: queue.Queue = queue.Queue()

    def _worker():
        try:
            result_q.put((run_ai_prompt(profile, prompt, opener=opener), None))
        except AIError as exc:
            result_q.put((None, str(exc)))

    def _poll():
        if not app.root.winfo_exists():
            return
        try:
            reply, err = result_q.get_nowait()
        except queue.Empty:
            app.root.after(20, _poll)
            return
        if err:
            app.statusbar.show_message(tr("KI-Fehler: {err}", err=err))
            messagebox.showerror(tr("Diktat → KI-Feinschliff"), err, parent=app.root)
        else:
            app.statusbar.show_message(tr("Diktat-Feinschliff fertig ({prov}).", prov=prov_name))
            dlg = show_polish_result_dialog(
                app, f"{tr('Diktat → KI-Feinschliff')} – {mode_name} ({prov_name})",
                reply, source)
            if on_done is not None:
                on_done(dlg, reply)

    threading.Thread(target=_worker, daemon=True).start()
    app.root.after(20, _poll)
    return True


def open_dictation_polish(app, opener=None) -> tk.Toplevel:
    """Öffnet den themegestylten Dialog „Diktat → KI-Feinschliff“."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Diktat → KI-Feinschliff"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(False, False)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    rad_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"], "selectcolor": c["bg"],
              "activebackground": c["panel_bg"], "activeforeground": c["fg"],
              "highlightthickness": 0}
    body = tk.Frame(win, bg=c["panel_bg"], padx=16, pady=14)
    body.pack(fill="both", expand=True)

    _text, source = resolve_polish_target(app)
    pid = app.settings.get("ai_active_provider", "strata")
    profile = get_profile(app.settings, pid)
    prov_name = tr(PROVIDER_LABELS.get(pid, pid))
    model = profile.get("model") or "-"

    tk.Label(body, text=tr("Quelle: {src}", src=tr(_SOURCE_LABELS[source])),
             anchor="w", **lbl_kw).pack(fill="x", pady=(0, 2))
    tk.Label(body, text=tr("Aktiver KI-Anbieter: {prov} ({model})", prov=prov_name, model=model),
             anchor="w", **lbl_kw).pack(fill="x", pady=(0, 10))
    tk.Label(body, text=tr("Feinschliff-Modus wählen:"), anchor="w", **lbl_kw).pack(
        fill="x", pady=(0, 4))

    default_mode = app.settings.get("dictation_polish_mode", "clean")
    v_mode = tk.StringVar(value=default_mode if default_mode in POLISH_MODE_LABELS else "clean")
    for key in POLISH_MODE_ORDER:
        tk.Radiobutton(body, text=tr(POLISH_MODE_LABELS[key]), value=key,
                       variable=v_mode, anchor="w", **rad_kw).pack(fill="x", pady=2)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=16, pady=10)
    bar.pack(fill="x")

    def _start():
        chosen = v_mode.get()
        win.destroy()
        run_dictation_polish(app, chosen, opener=opener)

    b_start = tk.Button(bar, text=tr("Starten"), command=_start)
    b_cancel = tk.Button(bar, text=tr("Abbrechen"), command=win.destroy)
    style_btn(b_start, c)
    style_btn(b_cancel, c)
    b_start.pack(side="left", padx=(0, 6))
    b_cancel.pack(side="right")

    win.bind("<Return>", lambda e: _start())
    win.bind("<Escape>", lambda e: win.destroy())
    win.focus_set()
    win._mode_var = v_mode
    return win
