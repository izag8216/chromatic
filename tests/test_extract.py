"""Tests for color extraction."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from src.extract import extract_colors, sort_colors

FIXTURES = Path(__file__).parent / "fixtures"


def _make_test_image(color: tuple[int, int, int], size: int = 100, path: str | None = None) -> Path:
    img = Image.new("RGB", (size, size), color)
    if path is None:
        path = str(FIXTURES / f"test_{color[0]}_{color[1]}_{color[2]}.png")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return Path(path)


@pytest.fixture(autouse=True)
def setup_fixtures(tmp_path: Path):
    FIXTURES.mkdir(parents=True, exist_ok=True)
    yield


class TestExtractColors:
    def test_solid_color_image(self, tmp_path: Path):
        p = _make_test_image((255, 0, 0), path=str(tmp_path / "red.png"))
        colors = extract_colors(p, count=1)
        assert len(colors) == 1
        assert colors[0].rgb[0] > 200
        assert colors[0].rgb[1] < 50
        assert colors[0].rgb[2] < 50

    def test_multi_color_image(self, tmp_path: Path):
        img = Image.new("RGB", (200, 100))
        for x in range(100):
            for y in range(100):
                img.putpixel((x, y), (255, 0, 0))
        for x in range(100, 200):
            for y in range(100):
                img.putpixel((x, y), (0, 0, 255))
        path = tmp_path / "red_blue.png"
        img.save(path)

        colors = extract_colors(path, count=2)
        assert len(colors) == 2
        hexes = {c.hex for c in colors}
        has_red = any(c.rgb[0] > 200 for c in colors)
        has_blue = any(c.rgb[2] > 200 for c in colors)
        assert has_red
        assert has_blue

    def test_count_parameter(self, tmp_path: Path):
        img = Image.new("RGB", (300, 10))
        for i in range(300):
            for y in range(10):
                r = (i * 85) % 256
                g = (i * 170) % 256
                b = i % 256
                img.putpixel((i, y), (r, g, b))
        path = tmp_path / "gradient.png"
        img.save(path)

        colors = extract_colors(path, count=3)
        assert len(colors) == 3

    def test_extracted_color_fields(self, tmp_path: Path):
        p = _make_test_image((128, 64, 32), path=str(tmp_path / "custom.png"))
        colors = extract_colors(p, count=1)
        c = colors[0]
        assert c.hex.startswith("#")
        assert len(c.hex) == 7
        assert isinstance(c.rgb, tuple)
        assert len(c.rgb) == 3
        assert 0 <= c.proportion <= 1

    def test_hsl_property(self, tmp_path: Path):
        p = _make_test_image((255, 0, 0), path=str(tmp_path / "red2.png"))
        colors = extract_colors(p, count=1)
        h, s, l = colors[0].hsl
        assert 0 <= h <= 360
        assert 0 <= s <= 1
        assert 0 <= l <= 1

    def test_small_image(self, tmp_path: Path):
        img = Image.new("RGB", (5, 5), (0, 255, 0))
        path = tmp_path / "tiny.png"
        img.save(path)
        colors = extract_colors(path, count=1)
        assert len(colors) == 1


class TestSortColors:
    def test_sort_by_frequency(self):
        from src.extract import ExtractedColor
        colors = [
            ExtractedColor(hex="#ff0000", rgb=(255, 0, 0), proportion=0.2),
            ExtractedColor(hex="#00ff00", rgb=(0, 255, 0), proportion=0.5),
            ExtractedColor(hex="#0000ff", rgb=(0, 0, 255), proportion=0.3),
        ]
        sorted_c = sort_colors(colors, "frequency")
        assert sorted_c[0].proportion == 0.5

    def test_sort_by_hue(self):
        from src.extract import ExtractedColor
        colors = [
            ExtractedColor(hex="#0000ff", rgb=(0, 0, 255), proportion=0.3),
            ExtractedColor(hex="#ff0000", rgb=(255, 0, 0), proportion=0.5),
            ExtractedColor(hex="#00ff00", rgb=(0, 255, 0), proportion=0.2),
        ]
        sorted_c = sort_colors(colors, "hue")
        hues = [c.hsl[0] for c in sorted_c]
        assert hues == sorted(hues)

    def test_sort_by_brightness(self):
        from src.extract import ExtractedColor
        colors = [
            ExtractedColor(hex="#000000", rgb=(0, 0, 0), proportion=0.3),
            ExtractedColor(hex="#ffffff", rgb=(255, 255, 255), proportion=0.2),
            ExtractedColor(hex="#888888", rgb=(136, 136, 136), proportion=0.5),
        ]
        sorted_c = sort_colors(colors, "brightness")
        lum_values = [
            0.2126 * (c.rgb[0] / 255) + 0.7152 * (c.rgb[1] / 255) + 0.0722 * (c.rgb[2] / 255)
            for c in sorted_c
        ]
        assert lum_values == sorted(lum_values, reverse=True)

    def test_sort_unknown_method(self):
        from src.extract import ExtractedColor
        colors = [ExtractedColor(hex="#ff0000", rgb=(255, 0, 0), proportion=0.5)]
        assert sort_colors(colors, "unknown") == colors
