"""WCAG 2.0 contrast ratio calculation and checking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ContrastResult:
    foreground: tuple[int, int, int]
    background: tuple[int, int, int]
    ratio: float
    passes_aa: bool
    passes_aaa: bool
    passes_aa_large: bool


def relative_luminance(r: int, g: int, b: int) -> float:
    srgb = [r / 255.0, g / 255.0, b / 255.0]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(rgb1: tuple[int, int, int], rgb2: tuple[int, int, int]) -> float:
    l1 = relative_luminance(*rgb1)
    l2 = relative_luminance(*rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def check_contrast(
    foreground: tuple[int, int, int],
    background: tuple[int, int, int],
) -> ContrastResult:
    ratio = contrast_ratio(foreground, background)
    return ContrastResult(
        foreground=foreground,
        background=background,
        ratio=round(ratio, 2),
        passes_aa=ratio >= 4.5,
        passes_aaa=ratio >= 7.0,
        passes_aa_large=ratio >= 3.0,
    )


def check_palette_contrast(
    colors: list[tuple[int, int, int]],
    level: str = "AA",
) -> list[dict]:
    white = (255, 255, 255)
    black = (0, 0, 0)
    min_ratio = 4.5 if level == "AA" else 7.0

    results: list[dict] = []
    for rgb in colors:
        on_white = check_contrast(rgb, white)
        on_black = check_contrast(rgb, black)
        best = on_white if on_white.ratio >= on_black.ratio else on_black
        best_fg = white if on_white.ratio >= on_black.ratio else black
        results.append({
            "color": rgb,
            "hex": f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}",
            "best_foreground": best_fg,
            "contrast_ratio": best.ratio,
            "passes": best.ratio >= min_ratio,
            "on_white_ratio": on_white.ratio,
            "on_black_ratio": on_black.ratio,
        })
    return results
