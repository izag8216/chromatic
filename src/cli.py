"""chromatic CLI -- Image to Color Palette + Tailwind Config."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from src import __version__
from src.batch import extract_common_palette
from src.contrast import check_palette_contrast
from src.extract import extract_colors, sort_colors
from src.naming import name_color
from src.output import FORMATTERS

console = Console()


@click.group()
@click.version_option(__version__, prog_name="chromatic")
def main() -> None:
    """Extract color palettes from images. Output as Tailwind, CSS, SCSS, or JSON."""


@main.command()
@click.argument("image", type=click.Path(exists=True))
@click.option("--count", "-n", default=5, help="Number of colors to extract")
@click.option("--format", "-f", "fmt", type=click.Choice(["json", "tailwind", "css", "scss"]), default="json")
@click.option("--output", "-o", type=click.Path(), default=None, help="Write to file instead of stdout")
@click.option("--sort", "sort_method", type=click.Choice(["frequency", "hue", "brightness"]), default="frequency")
def extract(image: str, count: int, fmt: str, output: str | None, sort_method: str) -> None:
    """Extract color palette from an image."""
    colors = extract_colors(image, count=count)
    colors = sort_colors(colors, method=sort_method)

    formatter = FORMATTERS[fmt]
    result = formatter(colors, name_color)

    if output:
        Path(output).write_text(result)
        console.print(f"[green]Written to {output}[/green]")
    else:
        console.print(result)

    _print_palette_table(colors)


@main.command()
@click.argument("directory", type=click.Path(exists=True))
@click.option("--common", is_flag=True, help="Extract common palette across all images")
@click.option("--count", "-n", default=5, help="Number of colors")
@click.option("--format", "-f", "fmt", type=click.Choice(["json", "tailwind", "css", "scss"]), default="json")
@click.option("--output", "-o", type=click.Path(), default=None)
def batch(directory: str, common: bool, count: int, fmt: str, output: str | None) -> None:
    """Batch extract from a directory of images."""
    if common:
        colors = extract_common_palette(directory, count=count)
    else:
        images = list(Path(directory).iterdir())
        if not images:
            console.print("[red]No images found[/red]")
            sys.exit(1)
        colors = extract_colors(images[0], count=count)

    formatter = FORMATTERS[fmt]
    result = formatter(colors, name_color)

    if output:
        Path(output).write_text(result)
        console.print(f"[green]Written to {output}[/green]")
    else:
        console.print(result)

    _print_palette_table(colors)


@main.command()
@click.argument("palette_file", type=click.Path(exists=True))
@click.option("--level", type=click.Choice(["AA", "AAA"]), default="AA")
def check(palette_file: str, level: str) -> None:
    """Check WCAG contrast ratios for a palette JSON file."""
    data = json.loads(Path(palette_file).read_text())
    rgb_list = []
    for item in data:
        if "rgb" in item:
            rgb_list.append(tuple(item["rgb"]))
        elif "hex" in item:
            h = item["hex"].lstrip("#")
            rgb_list.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))

    results = check_palette_contrast(rgb_list, level=level)

    table = Table(title=f"WCAG {level} Contrast Check")
    table.add_column("Color", style="bold")
    table.add_column("Hex")
    table.add_column("Best FG")
    table.add_column("Ratio")
    table.add_column("Pass")

    for r in results:
        status = "[green]PASS[/green]" if r["passes"] else "[red]FAIL[/red]"
        fg = "white" if r["best_foreground"] == (255, 255, 255) else "black"
        table.add_row(
            f"[{r['hex']}]{r['hex']}[/{r['hex']}]",
            r["hex"],
            fg,
            f"{r['contrast_ratio']:.2f}",
            status,
        )

    console.print(table)


@main.command("name")
@click.argument("hex_color")
def name_cmd(hex_color: str) -> None:
    """Get closest CSS named color for a hex value."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    result = name_color(r, g, b)
    console.print(f"[bold]{hex_color}[/bold] -> [cyan]{result}[/cyan]")


def _print_palette_table(colors: list) -> None:
    table = Table(title="Extracted Palette")
    table.add_column("#", style="dim")
    table.add_column("Swatch")
    table.add_column("Hex")
    table.add_column("RGB")
    table.add_column("Name")
    table.add_column("Share", justify="right")

    for i, c in enumerate(colors):
        name = name_color(*c.rgb)
        table.add_row(
            str(i + 1),
            f"[{c.hex} on {c.hex}]  {c.hex}  [/{c.hex} on {c.hex}]",
            c.hex,
            f"({c.rgb[0]}, {c.rgb[1]}, {c.rgb[2]})",
            name,
            f"{c.proportion:.1%}",
        )

    console.print(table)


if __name__ == "__main__":
    main()
