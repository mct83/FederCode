# -*- coding: utf-8 -*-
"""
emoji_picker.py – Themegestylte Emoji-Auswahl mit DE/EN-Suche & Verlauf (3.0.0).

Zweck:     Bietet schnelles Einfügen von Emojis am Cursor über 6 Kategorien,
           Live-Suche mit deutschen und englischen Suchbegriffen sowie einen
           persistenten Abschnitt „Zuletzt verwendet“ (settings["recent_emojis"]).
Schnittstelle:
    EMOJI_CATEGORIES, EMOJI_CATALOG
    search_emojis(query="", category=None) -> list[(emoji, keywords)]
    record_recent_emoji(settings, emoji) -> list[str]
    open_emoji_picker(app) -> tk.Toplevel
Benutzt von: v3_wiring.py, menus_v3.py, command_palette.py.
"""

import tkinter as tk

from .window_utils import focus_after_map, style_toplevel
from .i18n import N_, tr
from .settings import save_settings
from .settings_tabs import style_btn

EMOJI_CATEGORIES = (
    ("all", N_("Alle")),
    ("smileys", N_("Smileys")),
    ("gestures", N_("Gesten")),
    ("tech", N_("Technik & Code")),
    ("office", N_("Büro & Notizen")),
    ("symbols", N_("Symbole")),
    ("nature", N_("Natur & Essen")),
)

# (Kategorie, Emoji, deutsche & englische Suchbegriffe)
EMOJI_CATALOG = (
    # Smileys
    ("smileys", "😀", "grinsen lachen freude grin smile happy"),
    ("smileys", "😊", "lächeln freundlich nett blush smile warm"),
    ("smileys", "😂", "lachen tränen lustig joy laugh lol"),
    ("smileys", "😍", "verliebt herz augen love heart eyes"),
    ("smileys", "🤔", "nachdenken grübeln überlegen think hmm"),
    ("smileys", "😎", "cool sonnenbrille sunglasses"),
    ("smileys", "🥳", "party feiern geburtstag celebrate"),
    ("smileys", "😢", "traurig weinen träne sad cry"),
    ("smileys", "😡", "wütend sauer ärger angry mad"),
    ("smileys", "😴", "müde schlafen sleep tired"),
    ("smileys", "🤯", "erstaunt kopf explodiert mind blown"),
    ("smileys", "🙏", "danke bitte beten thanks please pray"),
    # Gesten
    ("gestures", "👍", "daumen hoch gut ok super thumbs up"),
    ("gestures", "👎", "daumen runter schlecht thumbs down"),
    ("gestures", "👋", "winken hallo tschüss wave hello bye"),
    ("gestures", "👏", "klatschen applaus bravo clap"),
    ("gestures", "🤝", "handschlag deal einig handshake"),
    ("gestures", "✌️", "frieden sieg peace victory"),
    ("gestures", "💪", "stark muskel kraft strong muscle"),
    ("gestures", "👌", "ok perfekt genau okay perfect"),
    ("gestures", "🤞", "daumen drücken glück fingers crossed luck"),
    ("gestures", "☝️", "hinweis zeigefinger achtung point up"),
    # Technik & Code
    ("tech", "💻", "laptop computer code programmieren"),
    ("tech", "🖥️", "desktop monitor bildschirm pc"),
    ("tech", "⌨️", "tastatur tippen keyboard"),
    ("tech", "🐛", "bug fehler käfer debug"),
    ("tech", "🔧", "werkzeug schraubenschlüssel fix wrench tool"),
    ("tech", "⚙️", "zahnrad einstellungen config gear settings"),
    ("tech", "🚀", "rakete start release deploy rocket launch"),
    ("tech", "🔌", "stecker plugin anschluss plug"),
    ("tech", "🤖", "roboter ki ai bot"),
    ("tech", "📡", "antenne netzwerk signal api mcp"),
    ("tech", "🔒", "schloss sicherheit gesperrt lock security"),
    ("tech", "🔑", "schlüssel api key passwort"),
    ("tech", "📦", "paket build release package box"),
    ("tech", "🧪", "test labor experiment tube"),
    ("tech", "⚡", "blitz schnell energie fast zap"),
    ("tech", "🔥", "feuer heiß top fire hot"),
    # Büro & Notizen
    ("office", "📝", "notiz schreiben bearbeiten memo note edit"),
    ("office", "📄", "dokument datei seite file page doc"),
    ("office", "📁", "ordner verzeichnis folder dir"),
    ("office", "📌", "pin anheften wichtig pushpin"),
    ("office", "📎", "büroklammer anhang paperclip attach"),
    ("office", "📅", "kalender datum termin calendar date"),
    ("office", "⏰", "wecker zeit erinnerung alarm clock time"),
    ("office", "✅", "haken erledigt ok grün check done"),
    ("office", "❌", "kreuz fehler nein abbrechen cross error"),
    ("office", "⚠️", "warnung achtung vorsicht warning alert"),
    ("office", "ℹ️", "info hinweis information"),
    ("office", "💡", "idee glühbirne tipp idea bulb tip"),
    ("office", "🔍", "lupe suchen finden search find"),
    ("office", "📊", "diagramm statistik chart stats"),
    ("office", "✏️", "bleistift bearbeiten pencil edit"),
    ("office", "🔖", "lesezeichen bookmark"),
    # Symbole
    ("symbols", "❤️", "herz liebe rot heart love red"),
    ("symbols", "⭐", "stern favorit bewertung star favorite"),
    ("symbols", "✨", "funkeln neu magie sparkles new"),
    ("symbols", "🎉", "konfetti erfolg party tada"),
    ("symbols", "🎯", "ziel treffer fokus target goal"),
    ("symbols", "🏆", "pokal gewinner sieg trophy win"),
    ("symbols", "🔔", "glocke benachrichtigung bell notify"),
    ("symbols", "💬", "sprechblase chat nachricht comment"),
    ("symbols", "🔗", "link kette url verknüpfung chain"),
    ("symbols", "➡️", "pfeil rechts weiter arrow right"),
    ("symbols", "⬆️", "pfeil hoch arrow up"),
    ("symbols", "⬇️", "pfeil runter arrow down"),
    ("symbols", "🔄", "neu laden aktualisieren reload sync"),
    ("symbols", "➕", "plus hinzufügen add"),
    ("symbols", "➖", "minus entfernen remove"),
    # Natur & Essen
    ("nature", "☀️", "sonne sommer hell sun"),
    ("nature", "🌙", "mond nacht dunkel moon night"),
    ("nature", "🌈", "regenbogen farben rainbow"),
    ("nature", "🌧️", "regen wolke wetter rain"),
    ("nature", "❄️", "schnee kalt winter snow cold"),
    ("nature", "🌱", "pflanze keimling neu plant sprout"),
    ("nature", "🌳", "baum natur wald tree nature"),
    ("nature", "☕", "kaffee pause tasse coffee break"),
    ("nature", "🍕", "pizza essen food"),
    ("nature", "🍎", "apfel obst apple fruit"),
    ("nature", "🎂", "kuchen torte geburtstag cake"),
    ("nature", "🎵", "musik note ton music"),
)


def search_emojis(query: str = "", category: str | None = None) -> list[tuple[str, str]]:
    """Filtert Emojis nach Kategorie und DE/EN-Suchbegriffen."""
    tokens = [t.lower() for t in (query or "").split() if t.strip()]
    cat = None if not category or category == "all" else category
    out = []
    for e_cat, emo, kw in EMOJI_CATALOG:
        if cat and e_cat != cat:
            continue
        if tokens:
            hay = f"{emo} {kw}".lower()
            if not all(t in hay for t in tokens):
                continue
        out.append((emo, kw))
    return out


def record_recent_emoji(settings: dict, emoji: str, max_count: int = 24) -> list[str]:
    """Speichert ein genutztes Emoji vorne in settings['recent_emojis']."""
    cur = [e for e in (settings.get("recent_emojis") or []) if isinstance(e, str) and e != emoji]
    updated = [emoji] + cur[: max_count - 1]
    settings["recent_emojis"] = updated
    return updated


def open_emoji_picker(app) -> tk.Toplevel:
    """Öffnet den themegestylten Emoji-Auswahl-Dialog."""
    c = app.c
    win = tk.Toplevel(app.root)
    win.title(tr("Emoji einfügen"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("500x400")
    win.minsize(420, 320)

    active_cat = ["all"]
    v_query = tk.StringVar()

    top = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=8)
    top.pack(fill="x")
    tk.Label(top, text=tr("Suche (DE/EN):"), bg=c["panel_bg"], fg=c["panel_fg"]).pack(side="left")
    ent = tk.Entry(
        top, textvariable=v_query, bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        highlightthickness=1, highlightbackground=c["border"], relief="flat",
    )
    ent.pack(side="left", fill="x", expand=True, padx=(8, 0))

    cat_bar = tk.Frame(win, bg=c["panel_bg"], padx=10)
    cat_bar.pack(fill="x")

    recent_frame = tk.Frame(win, bg=c["panel_bg"], padx=10, pady=4)
    recent_frame.pack(fill="x")

    grid_frame = tk.Frame(win, bg=c["bg"], padx=8, pady=8, highlightthickness=1,
                          highlightbackground=c["border"])
    grid_frame.pack(fill="both", expand=True, padx=10, pady=(4, 10))

    def _insert(emo: str):
        if app.read_only:
            app.statusbar.show_message(tr("Schreibgeschützt – Einfügen nicht möglich."))
            return
        with app.editor.undo_block():
            if app.text.tag_ranges("sel"):
                app.text.mark_set("insert", "sel.first")
                app.text.delete("sel.first", "sel.last")
            app.text.insert("insert", emo)
        record_recent_emoji(app.settings, emo)
        save_settings(app.settings)
        app.text.see("insert")
        win.destroy()

    def _rebuild_recent():
        for w in recent_frame.winfo_children():
            w.destroy()
        rec = app.settings.get("recent_emojis") or []
        if not rec:
            return
        tk.Label(recent_frame, text=tr("Zuletzt:"), bg=c["panel_bg"], fg=c["panel_fg"]).pack(side="left", padx=(0, 6))
        for emo in rec[:10]:
            b = tk.Button(recent_frame, text=emo, width=2, command=lambda e=emo: _insert(e))
            style_btn(b, c)
            b.pack(side="left", padx=1)

    def _rebuild_grid(*_):
        for w in grid_frame.winfo_children():
            w.destroy()
        matches = search_emojis(v_query.get(), active_cat[0])
        if not matches:
            tk.Label(grid_frame, text=tr("Keine passenden Emojis gefunden."),
                     bg=c["bg"], fg=c["fg"]).pack(pady=16)
            return
        cols = 9
        for idx, (emo, _kw) in enumerate(matches[:63]):
            b = tk.Button(grid_frame, text=emo, width=3, command=lambda e=emo: _insert(e))
            style_btn(b, c)
            b.grid(row=idx // cols, column=idx % cols, padx=2, pady=2)

    for key, label_key in EMOJI_CATEGORIES:
        b = tk.Button(cat_bar, text=tr(label_key),
                      command=lambda k=key: (active_cat.__setitem__(0, k), _rebuild_grid()))
        style_btn(b, c)
        b.pack(side="left", padx=2, pady=2)

    v_query.trace_add("write", _rebuild_grid)
    _rebuild_recent()
    _rebuild_grid()
    win.bind("<Escape>", lambda e: win.destroy())
    style_toplevel(win, app=app, focus_widget=ent)
    return win
