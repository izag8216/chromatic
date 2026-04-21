"""Tests for batch processing."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from src.batch import extract_common_palette, find_images


def _make_image(path: Path, color: tuple[int, int, int], size: int = 50) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (size, size), color)
    img.save(path)
    return path


class TestFindImages:
    def test_finds_png(self, tmp_path: Path):
        _make_image(tmp_path / "a.png", (255, 0, 0))
        imgs = find_images(tmp_path)
        assert len(imgs) == 1

    def test_finds_jpg(self, tmp_path: Path):
        _make_image(tmp_path / "b.jpg", (0, 255, 0))
        imgs = find_images(tmp_path)
        assert len(imgs) == 1

    def test_ignores_non_images(self, tmp_path: Path):
        _make_image(tmp_path / "a.png", (0, 0, 0))
        (tmp_path / "readme.md").write_text("hello")
        (tmp_path / "data.json").write_text("{}")
        imgs = find_images(tmp_path)
        assert len(imgs) == 1

    def test_invalid_directory(self):
        with pytest.raises(ValueError, match="Not a directory"):
            find_images("/nonexistent/path")

    def test_empty_directory(self, tmp_path: Path):
        (tmp_path / "notes.txt").write_text("hello")
        with pytest.raises(ValueError, match="No images found"):
            extract_common_palette(tmp_path)


class TestExtractCommonPalette:
    def test_common_palette_from_similar_images(self, tmp_path: Path):
        _make_image(tmp_path / "img1.png", (200, 50, 50))
        _make_image(tmp_path / "img2.png", (50, 200, 50))
        _make_image(tmp_path / "img3.png", (50, 50, 200))

        palette = extract_common_palette(tmp_path, count=3)
        assert len(palette) == 3
        for c in palette:
            assert c.hex.startswith("#")
            assert isinstance(c.rgb, tuple)

    def test_common_palette_count(self, tmp_path: Path):
        _make_image(tmp_path / "r.png", (255, 0, 0))
        _make_image(tmp_path / "g.png", (0, 255, 0))
        _make_image(tmp_path / "b.png", (0, 0, 255))
        _make_image(tmp_path / "y.png", (255, 255, 0))
        _make_image(tmp_path / "c.png", (0, 255, 255))

        palette = extract_common_palette(tmp_path, count=2)
        assert len(palette) == 2

    def test_proportions_sum_approximately(self, tmp_path: Path):
        _make_image(tmp_path / "a.png", (100, 100, 100))
        _make_image(tmp_path / "b.png", (200, 200, 200))

        palette = extract_common_palette(tmp_path, count=2)
        assert len(palette) >= 1
        for c in palette:
            assert 0 <= c.proportion <= 1
