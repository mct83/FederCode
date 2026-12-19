# -*- coding: utf-8 -*-
"""
themes_extra.py – Zusätzliche Farbschemata (Nord, Sepia, Hoher Kontrast) (2.6.0).

Zweck:     Nur Farbdaten für die drei zusätzlichen augenschonenden Themes.
           Jedes Theme enthält exakt dieselben Schlüssel wie dark/light in themes.py
           und erfüllt alle WCAG-/Kontrastregeln aus tests/test_theme_contrast.py.
Schnittstelle:
    EXTRA_THEMES  – dict mit den Themes "nord", "sepia" und "high_contrast"
Benutzt von: themes.py.
"""

EXTRA_THEMES = {
    "nord": {
        "bg": "#2e3440", "fg": "#eceff4", "cursor": "#eceff4",
        "select_bg": "#4c566a", "select_fg": "#eceff4",
        "gutter_bg": "#272c36", "gutter_fg": "#8fa1b3", "gutter_fg_active": "#eceff4",
        "gutter_line": "#616e88", "active_bg": "#3b4252",
        "status_bg": "#3b5978", "status_fg": "#ffffff",
        "panel_bg": "#272c36", "panel_fg": "#e5e9f0", "border": "#556178",
        "match_bg": "#4c566a", "match_fg": "#ebcb8b",
        "bad_bracket_bg": "#6e2c32", "bad_bracket_fg": "#ff9e9e",
        "active_border": "#88c0d0", "found_bg": "#6b5a28", "trailing_ws": "#6b3036",
        "bookmark_bg": "#31475e", "bookmark_fg": "#88c0d0",
        "syn_string": "#a3be8c", "syn_number": "#b48ead", "syn_keyword": "#81a1c1",
        "syn_builtin": "#88c0d0", "syn_comment": "#8391a8", "syn_key": "#8fbcbb",
        "syn_attr": "#88c0d0", "syn_var": "#d8dee9", "syn_heading": "#88c0d0",
        "syn_bold": "#ebcb8b", "syn_italic": "#d08770", "syn_code": "#a3be8c",
        "syn_link": "#88c0d0", "syn_quote": "#8391a8", "syn_tag": "#81a1c1",
        "syn_delim": "#8fa1b3", "syn_header": "#ebcb8b", "syn_section": "#b48ead",
        "syn_error": "#f08080", "syn_warn": "#ebcb8b", "syn_info": "#88c0d0",
        "syn_debug": "#8fa1b3", "syn_date": "#b48ead",
        "diff_add_bg": "#2d4a3a", "diff_del_bg": "#5c2e34", "diff_chg_bg": "#4f4728",
        "diff_add_word": "#3f7d58", "diff_del_word": "#9e424c", "diff_empty_bg": "#3b4252",
        "diff_num_fg": "#9aa8be",
    },
    "sepia": {
        "bg": "#f6f0e4", "fg": "#2b241c", "cursor": "#2b241c",
        "select_bg": "#d5c1a3", "select_fg": "#1a140e",
        "gutter_bg": "#ede4d3", "gutter_fg": "#665949", "gutter_fg_active": "#241d15",
        "gutter_line": "#998974", "active_bg": "#e7dcc8",
        "status_bg": "#6b4f35", "status_fg": "#ffffff",
        "panel_bg": "#ede4d3", "panel_fg": "#2b241c", "border": "#b5a48c",
        "match_bg": "#d9c7a8", "match_fg": "#3d260f",
        "bad_bracket_bg": "#f0c2be", "bad_bracket_fg": "#8f1d1d",
        "active_border": "#8c5220", "found_bg": "#f0d484", "trailing_ws": "#efc5bf",
        "bookmark_bg": "#e2d4bc", "bookmark_fg": "#8c5220",
        "syn_string": "#8f3218", "syn_number": "#1f6a48", "syn_keyword": "#264e86",
        "syn_builtin": "#1c6673", "syn_comment": "#596a38", "syn_key": "#2c4c7e",
        "syn_attr": "#9e2a2b", "syn_var": "#23396d", "syn_heading": "#264e86",
        "syn_bold": "#6e3b00", "syn_italic": "#6e2c6b", "syn_code": "#8f3218",
        "syn_link": "#1f538d", "syn_quote": "#596a38", "syn_tag": "#7a2626",
        "syn_delim": "#6b5f50", "syn_header": "#264e86", "syn_section": "#7b2d86",
        "syn_error": "#a81c1c", "syn_warn": "#8a5a00", "syn_info": "#1b5e91",
        "syn_debug": "#6b5f50", "syn_date": "#1f6a48",
        "diff_add_bg": "#d4e6cc", "diff_del_bg": "#f2cdc6", "diff_chg_bg": "#efe0a8",
        "diff_add_word": "#9ec98f", "diff_del_word": "#e0998d", "diff_empty_bg": "#e3d8c5",
        "diff_num_fg": "#665949",
    },
    "high_contrast": {
        "bg": "#000000", "fg": "#ffffff", "cursor": "#ffff00",
        "select_bg": "#1f6feb", "select_fg": "#ffffff",
        "gutter_bg": "#0a0a0a", "gutter_fg": "#b8b8b8", "gutter_fg_active": "#ffffff",
        "gutter_line": "#707070", "active_bg": "#242424",
        "status_bg": "#004b9b", "status_fg": "#ffffff",
        "panel_bg": "#0d0d0d", "panel_fg": "#ffffff", "border": "#6e6e6e",
        "match_bg": "#384b66", "match_fg": "#ffea70",
        "bad_bracket_bg": "#781212", "bad_bracket_fg": "#ff9e9e",
        "active_border": "#00d4ff", "found_bg": "#665200", "trailing_ws": "#661414",
        "bookmark_bg": "#16365c", "bookmark_fg": "#00d4ff",
        "syn_string": "#ffb88c", "syn_number": "#a8ff9e", "syn_keyword": "#6ecbff",
        "syn_builtin": "#5ef2d6", "syn_comment": "#8de07a", "syn_key": "#8ce0ff",
        "syn_attr": "#8ce0ff", "syn_var": "#75d5ff", "syn_heading": "#80bfff",
        "syn_bold": "#fff08a", "syn_italic": "#f2a8ff", "syn_code": "#ffb88c",
        "syn_link": "#66c2ff", "syn_quote": "#8de07a", "syn_tag": "#6ecbff",
        "syn_delim": "#b0b0b0", "syn_header": "#fff08a", "syn_section": "#f2a8ff",
        "syn_error": "#ff6b6b", "syn_warn": "#ffdf40", "syn_info": "#66c2ff",
        "syn_debug": "#b0b0b0", "syn_date": "#a8ff9e",
        "diff_add_bg": "#134220", "diff_del_bg": "#59151a", "diff_chg_bg": "#4d3e0a",
        "diff_add_word": "#227a3a", "diff_del_word": "#a62b34", "diff_empty_bg": "#242424",
        "diff_num_fg": "#a0a0a0",
    },
}
