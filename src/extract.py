"""K-means color extraction from images."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.cluster import MiniBatchKMeans


@dataclass(frozen=True)
class ExtractedColor:
    hex: str
    rgb: tuple[int, int, int]
    proportion: float

    @property
    def hsl(self) -> tuple[float, float, float]:
        return _rgb_to_hsl(*self.rgb)


def extract_colors(
    image_path: str | Path,
    count: int = 5,
    resize_to: int = 200,
) -> list[ExtractedColor]:
    img = Image.open(image_path).convert("RGB")
    img.thumbnail((resize_to, resize_to))
    pixels = np.array(img).reshape(-1, 3).astype(np.float32)

    kmeans = MiniBatchKMeans(
        n_clusters=count,
        random_state=42,
        n_init=3,
        batch_size=min(1024, len(pixels)),
    )
    labels = kmeans.fit_predict(pixels)
    centers = kmeans.cluster_centers_.astype(int)

    total = len(labels)
    counts = np.bincount(labels, minlength=count)
    proportions = counts / total

    order = np.argsort(-proportions)
    results: list[ExtractedColor] = []
    for idx in order:
        r, g, b = int(centers[idx][0]), int(centers[idx][1]), int(centers[idx][2])
        results.append(ExtractedColor(
            hex=_rgb_to_hex(r, g, b),
            rgb=(r, g, b),
            proportion=float(proportions[idx]),
        ))
    return results


def sort_colors(
    colors: list[ExtractedColor],
    method: str = "frequency",
) -> list[ExtractedColor]:
    if method == "frequency":
        return sorted(colors, key=lambda c: -c.proportion)
    if method == "hue":
        return sorted(colors, key=lambda c: c.hsl[0])
    if method == "brightness":
        return sorted(colors, key=lambda c: _relative_luminance(c.rgb), reverse=True)
    return colors


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def _rgb_to_hsl(r: int, g: int, b: int) -> tuple[float, float, float]:
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    cmax = max(rf, gf, bf)
    cmin = min(rf, gf, bf)
    delta = cmax - cmin
    light = (cmax + cmin) / 2

    if delta == 0:
        return (0.0, 0.0, light)

    sat = delta / (1 - abs(2 * light - 1))
    if cmax == rf:
        hue = ((gf - bf) / delta) % 6
    elif cmax == gf:
        hue = (bf - rf) / delta + 2
    else:
        hue = (rf - gf) / delta + 4
    return (hue * 60, sat, light)


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    srgb = [r / 255.0, g / 255.0, b / 255.0]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
