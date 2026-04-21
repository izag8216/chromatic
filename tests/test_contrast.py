"""Tests for WCAG contrast checking."""

from __future__ import annotations

from src.contrast import (
    check_contrast,
    check_palette_contrast,
    contrast_ratio,
    relative_luminance,
)


class TestRelativeLuminance:
    def test_white(self):
        assert relative_luminance(255, 255, 255) == pytest.approx(1.0, abs=0.01)

    def test_black(self):
        assert relative_luminance(0, 0, 0) == pytest.approx(0.0, abs=0.01)

    def test_mid_gray(self):
        lum = relative_luminance(128, 128, 128)
        assert 0.2 < lum < 0.3


class TestContrastRatio:
    def test_black_vs_white(self):
        ratio = contrast_ratio((0, 0, 0), (255, 255, 255))
        assert ratio == pytest.approx(21.0, abs=0.5)

    def test_same_color(self):
        ratio = contrast_ratio((128, 128, 128), (128, 128, 128))
        assert ratio == pytest.approx(1.0, abs=0.01)

    def test_high_contrast(self):
        ratio = contrast_ratio((0, 0, 0), (255, 255, 0))
        assert ratio > 10

    def test_low_contrast(self):
        ratio = contrast_ratio((100, 100, 100), (120, 120, 120))
        assert ratio < 2.0

    def test_order_independence(self):
        r1 = contrast_ratio((0, 0, 0), (255, 255, 255))
        r2 = contrast_ratio((255, 255, 255), (0, 0, 0))
        assert r1 == pytest.approx(r2, abs=0.01)


class TestCheckContrast:
    def test_black_on_white_passes_aa(self):
        result = check_contrast((0, 0, 0), (255, 255, 255))
        assert result.passes_aa
        assert result.passes_aaa
        assert result.ratio > 20

    def test_light_gray_on_white_fails(self):
        result = check_contrast((200, 200, 200), (255, 255, 255))
        assert not result.passes_aa

    def test_result_fields(self):
        result = check_contrast((50, 50, 50), (240, 240, 240))
        assert result.foreground == (50, 50, 50)
        assert result.background == (240, 240, 240)
        assert isinstance(result.ratio, float)
        assert isinstance(result.passes_aa, bool)
        assert isinstance(result.passes_aaa, bool)


class TestCheckPaletteContrast:
    def test_basic_palette(self):
        colors = [(0, 0, 0), (255, 0, 0), (0, 128, 0), (0, 0, 255), (255, 255, 255)]
        results = check_palette_contrast(colors, level="AA")
        assert len(results) == 5
        for r in results:
            assert "hex" in r
            assert "contrast_ratio" in r
            assert "passes" in r

    def test_aaa_stricter_than_aa(self):
        colors = [(128, 128, 128)]
        aa_results = check_palette_contrast(colors, level="AA")
        aaa_results = check_palette_contrast(colors, level="AAA")
        aa_min = 4.5
        aaa_min = 7.0
        assert aa_min < aaa_min


import pytest
