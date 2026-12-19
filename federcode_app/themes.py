# -*- coding: utf-8 -*-
"""
themes.py – Farbschemata (Dark, Light, Nord, Sepia, Hoher Kontrast).

Zweck:     Zentrale Farbdaten und Hilfsfunktionen. Jede Farbe hat einen festen Schlüssel.
Schnittstelle:
    THEMES[name][schlüssel] -> Farbwert "#rrggbb"
    THEME_ORDER             -> feste Anzeigereihenfolge der 5 Themes
    THEME_LABELS            -> lokalisierbare Anzeigenamen (N_)
    SYN_TAGS                -> alle Syntax-Tags, die highlight.py setzen darf
    is_dark_theme(name)     -> True für dunkle Themes (dark, nord, high_contrast)
    get_theme(name)         -> Farb-Dict (Fallback: dark)
Benutzt von: editor_widget.py, app.py, findbar.py, statusbar.py, diff_window.py,
             settings_dialog.py, preview_actions.py, spell_actions.py.
"""

from .i18n import N_
from .themes_extra import EXTRA_THEMES
from .windows_theme import SYSTEM_THEME_ID, SYSTEM_THEME_LABEL, resolve_theme_name

# Reihenfolge = Tk-Priorität (spätere Tags liegen oben). Weil highlight.py
# Token nicht überlappend vergibt, spielt die Reihenfolge kaum eine Rolle.
SYN_TAGS = (
    "syn_string", "syn_number", "syn_keyword", "syn_builtin", "syn_comment",
    "syn_key", "syn_attr", "syn_var", "syn_heading", "syn_bold", "syn_italic",
    "syn_code", "syn_link", "syn_quote", "syn_tag", "syn_delim", "syn_header",
    "syn_section", "syn_error", "syn_warn", "syn_info", "syn_debug", "syn_date",
)

THEME_ORDER = ("dark", "light", "nord", "sepia", "high_contrast")

THEME_LABELS = {
    "dark": N_("Dunkel"),
    "light": N_("Hell"),
    "nord": N_("Nord"),
    "sepia": N_("Sepia (Warm)"),
    "high_contrast": N_("Hoher Kontrast"),
}

ALL_THEME_ORDER = (*THEME_ORDER, SYSTEM_THEME_ID)
ALL_THEME_LABELS = {**THEME_LABELS, SYSTEM_THEME_ID: SYSTEM_THEME_LABEL}

DARK_THEMES = frozenset({"dark", "nord", "high_contrast"})

THEMES = {
    "dark": {
        "bg": "#1e1e1e", "fg": "#d4d4d4", "cursor": "#aeafad",
        "select_bg": "#2f5f90", "select_fg": "#ffffff",
        "gutter_bg": "#252526", "gutter_fg": "#858585", "gutter_fg_active": "#e8e8e8",
        "gutter_line": "#6b6b6b", "active_bg": "#303741",
        "status_bg": "#0e639c", "status_fg": "#ffffff",
        "panel_bg": "#252526", "panel_fg": "#d4d4d4", "border": "#4a4a4a",
        "match_bg": "#475569", "match_fg": "#f0cf8a",
        "bad_bracket_bg": "#6e2424", "bad_bracket_fg": "#ff6b6b",
        "active_border": "#3aa0f0", "found_bg": "#6b5800", "trailing_ws": "#5a2222",
        "bookmark_bg": "#243a52", "bookmark_fg": "#3aa0f0",
        "syn_string": "#ce9178", "syn_number": "#b5cea8", "syn_keyword": "#569cd6",
        "syn_builtin": "#4ec9b0", "syn_comment": "#6a9955", "syn_key": "#9cdcfe",
        "syn_attr": "#9cdcfe", "syn_var": "#4fc1ff", "syn_heading": "#6796e6",
        "syn_bold": "#dcdcaa", "syn_italic": "#c586c0", "syn_code": "#d69d85",
        "syn_link": "#3794ff", "syn_quote": "#6a9955", "syn_tag": "#569cd6",
        "syn_delim": "#6e7681", "syn_header": "#dcdcaa", "syn_section": "#c586c0",
        "syn_error": "#f44747", "syn_warn": "#cca700", "syn_info": "#3794ff",
        "syn_debug": "#808080", "syn_date": "#b5cea8",
        # Dateivergleich (diff_window.py)
        "diff_add_bg": "#22472c", "diff_del_bg": "#5a2528", "diff_chg_bg": "#473f1a",
        "diff_add_word": "#2e8b34", "diff_del_word": "#b84040", "diff_empty_bg": "#2f2f2f",
        "diff_num_fg": "#6e7681",
    },
    "light": {
        "bg": "#ffffff", "fg": "#1f1f1f", "cursor": "#000000",
        "select_bg": "#add6ff", "select_fg": "#000000",
        "gutter_bg": "#f3f3f3", "gutter_fg": "#6e7681", "gutter_fg_active": "#1f1f1f",
        "gutter_line": "#a0a0a0", "active_bg": "#e1ecf9",
        "status_bg": "#0e639c", "status_fg": "#ffffff",
        "panel_bg": "#f3f3f3", "panel_fg": "#1f1f1f", "border": "#c4c4c4",
        "match_bg": "#b9dcf5", "match_fg": "#0b5394",
        "bad_bracket_bg": "#ffd6d6", "bad_bracket_fg": "#c00000",
        "active_border": "#0e639c", "found_bg": "#ffe9a0", "trailing_ws": "#ffd6d6",
        "bookmark_bg": "#d8ecff", "bookmark_fg": "#0e639c",
        "syn_string": "#a31515", "syn_number": "#098658", "syn_keyword": "#0000ff",
        "syn_builtin": "#267f99", "syn_comment": "#008000", "syn_key": "#0451a5",
        "syn_attr": "#e50000", "syn_var": "#001080", "syn_heading": "#0451a5",
        "syn_bold": "#0000ff", "syn_italic": "#800080", "syn_code": "#a31515",
        "syn_link": "#0451a5", "syn_quote": "#008000", "syn_tag": "#800000",
        "syn_delim": "#999999", "syn_header": "#0451a5", "syn_section": "#af00db",
        "syn_error": "#cd3131", "syn_warn": "#bf8803", "syn_info": "#0070c1",
        "syn_debug": "#808080", "syn_date": "#098658",
        "diff_add_bg": "#d8f5e0", "diff_del_bg": "#fddcd8", "diff_chg_bg": "#fdf1b0",
        "diff_add_word": "#9de8b2", "diff_del_word": "#f6a5a0", "diff_empty_bg": "#e4e4e4",
        "diff_num_fg": "#6e7681",
    },
    **EXTRA_THEMES,
}


def is_dark_theme(name: str) -> bool:
    """True für dunkle Themes (inkl. 'system'-Auflösung)."""
    resolved = resolve_theme_name(name)
    return resolved in DARK_THEMES if resolved in THEMES else True


def get_theme(name: str) -> dict:
    resolved = resolve_theme_name(name)
    return THEMES.get(resolved, THEMES["dark"])
