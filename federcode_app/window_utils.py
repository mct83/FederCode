# -*- coding: utf-8 -*-
"""
window_utils.py – Fenster garantiert mittig zentrieren, fokussieren & Größen merken (3.6.0).

Zweck:     Verhindert, dass Dialoge unter Windows oben links bei (0, 0) erscheinen oder
           vor dem Mapping ihren Tastaturfokus (<Escape>) verlieren. Zentriert relativ
           zum Elternfenster (mit Bildschirm-Clamping, nie negativ, nie außerhalb),
           begrenzt Dialoggrößen auf max. 90 % Bildschirmgröße und merkt geänderte
           Dialoggrößen optional beim Schließen in den Einstellungen.
Schnittstelle:
    compute_centered_geometry(sw, sh, w, h, parent_rect=None) -> tuple[int, int, int, int]
    resolve_dialog_size(win, app, dialog_key, fallback_w=None, fallback_h=None) -> (w, h)
    attach_dialog_size_memory(win, app, dialog_key)
    center_window(win, width=None, height=None, app=None, relative_to=None) -> (w, h, x, y)
    focus_after_map(win, widget=None)
    style_toplevel(win, app=None, width=None, height=None, focus_widget=None, dialog_key=None)
Benutzt von: settings_dialog.py, help_window.py, settings_tab_ai.py, ai_actions.py,
             ai_chat.py, regex_tester.py, command_palette.py, emoji_picker.py,
             templates.py, text_stats.py, lexicon.py, dictation_polish.py,
             external_tools_dialog.py, tool_help_dialogs.py, settings_tab_v35.py.
"""

import tkinter as tk

from .settings import save_settings
from .settings_v36 import DIALOG_SIZE_SPECS, MAX_DLG_H, MAX_DLG_W, get_dialog_size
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
            x = px + (pw - w) // 2 if w <= pw else (sw - w) // 2
            y = py + (ph - h) // 2 if h <= ph else (sh - h) // 2
        else:
            x = (sw - w) // 2
            y = (sh - h) // 2
    else:
        x = (sw - w) // 2
        y = (sh - h) // 2
    x = max(0, min(x, max(0, sw - w)))
    y = max(0, min(y, max(0, sh - h)))
    return w, h, x, y


def resolve_dialog_size(
    win: tk.Misc,
    app,
    dialog_key: str,
    fallback_w: int | None = None,
    fallback_h: int | None = None,
) -> tuple[int, int]:
    """Liefert (w, h) aus app.settings für dialog_key, begrenzt auf max. 90 % Bildschirm."""
    settings = getattr(app, "settings", {}) if app is not None else {}
    if dialog_key in DIALOG_SIZE_SPECS:
        w, h = get_dialog_size(settings, dialog_key)
    else:
        w = int(fallback_w or 900)
        h = int(fallback_h or 640)
    try:
        sw = max(640, int(win.winfo_screenwidth()))
        sh = max(480, int(win.winfo_screenheight()))
        w = min(w, int(sw * 0.90))
        h = min(h, int(sh * 0.90))
    except tk.TclError:
        pass
    return w, h


def attach_dialog_size_memory(win: tk.Misc, app, dialog_key: str):
    """Merkt sich geänderte Dialoggrößen beim Schließen, falls remember_dialog_sizes aktiv ist."""
    spec = DIALOG_SIZE_SPECS.get(dialog_key)
    if spec is None or app is None or not hasattr(app, "settings"):
        return
    w_key, h_key, _dw, _dh, min_w, min_h = spec
    last_size: list[tuple[int, int] | None] = [None]
    saved = [False]

    def _on_configure(event):
        if event.widget is not win:
            return
        try:
            if not win.winfo_ismapped():
                return
            w, h = int(event.width), int(event.height)
            if w >= min_w and h >= min_h:
                last_size[0] = (min(MAX_DLG_W, w), min(MAX_DLG_H, h))
        except (tk.TclError, ValueError):
            pass

    def _on_destroy(event):
        if event.widget is not win or saved[0]:
            return
        saved[0] = True
        if getattr(win, "_skip_size_save", False):
            return
        if not app.settings.get("remember_dialog_sizes", True):
            return
        if last_size[0] is None:
            return
        nw, nh = last_size[0]
        if app.settings.get(w_key) != nw or app.settings.get(h_key) != nh:
            app.settings[w_key] = nw
            app.settings[h_key] = nh
            save_settings(app.settings)

    try:
        win.bind("<Configure>", _on_configure, add="+")
        win.bind("<Destroy>", _on_destroy, add="+")
    except tk.TclError:
        pass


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
    dialog_key: str | None = None,
) -> tuple[int, int, int, int]:
    """Zentriert ein Toplevel sicher (inkl. deiconify + <Map>-Guard) und fokussiert es."""
    if dialog_key and app is not None:
        rw, rh = resolve_dialog_size(win, app, dialog_key, width, height)
        if width is None:
            width = rw
        if height is None:
            height = rh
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

    if dialog_key and app is not None:
        attach_dialog_size_memory(win, app, dialog_key)

    focus_after_map(win, focus_widget or win)
    return geom
