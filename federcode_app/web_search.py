# -*- coding: utf-8 -*-
"""
web_search.py – Markierten Text online suchen (konfigurierbare Suchmaschine, 3.4.0).

Zweck:     Baut Such-URLs für Google (Standard), DuckDuckGo, Bing, Ecosia, Startpage
           oder eine benutzerdefinierte URL-Vorlage und öffnet sie im bevorzugten Browser.
Schnittstelle:
    SEARCH_ENGINE_ORDER, SEARCH_ENGINE_LABELS, SEARCH_ENGINE_TEMPLATES
    build_search_url(query, engine="google", custom_template="") -> str
    search_engine_short_name(engine) -> str
    get_search_query(app) -> str
    search_online(app, opener=None) -> str | None
Benutzt von: v34_wiring.py, menus_v3.py, menus_v33.py, settings_tab_v3.py, settings_v34.py.
"""

import tkinter as tk
import urllib.parse

from .i18n import N_, tr
from .links import open_url_in_browser

SEARCH_ENGINE_ORDER = ("google", "duckduckgo", "bing", "ecosia", "startpage", "custom")

SEARCH_ENGINE_LABELS = {
    "google": N_("Google (google.com)"),
    "duckduckgo": N_("DuckDuckGo (duckduckgo.com)"),
    "bing": N_("Bing (bing.com)"),
    "ecosia": N_("Ecosia (ecosia.org)"),
    "startpage": N_("Startpage (startpage.com)"),
    "custom": N_("Benutzerdefiniert"),
}

SEARCH_ENGINE_SHORT = {
    "google": "Google",
    "duckduckgo": "DuckDuckGo",
    "bing": "Bing",
    "ecosia": "Ecosia",
    "startpage": "Startpage",
    "custom": N_("Benutzerdefiniert"),
}

SEARCH_ENGINE_TEMPLATES = {
    "google": "https://www.google.com/search?q={query}",
    "duckduckgo": "https://duckduckgo.com/?q={query}",
    "bing": "https://www.bing.com/search?q={query}",
    "ecosia": "https://www.ecosia.org/search?q={query}",
    "startpage": "https://www.startpage.com/do/search?q={query}",
    "custom": "https://www.google.com/search?q={query}",
}


def search_engine_short_name(engine: str) -> str:
    """Kurzer Anzeigename der Suchmaschine für das Kontextmenü."""
    key = engine if engine in SEARCH_ENGINE_SHORT else "google"
    raw = SEARCH_ENGINE_SHORT[key]
    return tr(raw) if key == "custom" else raw


def build_search_url(query: str, engine: str = "google", custom_template: str = "") -> str:
    """Baut eine sicher URL-kodierte Such-URL für die gewählte Suchmaschine."""
    clean = " ".join((query or "").split())
    if not clean:
        return ""
    encoded = urllib.parse.quote_plus(clean)
    if engine == "custom":
        tmpl = (custom_template or "").strip() or SEARCH_ENGINE_TEMPLATES["google"]
    else:
        tmpl = SEARCH_ENGINE_TEMPLATES.get(engine, SEARCH_ENGINE_TEMPLATES["google"])
    if not tmpl.startswith(("http://", "https://")):
        tmpl = "https://" + tmpl.lstrip("/")
    if "{query}" in tmpl:
        return tmpl.replace("{query}", encoded)
    sep = "&" if "?" in tmpl else "?"
    return f"{tmpl}{sep}q={encoded}"


def get_search_query(app) -> str:
    """Liefert den markierten Text oder das Wort unter dem Cursor."""
    try:
        sel = app.text.get("sel.first", "sel.last").strip()
        if sel:
            return sel[:500]
    except tk.TclError:
        pass
    try:
        word = app.text.get("insert wordstart", "insert wordend").strip()
        if word:
            return word[:500]
    except tk.TclError:
        pass
    return ""


def search_online(app, opener=None) -> str | None:
    """Sucht den markierten Text (oder das Wort unter dem Cursor) online."""
    query = get_search_query(app)
    if not query:
        app.statusbar.show_message(tr("Bitte zuerst Text markieren oder Cursor auf ein Wort setzen."))
        return None
    engine = app.settings.get("web_search_engine", "google")
    custom = app.settings.get("web_search_custom_url", "")
    url = build_search_url(query, engine=engine, custom_template=custom)
    if not url:
        return None
    if opener is not None:
        ok = bool(opener(url))
    else:
        ok = open_url_in_browser(url, app.settings.get("preferred_browser", "system"), app.settings.get("custom_browser_path", ""))
    if ok:
        app.statusbar.show_message(tr("Onlinesuche gestartet: {q}", q=query[:60]))
        return url
    app.statusbar.show_message(tr("Browser konnte nicht geöffnet werden."))
    return None
