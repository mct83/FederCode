# -*- coding: utf-8 -*-
"""
dragdrop_win.py – Dateien aus dem Windows-Explorer ins Fenster ziehen.

Nur Windows, ohne Zusatzbibliotheken (ctypes). Auf anderen Systemen passiert nichts.
Technik: Das Fenster meldet sich mit DragAcceptFiles an; die Fensterprozedur
wird „unterklassiert“, um die Nachricht WM_DROPFILES abzufangen.
Gegenüber 1.4.1 korrigiert: Rückgabetyp LRESULT ist auf 64-Bit-Windows 64 Bit
groß (vorher c_long = 32 Bit), und lange Pfade (> 260 Zeichen) werden
vollständig gelesen.

Schnittstelle:
    enable_file_drop(root, callback) -> bool
        callback(liste_der_pfade) wird im Tk-Hauptthread aufgerufen.
        Die Rückfrage bei ungespeicherten Änderungen macht der callback
        (file_actions.open_dropped).
"""

import sys

_keep_alive = []  # Referenzen festhalten, sonst räumt Python die Callback-Funktion weg


def enable_file_drop(root, callback) -> bool:
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        from ctypes import wintypes

        WM_DROPFILES = 0x0233
        GWLP_WNDPROC = -4
        LRESULT = ctypes.c_ssize_t
        user32, shell32 = ctypes.windll.user32, ctypes.windll.shell32
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, ctypes.c_uint,
                                     wintypes.WPARAM, wintypes.LPARAM)
        user32.CallWindowProcW.restype = LRESULT
        user32.CallWindowProcW.argtypes = [ctypes.c_void_p, wintypes.HWND, ctypes.c_uint,
                                           wintypes.WPARAM, wintypes.LPARAM]
        user32.SetWindowLongPtrW.restype = ctypes.c_void_p
        user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
        shell32.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
        shell32.DragQueryFileW.restype = ctypes.c_uint
        shell32.DragQueryFileW.argtypes = [wintypes.HANDLE, ctypes.c_uint,
                                           wintypes.LPWSTR, ctypes.c_uint]
        shell32.DragFinish.argtypes = [wintypes.HANDLE]

        hwnd = wintypes.HWND(int(root.winfo_id()))
        shell32.DragAcceptFiles(hwnd, True)
        state = {}

        def wnd_proc(h, msg, wp, lp):
            if msg == WM_DROPFILES:
                paths = []
                try:
                    count = shell32.DragQueryFileW(wp, 0xFFFFFFFF, None, 0)
                    for i in range(count):
                        length = shell32.DragQueryFileW(wp, i, None, 0) + 1
                        buf = ctypes.create_unicode_buffer(length)
                        shell32.DragQueryFileW(wp, i, buf, length)
                        paths.append(buf.value)
                finally:
                    shell32.DragFinish(wp)
                if paths:
                    root.after(10, lambda ps=paths: callback(ps))
                return 0
            return user32.CallWindowProcW(state["orig"], h, msg, wp, lp)

        proc = WNDPROC(wnd_proc)
        _keep_alive.append(proc)
        state["orig"] = user32.SetWindowLongPtrW(
            hwnd, GWLP_WNDPROC, ctypes.cast(proc, ctypes.c_void_p).value)
        return True
    except Exception:
        return False  # Drag & Drop ist optional – die App läuft auch ohne
