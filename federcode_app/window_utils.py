# -*- coding: utf-8 -*-
"""
window_utils.py – Fenster garantiert mittig zentrieren, fokussieren & Titelleiste stylen (3.5.0).

Zweck:     Verhindert, dass Dialoge unter Windows oben links bei (0, 0) erscheinen oder
           vor dem Mapping ihren Tastaturfokus (<Escape>) verlieren. Zentriert relativ
           zum Elternfenster (mit Bildschirm-Clamping, nie negativ, nie außerhalb) und
           sichert die Position per einmaligem <Map>/after_idle-Guard ab.
Schnittstelle:
    compute_centered_geometry(sw, sh, w, h, parent_rect=None) -> tuple[int, int, int, int]
    center_window(win, width=None, height=None, app=None, relative_to=None) -> tuple[int, int, int, int]
    focus_after_map(win, widget=None)
    style_toplevel(win, app=None, width=None, height=None, focus_widget=None) -> tuple[int, int, int, int]
Benutzt von: settings_dialog.py, help_window.py, settings_tab_ai.py, ai_actions.py,
             ai_chat.py, regex_tester.py, command_palette.py, emoji_picker.py,
             templates.py, text_stats.py, lexicon.py, dictation_polish.py,
             external_tools_dialog.py, tool_help_dialogs.py, settings_tab_v35.py.
"""

import tkinter as tk

from .themes import is_dark_theme
from .windows_theme import apply_windows_titlebar


def compute_centered_geometry(
    sw: int,
    sh: int,
    width: int,
    height: int,
    parent_rect: tuple[int, int, int, int] | None = None,
) -> tuple[int, int, int, int]:
    """Berechnet (w, h, x, y) mittig zum Elternfenster (oder Bildschirm) mit Clamping."""
    sw = max(320, int(sw))
    sh = max(240, int(sh))
    w = min(max(240, int(width)), max(300, sw - 40))
    h = min(max(160, int(height)), max(200, sh - 80))
    if parent_rect is not None:
        px, py, pw, ph = parent_rect
        if pw >= 120 and ph >= 80:
            x = px + (pw - w) // 2
            y = py + (ph - h) // 2
        else:
            x = (sw - w) // 2
            y = (sh - h) // 2
    else:
        x = (sw - w) // 2
        y = (sh - h) // 2
    x = max(0, min(x, max(0, sw - w)))
    y = max(0, min(y, max(0, sh - h)))
    return w, h, x, y


def _parent_rect(parent: tk.Misc | None) -> tuple[int, int, int, int] | None:
    if parent is None:
        return None
    try:
        if not parent.winfo_exists() or not parent.winfo_ismapped():
            return None
        pw = int(parent.winfo_width())
        ph = int(parent.winfo_height())
        if pw < 120 or ph < 80:
            return None
        return int(parent.winfo_rootx()), int(parent.winfo_rooty()), pw, ph
    except tk.TclError:
        return None


def center_window(
    win: tk.Misc,
    width: int | None = None,
    height: int | None = None,
    app=None,
    relative_to: tk.Misc | None = None,
) -> tuple[int, int, int, int]:
    """Positioniert ein Tk-/Toplevel-Fenster mittig (relativ zum Elternfenster oder Bildschirm)."""
    try:
        win.update_idletasks()
        sw = max(320, int(win.winfo_screenwidth()))
        sh = max(240, int(win.winfo_screenheight()))
        raw_w = int(width) if width else max(int(win.winfo_reqwidth()), int(win.winfo_width()), 320)
        raw_h = int(height) if height else max(int(win.winfo_reqheight()), int(win.winfo_height()), 200)
        parent = relative_to if relative_to is not None else getattr(app, "root", None)
        w, h, x, y = compute_centered_geometry(sw, sh, raw_w, raw_h, _parent_rect(parent))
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


def style_toplevel(
    win: tk.Misc,
    app=None,
    width: int | None = None,
    height: int | None = None,
    focus_widget: tk.Misc | None = None,
) -> tuple[int, int, int, int]:
    """Zentriert ein Toplevel sicher (inkl. deiconify + <Map>-Guard) und fokussiert es."""
    geom = center_window(win, width=width, height=height, app=app)
    w, h, x, y = geom
    try:
        if win.state() == "withdrawn":
            win.deiconify()
    except tk.TclError:
        pass

    guard_done = [False]

    def _recheck_pos():
        if guard_done[0]:
            return
        guard_done[0] = True
        try:
            if not win.winfo_exists():
                return
            if (x > 0 or y > 0) and win.winfo_x() <= 0 and win.winfo_y() <= 0:
                win.geometry(f"{w}x{h}+{x}+{y}")
        except tk.TclError:
            pass

    def _on_first_map(event):
        if event.widget is win:
            try:
                win.unbind("<Map>", map_id)
            except tk.TclError:
                pass
            try:
                win.after_idle(_recheck_pos)
            except tk.TclError:
                pass

    try:
        map_id = win.bind("<Map>", _on_first_map, add="+")
        win.after_idle(_recheck_pos)
    except tk.TclError:
        pass

    focus_after_map(win, focus_widget or win)
    return geom
