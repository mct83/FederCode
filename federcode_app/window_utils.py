# -*- coding: utf-8 -*-
"""
window_utils.py – Fenster mittig zentrieren, sicher fokussieren & Titelleiste stylen (3.4.0).

Zweck:     Verhindert, dass Dialoge unter Windows oben links erscheinen oder vor dem
           Mapping ihren Tastaturfokus (<Escape>) verlieren. Wendet bei Bedarf auch
           die native Windows-Titelleiste passend zum aktiven Theme an.
Schnittstelle:
    center_window(win, width=None, height=None, app=None) -> tuple[int, int, int, int]
    focus_after_map(win, widget=None)
    style_toplevel(win, app=None, width=None, height=None, focus_widget=None)
Benutzt von: settings_dialog.py, help_window.py, settings_tab_ai.py, ai_actions.py,
             ai_chat.py, regex_tester.py, command_palette.py, emoji_picker.py,
             templates.py, text_stats.py, lexicon.py, dictation_polish.py,
             external_tools_dialog.py, tool_help_dialogs.py.
"""

import tkinter as tk

from .themes import is_dark_theme
from .windows_theme import apply_windows_titlebar


def center_window(win: tk.Misc, width: int | None = None, height: int | None = None,
                  app=None) -> tuple[int, int, int, int]:
    """Positioniert ein Tk-/Toplevel-Fenster mittig auf dem Bildschirm (nie oben links)."""
    try:
        win.update_idletasks()
        sw = max(320, int(win.winfo_screenwidth()))
        sh = max(240, int(win.winfo_screenheight()))
        w = int(width) if width else max(int(win.winfo_reqwidth()), int(win.winfo_width()), 320)
        h = int(height) if height else max(int(win.winfo_reqheight()), int(win.winfo_height()), 200)
        w = min(w, max(300, sw - 40))
        h = min(h, max(200, sh - 80))
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")
        if app is not None:
            sync = bool(app.settings.get("sync_windows_titlebar", True))
            apply_windows_titlebar(win, is_dark_theme(app.settings.get("theme", "dark")), enabled=sync)
        return w, h, x, y
    except tk.TclError:
        return (width or 600, height or 400, 0, 0)


def focus_after_map(win: tk.Misc, widget: tk.Misc | None = None):
    """Setzt den Fokus erst nach dem Mapping (Windows-Fix gegen verschlucktes <Escape>)."""
    target = widget or win

    def _do_focus():
        try:
            if win.winfo_exists() and target.winfo_exists():
                win.lift()
                target.focus_force()
        except tk.TclError:
            pass

    def _on_map(event):
        if event.widget is win:
            try:
                win.unbind("<Map>", bind_id)
            except tk.TclError:
                pass
            try:
                win.after_idle(_do_focus)
            except tk.TclError:
                pass

    try:
        bind_id = win.bind("<Map>", _on_map, add="+")
        if win.winfo_ismapped():
            win.after_idle(_do_focus)
        else:
            target.focus_set()
    except tk.TclError:
        pass


def style_toplevel(win: tk.Misc, app=None, width: int | None = None,
                   height: int | None = None, focus_widget: tk.Misc | None = None):
    """Zentriert ein Toplevel, passt die Windows-Titelleiste an und fokussiert nach Mapping."""
    center_window(win, width=width, height=height, app=app)
    focus_after_map(win, focus_widget or win)
