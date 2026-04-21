"""Tests for output formatters."""

from __future__ import annotations

import json

from src.extract import ExtractedColor
from src.naming import name_color
from src.output import format_css, format_json, format_scss, format_tailwind


def _sample_colors() -> list[ExtractedColor]:
    return [
        ExtractedColor(hex="#ff4444", rgb=(255, 68, 68), proportion=0.35),
        ExtractedColor(hex="#4488ff", rgb=(68, 136, 255), proportion=0.25),
        ExtractedColor(hex="#44cc44", rgb=(68, 204, 68), proportion=0.20),
        ExtractedColor(hex="#ffdd00", rgb=(255, 221, 0), proportion=0.12),
        ExtractedColor(hex="#aa44ff", rgb=(170, 68, 255), proportion=0.08),
    ]


class TestFormatJson:
    def test_valid_json(self):
        colors = _sample_colors()
        result = format_json(colors, name_color)
        data = json.loads(result)
        assert isinstance(data, list)
        assert len(data) == 5

    def test_json_fields(self):
        colors = _sample_colors()
        data = json.loads(format_json(colors, name_color))
        for item in data:
            assert "name" in item
            assert "hex" in item
            assert "rgb" in item
            assert "hsl" in item
            assert "proportion" in item

    def test_json_hex_values(self):
        colors = _sample_colors()
        data = json.loads(format_json(colors, name_color))
        hexes = [d["hex"] for d in data]
        assert "#ff4444" in hexes


class TestFormatTailwind:
    def test_contains_module_exports(self):
        colors = _sample_colors()
        result = format_tailwind(colors, name_color)
        assert "module.exports" in result
        assert "theme" in result
        assert "colors" in result

    def test_contains_hex_values(self):
        colors = _sample_colors()
        result = format_tailwind(colors, name_color)
        assert "#ff4444" in result

    def test_has_default(self):
        colors = _sample_colors()
        result = format_tailwind(colors, name_color)
        assert "DEFAULT" in result


class TestFormatCss:
    def test_contains_root_selector(self):
        colors = _sample_colors()
        result = format_css(colors, name_color)
        assert ":root {" in result
        assert "}" in result

    def test_css_variables(self):
        colors = _sample_colors()
        result = format_css(colors, name_color)
        assert "--color-" in result
        assert "#ff4444" in result

    def test_variable_count(self):
        colors = _sample_colors()
        result = format_css(colors, name_color)
        assert result.count("--color-") == 5


class TestFormatScss:
    def test_scss_variables(self):
        colors = _sample_colors()
        result = format_scss(colors, name_color)
        assert "$color-" in result

    def test_hex_values(self):
        colors = _sample_colors()
        result = format_scss(colors, name_color)
        assert "#ff4444" in result

    def test_variable_count(self):
        colors = _sample_colors()
        result = format_scss(colors, name_color)
        lines = [l for l in result.strip().split("\n") if l.strip()]
        assert len(lines) == 5
