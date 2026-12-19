# -*- coding: utf-8 -*-
"""Farbkontraste aller 5 Themes (Dark, Light, Nord, Sepia, Hoher Kontrast)."""
import unittest

from federcode_app.themes import SYN_TAGS, THEME_LABELS, THEME_ORDER, THEMES, is_dark_theme


def luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))

    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# (Vordergrund, Hintergrund, Mindestverhältnis) – gilt für alle 5 Themes
MINIMUM = (
    ("fg", "bg", 7.0), ("cursor", "bg", 7.0), ("select_fg", "select_bg", 4.5),
    ("gutter_fg", "gutter_bg", 4.0), ("gutter_fg_active", "gutter_bg", 7.0),
    ("status_fg", "status_bg", 4.5), ("match_fg", "match_bg", 4.5),
    ("panel_fg", "panel_bg", 7.0),
    # „Flächen“ müssen sich erkennbar vom Hintergrund abheben
    ("active_bg", "bg", 1.12), ("select_bg", "bg", 1.5), ("match_bg", "bg", 1.25),
    ("found_bg", "bg", 1.2), ("bad_bracket_bg", "bg", 1.2), ("trailing_ws", "bg", 1.12),
    ("bookmark_bg", "bg", 1.12), ("bookmark_fg", "gutter_bg", 3.0),
    ("diff_add_bg", "bg", 1.1), ("diff_del_bg", "bg", 1.1), ("diff_chg_bg", "bg", 1.1),
    ("diff_empty_bg", "bg", 1.1), ("diff_num_fg", "bg", 3.0),
    # Linien: Rahmen der aktiven Zeile, Zeilennummern-Trennlinie, Scrollbalken/Trenner
    ("active_border", "bg", 3.0), ("gutter_line", "gutter_bg", 2.0),
    ("border", "panel_bg", 1.35), ("border", "bg", 1.35),
)


class TestThemeContrast(unittest.TestCase):
    def test_all_five_themes_present(self):
        self.assertEqual(set(THEME_ORDER), {"dark", "light", "nord", "sepia", "high_contrast"})
        self.assertEqual(set(THEMES), set(THEME_ORDER))
        self.assertEqual(set(THEME_LABELS), set(THEME_ORDER))

    def test_dark_theme_classification(self):
        for name in ("dark", "nord", "high_contrast"):
            self.assertTrue(is_dark_theme(name), name)
        for name in ("light", "sepia"):
            self.assertFalse(is_dark_theme(name), name)

    def test_minimum_contrast_all_themes(self):
        for name, theme in THEMES.items():
            for fg, bg, minimum in MINIMUM:
                ratio = contrast(theme[fg], theme[bg])
                self.assertGreaterEqual(ratio, minimum, f"{name}: {fg} auf {bg} = {ratio:.2f}")

    def test_syntax_colors_readable(self):
        for name, theme in THEMES.items():
            for tag in SYN_TAGS:
                self.assertGreaterEqual(contrast(theme[tag], theme["bg"]), 2.4, f"{name}: {tag}")

    def test_diff_word_marks_visible_on_line_color(self):
        for name, theme in THEMES.items():
            self.assertGreaterEqual(contrast(theme["diff_add_word"], theme["diff_add_bg"]), 1.2, name)
            self.assertGreaterEqual(contrast(theme["diff_del_word"], theme["diff_del_bg"]), 1.2, name)

    def test_all_themes_same_keys(self):
        expected = set(THEMES["dark"])
        for name, theme in THEMES.items():
            self.assertEqual(set(theme), expected, name)


if __name__ == "__main__":
    unittest.main()
