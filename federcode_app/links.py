# -*- coding: utf-8 -*-
"""
links.py – Web-Link-Erkennung im Editor und Öffnen im bevorzugten Browser (3.0.0).

Zweck:     Erkennt http://, https:// und www.-URLs im Text, markiert sie dezent
           unterstrichen im aktuellen Theme und öffnet sie per Strg+Klick oder
           Rechtsklick im gewählten Browser (System, Edge, Chrome, Firefox, Brave, Custom).
Schnittstelle:
    LINK_TAG, BROWSER_LABELS
    find_urls(text) -> list[(start, end, url)]
    normalize_url(url) -> str
    resolve_browser_command(preferred, custom_path="") -> list[str] | None
    open_url_in_browser(url, preferred="system", custom_path="") -> bool
    highlight_links(text_widget, enabled=True) -> int
    url_at_index(text_widget, index) -> str | None
Benutzt von: v3_wiring.py, lexicon.py, menus_v3.py, settings_tab_v3.py.
"""

import os
import re
import shutil
import subprocess
import sys
import tkinter as tk
import webbrowser

from .i18n import N_

LINK_TAG = "web_link"

URL_RE = re.compile(
    r"(?<!\w)(?:https?://[^\s<>\"'\\]+|www\.[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s<>\"'\\]*)?)"
)

_TRAILING_PUNCT = ".,;:!?)]}>\"'"

BROWSER_LABELS = {
    "system": N_("System-Standard"),
    "edge": N_("Microsoft Edge"),
    "chrome": N_("Google Chrome"),
    "firefox": N_("Mozilla Firefox"),
    "brave": N_("Brave"),
    "custom": N_("Eigener Browser-Pfad"),
}

_WIN_CANDIDATES = {
    "edge": [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
    "firefox": [
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
    ],
    "brave": [
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
    ],
}

_UNIX_BINARIES = {
    "edge": ("microsoft-edge", "microsoft-edge-stable", "msedge"),
    "chrome": ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"),
    "firefox": ("firefox",),
    "brave": ("brave-browser", "brave"),
}


def normalize_url(url: str) -> str:
    """Ergänzt https:// bei www.-Links."""
    cleaned = (url or "").strip()
    if cleaned.lower().startswith("www."):
        return "https://" + cleaned
    return cleaned


def find_urls(text: str) -> list[tuple[int, int, str]]:
    """Findet alle URLs im Text und gibt (start, end, bereinigte_url) zurück."""
    results = []
    for m in URL_RE.finditer(text or ""):
        raw = m.group(0)
        end = m.end()
        while raw and raw[-1] in _TRAILING_PUNCT:
            if raw[-1] == ")" and raw.count("(") >= raw.count(")"):
                break
            raw = raw[:-1]
            end -= 1
        if len(raw) >= 6:
            results.append((m.start(), end, raw))
    return results


def resolve_browser_command(preferred: str, custom_path: str = "") -> list[str] | None:
    """Liefert den Startbefehl für den gewählten Browser oder None für System-Standard."""
    if preferred == "system":
        return None
    if preferred == "custom":
        cp = (custom_path or "").strip()
        if cp and (os.path.isfile(cp) or shutil.which(cp)):
            return [cp]
        return None
    if sys.platform == "win32":
        for cand in _WIN_CANDIDATES.get(preferred, ()):
            if os.path.isfile(cand):
                return [cand]
    for name in _UNIX_BINARIES.get(preferred, ()):
        found = shutil.which(name)
        if found:
            return [found]
    return None


def open_url_in_browser(url: str, preferred: str = "system", custom_path: str = "") -> bool:
    """Öffnet eine URL im bevorzugten Browser (Fallback: System-Standard)."""
    target = normalize_url(url)
    if not target.startswith(("http://", "https://")):
        return False
    cmd = resolve_browser_command(preferred, custom_path)
    if cmd:
        try:
            subprocess.Popen(cmd + [target])
            return True
        except OSError:
            pass
    try:
        return bool(webbrowser.open(target))
    except Exception:
        return False


def highlight_links(text_widget: tk.Text, enabled: bool = True) -> int:
    """Markiert Web-Links im Text-Widget (bei großen Dateien nur im sichtbaren Bereich)."""
    text_widget.tag_remove(LINK_TAG, "1.0", "end")
    if not enabled:
        return 0
    total_lines = int(text_widget.index("end-1c").split(".")[0])
    if total_lines > 400:
        vis_first = int(text_widget.index("@0,0").split(".")[0])
        h = max(1, int(text_widget.winfo_height()))
        vis_last = int(text_widget.index(f"@0,{h}").split(".")[0])
        first_ln = max(1, vis_first - 120)
        last_ln = min(total_lines, vis_last + 120)
        content = text_widget.get(f"{first_ln}.0", f"{last_ln}.0 lineend")
    else:
        first_ln = 1
        content = text_widget.get("1.0", "end-1c")
    if "http" not in content and "www." not in content:
        return 0
    count = 0
    for lineno, line in enumerate(content.splitlines(), first_ln):
        if len(line) > 4000 or ("http" not in line and "www." not in line):
            continue
        for start, end, _url in find_urls(line):
            text_widget.tag_add(LINK_TAG, f"{lineno}.{start}", f"{lineno}.{end}")
            count += 1
    return count


def url_at_index(text_widget: tk.Text, index: str) -> str | None:
    """Gibt die normalisierte URL an der Tk-Textposition zurück oder None."""
    try:
        idx = text_widget.index(index)
        lineno, col = (int(x) for x in idx.split("."))
        line = text_widget.get(f"{lineno}.0", f"{lineno}.end")
    except (tk.TclError, ValueError):
        return None
    for start, end, raw in find_urls(line):
        if start <= col <= end:
            return normalize_url(raw)
    return None
