# -*- coding: utf-8 -*-
"""
lexicon.py – Lexikon-Anbindung (Wikipedia & Wiktionary, DE/EN) im Theme-Fenster (3.0.0).

Zweck:     Schlägt das markierte Wort (oder das Wort unter dem Cursor) asynchron
           bei Wikipedia oder Wiktionary nach, mit sauberem Offline-Timeout und
           „Im Browser weiterlesen“-Button im bevorzugten Browser.
Schnittstelle:
    LexiconError
    extract_word_at_cursor(text_widget) -> str
    lookup_term(term, source="wikipedia", lang="de", timeout=5, opener=None) -> dict
    lookup_in_editor(app, opener=None)
Benutzt von: v3_wiring.py, menus_v3.py, command_palette.py.
"""

import json
import re
import socket
import threading
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
from tkinter import messagebox

from . import VERSION
from .window_utils import focus_after_map, style_toplevel
from .i18n import get_language, tr
from .links import open_url_in_browser
from .settings_tabs import style_btn

_WORD_RE = re.compile(r"[\wÄÖÜäöüß-]+")
_HTML_TAG_RE = re.compile(r"<[^>]+>")


class LexiconError(Exception):
    """Fehler beim Nachschlagen im Lexikon (nicht gefunden, offline, Timeout)."""


def extract_word_at_cursor(text_widget: tk.Text) -> str:
    """Liefert die Markierung (erste Zeile, max 80 Zeichen) oder das Wort unter dem Cursor."""
    try:
        sel = text_widget.get("sel.first", "sel.last").strip()
        if sel:
            return sel.splitlines()[0].strip()[:80]
    except tk.TclError:
        pass
    try:
        idx = text_widget.index("insert")
        lineno, col = (int(x) for x in idx.split("."))
        line = text_widget.get(f"{lineno}.0", f"{lineno}.end")
    except (tk.TclError, ValueError):
        return ""
    for m in _WORD_RE.finditer(line):
        if m.start() <= col <= m.end():
            return m.group(0)
    return ""


def _resolve_lang(setting_lang: str) -> str:
    if setting_lang in ("de", "en"):
        return setting_lang
    return "en" if get_language() == "en" else "de"


def _fetch_json(url: str, timeout: int, opener=None) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"FederCode/{VERSION} (Lexicon Lookup; stdlib)",
            "Accept": "application/json",
        },
    )
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            raise LexiconError(tr("Kein Lexikon-Eintrag gefunden.")) from err
        raise LexiconError(tr("Lexikon-Anfrage fehlgeschlagen (HTTP {code}).", code=err.code)) from err
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as err:
        reason = getattr(err, "reason", err)
        raise LexiconError(tr("Lexikon nicht erreichbar (offline oder Timeout): {err}", err=reason)) from err
    try:
        return json.loads(raw)
    except ValueError as err:
        raise LexiconError(tr("Ungültige Antwort vom Lexikon-Server.")) from err


def lookup_term(term: str, source: str = "wikipedia", lang: str = "auto",
                timeout: int = 5, opener=None) -> dict:
    """Schlägt einen Begriff bei Wikipedia oder Wiktionary nach."""
    cleaned = (term or "").strip()
    if not cleaned:
        raise LexiconError(tr("Kein Wort zum Nachschlagen ausgewählt."))
    use_lang = _resolve_lang(lang)
    quoted = urllib.parse.quote(cleaned.replace(" ", "_"), safe="")

    if source == "wiktionary":
        url = (f"https://{use_lang}.wiktionary.org/w/api.php?"
               f"action=query&prop=extracts&exintro=1&explaintext=1&redirects=1"
               f"&format=json&titles={urllib.parse.quote(cleaned)}")
        data = _fetch_json(url, timeout=timeout, opener=opener)
        pages = ((data.get("query") or {}).get("pages") or {})
        page = next(iter(pages.values()), {}) if isinstance(pages, dict) else {}
        if not page or "missing" in page:
            raise LexiconError(tr("Kein Wiktionary-Eintrag für „{term}“ gefunden.", term=cleaned))
        extract = (page.get("extract") or "").strip()
        if not extract:
            raise LexiconError(tr("Kein Auszug für „{term}“ verfügbar.", term=cleaned))
        page_url = f"https://{use_lang}.wiktionary.org/wiki/{quoted}"
        return {
            "title": page.get("title") or cleaned,
            "extract": extract[:2000],
            "url": page_url,
            "source": "Wiktionary",
            "lang": use_lang.upper(),
        }

    # Standard: Wikipedia REST Summary API
    url = f"https://{use_lang}.wikipedia.org/api/rest_v1/page/summary/{quoted}"
    data = _fetch_json(url, timeout=timeout, opener=opener)
    extract = (data.get("extract") or "").strip()
    if not extract and data.get("extract_html"):
        extract = _HTML_TAG_RE.sub("", data["extract_html"]).strip()
    if not extract:
        raise LexiconError(tr("Kein Wikipedia-Eintrag für „{term}“ gefunden.", term=cleaned))
    page_url = (((data.get("content_urls") or {}).get("desktop") or {}).get("page")
                or f"https://{use_lang}.wikipedia.org/wiki/{quoted}")
    return {
        "title": data.get("title") or cleaned,
        "extract": extract[:2000],
        "url": page_url,
        "source": "Wikipedia",
        "lang": use_lang.upper(),
    }


def _show_lexicon_dialog(app, entry: dict) -> tk.Toplevel:
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(f"{tr('Lexikon')} – {entry['title']} ({entry['source']} {entry['lang']})")
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("560x340")
    win.minsize(380, 220)

    tk.Label(
        win, text=f"{entry['title']}  ({entry['source']} {entry['lang']})",
        bg=c["panel_bg"], fg=c["fg"], font=(app.editor_font.actual("family"), 12, "bold"),
        anchor="w",
    ).pack(fill="x", padx=12, pady=(10, 4))

    box = tk.Text(
        win, wrap="word", bg=c["bg"], fg=c["fg"],
        selectbackground=c["select_bg"], selectforeground=c["select_fg"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
        font=app.editor_font,
    )
    box.insert("1.0", entry["extract"])
    box.configure(state="disabled")
    box.pack(fill="both", expand=True, padx=12, pady=4)

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")

    def _open_browser():
        open_url_in_browser(
            entry["url"],
            app.settings.get("preferred_browser", "system"),
            app.settings.get("custom_browser_path", ""),
        )

    def _copy():
        app.root.clipboard_clear()
        app.root.clipboard_append(entry["extract"])
        app.statusbar.show_message(tr("Lexikon-Text kopiert."))

    for text, cmd, right in (
        (tr("Im Browser weiterlesen"), _open_browser, False),
        (tr("Kopieren"), _copy, False),
        (tr("Schließen"), win.destroy, True),
    ):
        b = tk.Button(bar, text=text, command=cmd)
        style_btn(b, c)
        b.pack(side="right" if right else "left", padx=4)

    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, focus_widget=win)
    return win


def lookup_in_editor(app, opener=None):
    """Schlägt das markierte Wort / Wort unter dem Cursor asynchron nach."""
    if not app.settings.get("lexicon_enabled", True):
        app.statusbar.show_message(tr("Lexikon-Anbindung ist in den Einstellungen deaktiviert."))
        return
    term = extract_word_at_cursor(app.text)
    if not term:
        app.statusbar.show_message(tr("Kein Wort unter dem Cursor oder markiert."))
        return
    source = app.settings.get("lexicon_source", "wikipedia")
    lang = app.settings.get("lexicon_lang", "auto")
    app.statusbar.show_message(tr("Schlage „{term}“ im Lexikon nach …", term=term))

    def _worker():
        try:
            entry = lookup_term(term, source=source, lang=lang, timeout=5, opener=opener)
            err = None
        except LexiconError as exc:
            entry, err = None, str(exc)

        def _done():
            if not app.root.winfo_exists():
                return
            if err:
                app.statusbar.show_message(err)
                messagebox.showinfo(tr("Lexikon"), err, parent=app.root)
            else:
                app.statusbar.show_message(tr("Lexikon-Eintrag geladen: {title}", title=entry["title"]))
                _show_lexicon_dialog(app, entry)

        try:
            app.root.after(0, _done)
        except tk.TclError:
            pass

    threading.Thread(target=_worker, daemon=True).start()
