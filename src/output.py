"""Output formatters: Tailwind, CSS, SCSS, JSON."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.extract import ExtractedColor
    from src.naming import name_color


def format_json(colors: list[ExtractedColor], name_fn) -> str:
    data = []
    for c in colors:
        name = name_fn(*c.rgb)
        data.append({
            "name": name,
            "hex": c.hex,
            "rgb": list(c.rgb),
            "hsl": [round(v, 2) for v in c.hsl],
            "proportion": round(c.proportion, 4),
        })
    return json.dumps(data, indent=2)


def format_tailwind(colors: list[ExtractedColor], name_fn) -> str:
    lines = ["// tailwind.config.js - extend.colors", "module.exports = {"]
    lines.append("  theme: {")
    lines.append("    extend: {")
    lines.append("      colors: {")

    primary = name_fn(*colors[0].rgb).replace("-", " ")
    primary_slug = primary.replace(" ", "-")
    lines.append(f'        "{primary_slug}": {{')

    for i, c in enumerate(colors):
        name = name_fn(*c.rgb)
        if i == 0:
            key = "DEFAULT"
        else:
            key = name.replace(" ", "-")
        lines.append(f'          "{key}": "{c.hex}",')
    lines.append("        },")
    lines.append("      },")
    lines.append("    },")
    lines.append("  },")
    lines.append("};")
    return "\n".join(lines)


def format_css(colors: list[ExtractedColor], name_fn) -> str:
    lines = [":root {"]
    for c in colors:
        name = name_fn(*c.rgb).replace(" ", "-")
        lines.append(f"  --color-{name}: {c.hex};")
    lines.append("}")
    return "\n".join(lines)


def format_scss(colors: list[ExtractedColor], name_fn) -> str:
    lines = []
    for c in colors:
        name = name_fn(*c.rgb).replace(" ", "-")
        lines.append(f"$color-{name}: {c.hex};")
    return "\n".join(lines)


FORMATTERS = {
    "json": format_json,
    "tailwind": format_tailwind,
    "css": format_css,
    "scss": format_scss,
}
