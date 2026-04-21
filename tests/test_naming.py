"""Tests for color naming."""

from __future__ import annotations

from src.naming import CSS_NAMED_COLORS, name_color


class TestNameColor:
    def test_exact_red(self):
        assert name_color(255, 0, 0) == "red"

    def test_exact_green(self):
        assert name_color(0, 128, 0) == "green"

    def test_exact_blue(self):
        assert name_color(0, 0, 255) == "blue"

    def test_exact_white(self):
        assert name_color(255, 255, 255) == "white"

    def test_exact_black(self):
        assert name_color(0, 0, 0) == "black"

    def test_near_red(self):
        result = name_color(250, 10, 10)
        assert result == "red"

    def test_near_blue(self):
        result = name_color(10, 10, 250)
        assert result == "blue"

    def test_returns_string(self):
        result = name_color(128, 64, 200)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_result_is_valid_css_name(self):
        result = name_color(100, 200, 150)
        assert result in CSS_NAMED_COLORS

    def test_gray_midpoint(self):
        result = name_color(128, 128, 128)
        assert result == "gray"

    def test_naming_consistency(self):
        r1 = name_color(100, 150, 200)
        r2 = name_color(100, 150, 200)
        assert r1 == r2
