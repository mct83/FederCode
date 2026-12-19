# -*- coding: utf-8 -*-
"""
ai_chat.py – Interaktives KI-Chat-Fenster mit Editor-Übernahme & Immer-im-Vordergrund (3.4.0).

Zweck:     Bietet einen Multi-Turn-Chat mit dem aktiven KI-Provider. Optional wird der
           aktuelle Editor-Text (oder die Markierung) als Kontext mitgegeben. Die letzte
           KI-Antwort lässt sich per Klick ins Hauptfenster übernehmen (Gesamttext,
           Markierung, Cursor), als Diff vergleichen oder kopieren.
Schnittstelle:
    extract_code_or_text(reply) -> str
    open_ai_chat(app, initial_messages=None, opener=None) -> tk.Toplevel
Benutzt von: v34_wiring.py, ai_actions.py, menus_v3.py, menus_v33.py.
"""

import queue
import re
import threading
import tkinter as tk
from tkinter import messagebox

from .ai_client import AIError, run_ai_chat
from .ai_providers import PROVIDER_LABELS, get_profile
from .diff_window import DiffWindow
from .i18n import tr
from .settings import save_settings
from .settings_tabs import style_btn
from .window_utils import style_toplevel

_FENCE_RE = re.compile(r"\`\`\`[\w.+-]*\r?\n(.*?)\r?\n\`\`\`", re.S)


def extract_code_or_text(reply: str) -> str:
    """Extrahiert bei genau einem Markdown-Codeblock dessen Inhalt, sonst den Volltext."""
    text = (reply or "").strip()
    matches = _FENCE_RE.findall(text)
    if len(matches) == 1 and matches[0].strip():
        return matches[0]
    return text


def _editor_context_snippet(app) -> str:
    """Liest Markierung (falls vorhanden) oder das aktuelle Dokument als Kontext."""
    try:
        sel = app.text.get("sel.first", "sel.last")
        if sel and sel.strip():
            return f"[Aktuelle Auswahl im Editor]\n{sel}"
    except tk.TclError:
        pass
    doc = app.text.get("1.0", "end-1c")
    return f"[Aktuelles Dokument im Editor ({app.lang})]\n{doc}" if doc.strip() else ""


def open_ai_chat(app, initial_messages: list[dict] | None = None,
                 opener=None) -> tk.Toplevel:
    """Öffnet das große, zentrierte KI-Chat-Fenster (820x640, Immer im Vordergrund)."""
    c = app.c
    pid = app.settings.get("ai_active_provider", "strata")
    prov_name = tr(PROVIDER_LABELS.get(pid, pid))

    win = tk.Toplevel(app.root)
    win.title(tr("KI-Chat ({prov})", prov=prov_name))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.resizable(True, True)
    win.minsize(680, 480)

    messages: list[dict] = [dict(m) for m in (initial_messages or [])]
    last_reply = [next((m["content"] for m in reversed(messages) if m.get("role") == "assistant"), "")]
    busy = [False]
    result_q: queue.Queue = queue.Queue()
    chk_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"], "selectcolor": c["bg"],
              "activebackground": c["panel_bg"], "activeforeground": c["fg"],
              "highlightthickness": 0}

    # Kopfzeile
    top = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    top.pack(fill="x")
    v_ctx = tk.BooleanVar(value=True)
    tk.Checkbutton(top, text=tr("Aktuellen Editor-Text als Kontext mitgeben"),
                   variable=v_ctx, **chk_kw).pack(side="left")
    b_new = tk.Button(top, text=tr("Neuer Chat"))
    style_btn(b_new, c)
    b_new.pack(side="right")

    # Gesprächsverlauf
    mid = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=4)
    mid.pack(fill="both", expand=True)
    ys = tk.Scrollbar(mid)
    ys.pack(side="right", fill="y")
    chat_box = tk.Text(
        mid, wrap="word", bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font, padx=8, pady=6, yscrollcommand=ys.set, state="disabled",
    )
    chat_box.pack(side="left", fill="both", expand=True)
    ys.configure(command=chat_box.yview)
    chat_box.tag_configure("user_hdr", foreground=c.get("syn_keyword", c["fg"]))
    chat_box.tag_configure("ai_hdr", foreground=c.get("syn_string", c["fg"]))
    chat_box.tag_configure("err_txt", foreground=c.get("syn_error", c["fg"]))

    def _append_bubble(role: str, text: str):
        chat_box.configure(state="normal")
        if chat_box.index("end-1c") != "1.0":
            chat_box.insert("end", "\n\n")
        if role == "user":
            chat_box.insert("end", tr("Du:") + "\n", "user_hdr")
            chat_box.insert("end", text)
        elif role == "assistant":
            chat_box.insert("end", f"{prov_name}:\n", "ai_hdr")
            chat_box.insert("end", text)
        else:
            chat_box.insert("end", text, "err_txt")
        chat_box.see("end")
        chat_box.configure(state="disabled")

    for msg in messages:
        _append_bubble(msg.get("role", "user"), msg.get("content", ""))

    # Übernahme-Leiste für das Hauptfenster
    act_bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=4)
    act_bar.pack(fill="x")

    def _require_reply() -> str | None:
        if not last_reply[0]:
            messagebox.showinfo(tr("KI-Chat"), tr("Es liegt noch keine KI-Antwort vor."), parent=win)
            return None
        return extract_code_or_text(last_reply[0])

    def _apply_edit(mode: str):
        payload = _require_reply()
        if payload is None:
            return
        if app.read_only:
            messagebox.showwarning(tr("KI-Chat"), tr("Schreibgeschützt – Einfügen nicht möglich."), parent=win)
            return
        if mode == "sel" and not app.text.tag_ranges("sel"):
            messagebox.showinfo(tr("KI-Chat"), tr("Im Hauptfenster ist kein Text markiert."), parent=win)
            return
        with app.editor.undo_block():
            if mode == "all":
                app.text.delete("1.0", "end")
                app.text.insert("1.0", payload)
            elif mode == "sel":
                app.text.mark_set("insert", "sel.first")
                app.text.delete("sel.first", "sel.last")
                app.text.insert("insert", payload)
            else:
                app.text.insert("insert", payload)
        msgs = {
            "all": tr("KI-Antwort hat den gesamten Editor-Text ersetzt."),
            "sel": tr("KI-Antwort hat die Markierung ersetzt."),
            "ins": tr("KI-Antwort am Cursor eingefügt."),
        }
        app.statusbar.show_message(msgs[mode])

    def _compare_diff():
        payload = _require_reply()
        if payload is not None:
            DiffWindow(app, app.text.get("1.0", "end-1c"), payload, tr("Aktuelles Dokument"), tr("KI-Vorschlag"))

    def _copy_last():
        payload = _require_reply()
        if payload is not None:
            app.root.clipboard_clear()
            app.root.clipboard_append(payload)
            app.statusbar.show_message(tr("KI-Antwort in die Zwischenablage kopiert."))

    for lbl, fn in (
        (tr("Gesamten Text ersetzen"), lambda: _apply_edit("all")),
        (tr("Markierung ersetzen"), lambda: _apply_edit("sel")),
        (tr("Am Cursor einfügen"), lambda: _apply_edit("ins")),
        (tr("Als Diff vergleichen"), _compare_diff),
        (tr("Kopieren"), _copy_last),
    ):
        b = tk.Button(act_bar, text=lbl, command=fn)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 5))

    # Eingabebereich
    inp_row = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=6)
    inp_row.pack(fill="x")
    inp = tk.Text(
        inp_row, height=3, wrap="word", bg=c["bg"], fg=c["fg"],
        insertbackground=c["cursor"], selectbackground=c["select_bg"],
        selectforeground=c["select_fg"], relief="flat",
        highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font, padx=6, pady=4,
    )
    inp.pack(side="left", fill="x", expand=True, padx=(0, 8))
    b_send = tk.Button(inp_row, text=tr("Senden"), width=12)
    style_btn(b_send, c)
    b_send.pack(side="right", fill="y")

    # Fußzeile: Immer im Vordergrund + Status + Schließen
    foot = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=6)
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

    tk.Checkbutton(foot, text=tr("Immer im Vordergrund"), variable=v_top,
                   command=_toggle_topmost, **chk_kw).pack(side="left")
    v_status = tk.StringVar(value=tr("Tipp: Strg+Enter zum Senden"))
    tk.Label(foot, textvariable=v_status, bg=c["panel_bg"], fg=c["panel_fg"]).pack(side="left", padx=14)
    b_close = tk.Button(foot, text=tr("Schließen"), command=win.destroy)
    style_btn(b_close, c)
    b_close.pack(side="right")

    def _clear_chat():
        messages.clear()
        last_reply[0] = ""
        chat_box.configure(state="normal")
        chat_box.delete("1.0", "end")
        chat_box.configure(state="disabled")
        v_status.set(tr("Chat geleert."))

    def _poll_result():
        if not win.winfo_exists():
            return
        try:
            reply, err = result_q.get_nowait()
        except queue.Empty:
            if busy[0]:
                win.after(30, _poll_result)
            return
        busy[0] = False
        b_send.configure(state="normal")
        if err:
            _append_bubble("error", tr("KI-Fehler: {err}", err=err))
            v_status.set(tr("KI-Fehler: {err}", err=err))
        else:
            messages.append({"role": "assistant", "content": reply})
            last_reply[0] = reply
            _append_bubble("assistant", reply)
            v_status.set(tr("Antwort erhalten."))

    def _send(_event=None):
        if busy[0]:
            return "break"
        user_text = inp.get("1.0", "end-1c").strip()
        if not user_text:
            return "break"
        inp.delete("1.0", "end")
        messages.append({"role": "user", "content": user_text})
        _append_bubble("user", user_text)
        payload_msgs = [dict(m) for m in messages]
        if v_ctx.get():
            ctx = _editor_context_snippet(app)
            if ctx:
                payload_msgs[-1] = {"role": "user", "content": f"{user_text}\n\n---\n{ctx}"}
        profile = get_profile(app.settings, app.settings.get("ai_active_provider", "strata"))
        busy[0] = True
        b_send.configure(state="disabled")
        v_status.set(tr("KI ({prov}) arbeitet …", prov=prov_name))

        def _worker():
            try:
                result_q.put((run_ai_chat(profile, payload_msgs, opener=opener), None))
            except AIError as exc:
                result_q.put((None, str(exc)))

        threading.Thread(target=_worker, daemon=True).start()
        win.after(20, _poll_result)
        return "break"

    b_new.configure(command=_clear_chat)
    b_send.configure(command=_send)
    inp.bind("<Control-Return>", _send)
    inp.bind("<Command-Return>", _send)
    win.bind("<Escape>", lambda e: win.destroy())
    win._ai_chat_state = {
        "messages": messages, "last_reply": last_reply, "topmost_var": v_top,
        "ctx_var": v_ctx, "input": inp, "send": _send,
        "replace_all": lambda: _apply_edit("all"),
        "replace_sel": lambda: _apply_edit("sel"),
        "insert_cursor": lambda: _apply_edit("ins"),
        "toggle_topmost": _toggle_topmost,
    }
    if v_top.get():
        try:
            win.attributes("-topmost", True)
        except tk.TclError:
            pass
    style_toplevel(win, app=app, width=820, height=640, focus_widget=inp)
    return win
