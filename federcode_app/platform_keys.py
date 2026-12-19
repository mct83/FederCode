# -*- coding: utf-8 -*-
"""
platform_keys.py – Unterschiede zwischen Windows, macOS und Linux an EINER Stelle.

Zweck:     Ohne GUI testbar. Auf dem Mac heißt die Strg-Taste für Kürzel „Command“ (⌘),
           Menü-Kürzel werden dort anders geschrieben, Schriften heißen anders und
           die Einstellungen liegen in einem anderen Ordner.
Schnittstelle (plat = sys.platform, z. B. "win32", "darwin", "linux"):
    IS_WIN, IS_MAC                     – für das laufende System
    key_seq("<Control-s>", plat)       -> "<Command-s>" auf dem Mac, sonst unverändert
    accel("Strg+Umschalt+S", plat)     -> Menütext: "Command-Shift-S" auf dem Mac
                                          (Tk zeigt daraus ⌘⇧S), sonst unverändert
    mod_label(plat)                    -> "Strg" bzw. "⌘" (für Hilfetexte)
    font_candidates(plat)              -> Festbreiten-Schriften in Wunsch-Reihenfolge
    default_font(plat), default_font_size(plat)
    config_dir(plat, env, home)        -> Ordner für settings.json
Benutzt von: menus.py, editor_widget.py, app.py, settings.py, dialogs.py, diff_window.py
"""

import os
import sys
from pathlib import Path

from .i18n import keys_text

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

# Deutsche Tastennamen im Menü -> Tk-Namen auf dem Mac
_MAC_WORDS = {"Strg": "Command", "Umschalt": "Shift", "Alt": "Option"}


def key_seq(seq: str, plat: str = sys.platform) -> str:
    """Tk-Tastenfolge für das System. Nur „Control-“ wird auf dem Mac zu „Command-“."""
    if plat == "darwin":
        return seq.replace("<Control-", "<Command-").replace("-Control-", "-Command-")
    return seq


def accel(label: str, plat: str = sys.platform) -> str:
    """Kürzel-Text im Menü. Windows/Linux: unverändert („Strg+O“).
    Mac: „Command-O“, „Command-Shift-S“, „Command-+“ – Tk macht daraus ⌘-Symbole."""
    if plat != "darwin" or not label:
        return keys_text(label)   # Englisch: „Ctrl+O“, „Shift+F3“
    parts = label.split("+")
    if label.endswith("++"):          # „Strg++“ = Strg und Plus-Taste
        parts = parts[:-2] + ["+"]
    return "-".join(_MAC_WORDS.get(p, p) for p in parts if p != "")


def mod_label(plat: str = sys.platform) -> str:
    return "⌘" if plat == "darwin" else keys_text("Strg+")[:-1]


def mac_symbols(text: str) -> str:
    """Text mit Tastenangaben auf Mac-Symbole umstellen (Strg+/Ctrl+ -> ⌘, Umschalt+/Shift+ -> ⇧,
    Alt+ bleibt)."""
    for old in ("Strg+", "Ctrl+"):
        text = text.replace(old, "⌘")
    for old in ("Umschalt+", "Shift+"):
        text = text.replace(old, "⇧")
    return text


def font_candidates(plat: str = sys.platform) -> tuple:
    if plat == "darwin":
        return ("SF Mono", "Menlo", "Monaco", "Courier New")
    if plat == "win32":
        return ("Consolas", "Cascadia Mono", "Lucida Console", "Courier New")
    return ("DejaVu Sans Mono", "Liberation Mono", "Noto Sans Mono", "Monospace")


def default_font(plat: str = sys.platform) -> str:
    # Menlo ist auf jedem Mac installiert; SF Mono nur, wenn nachinstalliert.
    return "Menlo" if plat == "darwin" else font_candidates(plat)[0]


def default_font_size(plat: str = sys.platform) -> int:
    return 13 if plat == "darwin" else 11   # Mac-Punkte wirken kleiner


def pick_font(wanted: str, available, plat: str = sys.platform):
    """Gewünschte Schrift, sonst die erste vorhandene aus font_candidates(), sonst None."""
    names = set(available)
    if wanted in names:
        return wanted
    for name in font_candidates(plat):
        if name in names:
            return name
    return None


def config_dir(plat: str = sys.platform, env=None, home=None) -> Path:
    """Windows: %APPDATA%; Mac: ~/Library/Application Support; Linux: ~/.config.
    Ist APPDATA gesetzt, gilt es überall (so arbeiten auch die Tests)."""
    env = os.environ if env is None else env
    home = Path(home) if home else Path.home()
    if env.get("APPDATA"):
        return Path(env["APPDATA"])
    if plat == "darwin":
        return home / "Library" / "Application Support"
    if plat == "win32":
        return home
    return Path(env.get("XDG_CONFIG_HOME") or home / ".config")
