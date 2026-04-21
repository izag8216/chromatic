<p align="center"><img src="https://raw.githubusercontent.com/izag8216/chromatic/main/assets/banner.svg" alt="chromatic" width="820"></p>

<p align="center">
  <strong>日本語</strong> | <a href="README.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-passing-brightgreen?style=for-the-badge" alt="Tests">
</p>

**chromatic** は画像からカラーパレットを抽出し、実用的な設定フォーマットに変換するCLIツールです。クラウド不要、APIキー不要、完全オフライン。

## 機能

- **K-means抽出** -- 画像からインテリジェントに色をクラスタリング
- **自動命名** -- 抽出した色に最も近いCSS色名を付与（LAB色空間でDelta-E計算）
- **WCAGコントラストチェック** -- 各パレット色に対するテキスト可読性を検証（AA/AAA）
- **複数フォーマット出力** -- Tailwind設定、CSS変数、SCSS、JSON
- **バッチ処理** -- 複数画像から共通パレットを一括抽出
- **ソート機能** -- 頻度・色相・明度で並び替え

## インストール

```bash
pip install chromatic-palette
```

## 使い方

### パレット抽出

```bash
chromatic extract photo.jpg --count 5 --format tailwind
chromatic extract logo.png --format css --output palette.css
chromatic extract sunset.jpg --sort hue --format json
```

### バッチ抽出

```bash
chromatic batch ./moodboard/ --common --count 5
```

### アクセシビリティチェック

```bash
chromatic check palette.json --level AA
```

### 色名確認

```bash
chromatic name "#ff6b6b"
# -> "#ff6b6b" -> coral
```

## 必要要件

- Python 3.10+
- Pillow, numpy, scikit-learn（自動インストール）

## ライセンス

MIT
