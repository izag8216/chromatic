<p align="center"><img src="https://raw.githubusercontent.com/izag8216/chromatic/main/assets/banner.svg" alt="chromatic" width="820"></p>

<p align="center">
  <a href="README.ja.md">日本語</a> | <strong>English</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-passing-brightgreen?style=for-the-badge" alt="Tests">
</p>

**chromatic** extracts cohesive color palettes from images and converts them to usable config formats. No cloud, no API keys, no account. Fully offline.

## Features

- **K-means extraction** -- Intelligent color clustering from any image
- **Auto-naming** -- Matches extracted colors to closest CSS named colors (Delta-E in LAB space)
- **WCAG contrast checking** -- Verify text readability against each palette color (AA/AAA)
- **Multi-format output** -- Tailwind config, CSS variables, SCSS, JSON
- **Batch processing** -- Extract a common palette from multiple images at once
- **Sort options** -- Order by frequency, hue, or brightness

## Installation

```bash
pip install chromatic-palette
```

## Usage

### Extract a palette

```bash
chromatic extract photo.jpg --count 5 --format tailwind
chromatic extract logo.png --format css --output palette.css
chromatic extract sunset.jpg --sort hue --format json
```

### Batch extract

```bash
chromatic batch ./moodboard/ --common --count 5
chromatic batch ./screenshots/ --format scss --output colors.scss
```

### Check accessibility

```bash
chromatic check palette.json --level AA
chromatic check colors.json --level AAA
```

### Name a color

```bash
chromatic name "#ff6b6b"
# -> "#ff6b6b" -> coral
```

## Output Formats

### Tailwind Config

```bash
chromatic extract photo.jpg --format tailwind
```

```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        "steel-blue": {
          DEFAULT: "#4a7ba7",
          "dark-slate-gray": "#2d4a5e",
          "dim-gray": "#6b6b6b",
        },
      },
    },
  },
};
```

### CSS Variables

```bash
chromatic extract photo.jpg --format css
```

```css
:root {
  --color-steel-blue: #4a7ba7;
  --color-dark-slate-gray: #2d4a5e;
  --color-dim-gray: #6b6b6b;
}
```

### SCSS

```bash
chromatic extract photo.jpg --format scss
```

```scss
$color-steel-blue: #4a7ba7;
$color-dark-slate-gray: #2d4a5e;
$color-dim-gray: #6b6b6b;
```

### JSON

```bash
chromatic extract photo.jpg --format json
```

```json
[
  {
    "name": "steel-blue",
    "hex": "#4a7ba7",
    "rgb": [74, 123, 167],
    "hsl": [208.25, 38.58, 47.25],
    "proportion": 0.4123
  }
]
```

## Requirements

- Python 3.10+
- Pillow, numpy, scikit-learn (installed automatically)

## License

MIT
