"""Contrast regression tests for the IconNest UI palette (WCAG 2.x luminance).

Design gate (DESIGN-QA v2): every text colour must clear 4.5:1 against the
background it is actually painted on, including hover and selected states.
"""
from __future__ import annotations

import unittest

from iconnest import app


def _channel(c: float) -> float:
    c /= 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(fg: str, bg: str) -> float:
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


class TestAccentButtonContrast(unittest.TestCase):
    def test_accent_label_on_accent_bg(self):
        self.assertGreaterEqual(contrast(app.ACCENT_FG, app.ACCENT_BG), 4.5)

    def test_accent_label_on_hover(self):
        self.assertGreaterEqual(contrast(app.ACCENT_FG, app.ACCENT_HOVER), 4.5)

    def test_regular_button_label(self):
        self.assertGreaterEqual(contrast(app.FG, app.CARD), 4.5)
        self.assertGreaterEqual(contrast(app.FG, "#272d3a"), 4.5)

    def test_muted_text(self):
        self.assertGreaterEqual(contrast(app.MUTED, app.BG), 4.5)
        self.assertGreaterEqual(contrast(app.MUTED, "#0f1115"), 4.5)


class TestCategoryRowContrast(unittest.TestCase):
    def test_every_category_on_plain_row(self):
        for cat, color in app.CAT_COLOR.items():
            with self.subTest(cat=cat):
                self.assertGreaterEqual(contrast(color, app.CARD), 4.5)

    def test_every_category_on_selected_row(self):
        for cat, color in app.CAT_COLOR.items():
            with self.subTest(cat=cat):
                self.assertGreaterEqual(contrast(color, app.SEL_BG), 4.5)


if __name__ == "__main__":
    unittest.main()
