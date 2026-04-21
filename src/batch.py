"""Batch color extraction from image directories."""

from __future__ import annotations

from pathlib import Path

from src.extract import ExtractedColor, extract_colors

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tiff"}


def find_images(directory: str | Path) -> list[Path]:
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise ValueError(f"Not a directory: {directory}")
    return sorted(
        p for p in dir_path.iterdir()
        if p.suffix.lower() in IMAGE_EXTENSIONS
    )


def extract_common_palette(
    directory: str | Path,
    count: int = 5,
    per_image_colors: int = 8,
) -> list[ExtractedColor]:
    images = find_images(directory)
    if not images:
        raise ValueError(f"No images found in {directory}")

    all_colors: list[ExtractedColor] = []
    for img_path in images:
        try:
            colors = extract_colors(img_path, count=per_image_colors)
            all_colors.extend(colors)
        except Exception:
            continue

    if not all_colors:
        raise ValueError("Failed to extract colors from any image")

    from collections import defaultdict

    buckets: dict[str, list[ExtractedColor]] = defaultdict(list)
    for c in all_colors:
        r_bucket = (c.rgb[0] // 32) * 32
        g_bucket = (c.rgb[1] // 32) * 32
        b_bucket = (c.rgb[2] // 32) * 32
        key = f"{r_bucket}-{g_bucket}-{b_bucket}"
        buckets[key].append(c)

    averaged: list[ExtractedColor] = []
    for bucket_colors in buckets.values():
        n = len(bucket_colors)
        avg_r = sum(c.rgb[0] for c in bucket_colors) // n
        avg_g = sum(c.rgb[1] for c in bucket_colors) // n
        avg_b = sum(c.rgb[2] for c in bucket_colors) // n
        total_prop = sum(c.proportion for c in bucket_colors) / n
        averaged.append(ExtractedColor(
            hex=f"#{avg_r:02x}{avg_g:02x}{avg_b:02x}",
            rgb=(avg_r, avg_g, avg_b),
            proportion=total_prop,
        ))

    averaged.sort(key=lambda c: -c.proportion)
    return averaged[:count]
