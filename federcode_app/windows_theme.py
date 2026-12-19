# -*- coding: utf-8 -*-
"""
windows_theme.py – System-Design-Erkennung & native Windows-Titelleiste (3.4.0).

Zweck:     Erkennt unter Windows (Registry AppsUseLightTheme) und macOS (defaults)
           automatisch Hell/Dunkel für das virtuelle Design „system“ und passt auf
           Windows 10/11 die native Fenster-Titelleiste (DWMWA_USE_IMMERSIVE_DARK_MODE)
           passend zum aktiven Theme an (komplett no-op-sicher auf Linux/macOS).
Schnittstelle:
    SYSTEM_THEME_ID, SYSTEM_THEME_LABEL
    detect_system_theme() -> "dark" | "light"
    resolve_theme_name(name) -> str
    apply_windows_titlebar(win, is_dark, enabled=True) -> bool
Benutzt von: themes.py, window_utils.py, v34_wiring.py, settings_tabs.py.
"""

import ctypes
import subprocess
import sys

from .i18n import N_

SYSTEM_THEME_ID = "system"
SYSTEM_THEME_LABEL = N_("Windows-System (Auto)")


def detect_system_theme() -> str:
    """Ermittelt das aktuelle OS-Farbschema ('dark' oder 'light')."""
    if sys.platform == "win32":
        try:
            import winreg  # noqa: PLC0415
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return "light" if int(val) else "dark"
        except OSError:
            return "light"
    if sys.platform == "darwin":
        try:
            proc = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True, text=True, timeout=2, shell=False,
            )
            if proc.returncode == 0 and "dark" in (proc.stdout or "").lower():
                return "dark"
        except (OSError, subprocess.SubprocessError):
            pass
        return "light"
    return "light"


def resolve_theme_name(name: str) -> str:
    """Löst 'system' in 'dark' oder 'light' auf; andere Namen bleiben unverändert."""
    if name == SYSTEM_THEME_ID:
        return detect_system_theme()
    return name


def apply_windows_titlebar(win, is_dark: bool, enabled: bool = True) -> bool:
    """Färbt auf Windows 10/11 die native Titelleiste passend zu Hell/Dunkel."""
    if not enabled or sys.platform != "win32" or win is None:
        return False
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
        value = ctypes.c_int(1 if is_dark else 0)
        dwmapi = ctypes.windll.dwmapi
        for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (Win11/Win10 20H1+ / 1903)
            res = dwmapi.DwmSetWindowAttribute(
                hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)
            )
            if res == 0:
                return True
    except Exception:
        return False
    return False
