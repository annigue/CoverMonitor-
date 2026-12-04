#!/usr/bin/env python3
"""Render how a cover looks on different LED matrices (simulation only).

Compares: 64x64 RGB (HUB75), 32x32 RGB, and 32x32 single-colour on/off
(MAX7219: no per-pixel brightness) with threshold vs. dithering.

Usage:
  python3 tools/led_preview.py [cover.jpg ...] -o preview.png
Without input images, two synthetic test covers are generated.
Requires Pillow.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

PITCH = 9          # screen pixels per LED in the preview
PANEL_PX = 64 * PITCH  # every panel is drawn at the same physical size


def synthetic_covers() -> list[Image.Image]:
    a = Image.new("RGB", (600, 600))
    d = ImageDraw.Draw(a)
    for y in range(600):  # sunset gradient
        t = y / 600
        d.line([(0, y), (600, y)], fill=(int(250 - 120 * t), int(120 - 90 * t), int(60 + 120 * t)))
    d.ellipse([200, 160, 400, 360], fill=(255, 220, 90))
    d.polygon([(0, 600), (0, 420), (150, 300), (300, 450), (450, 320), (600, 430), (600, 600)],
              fill=(30, 20, 60))
    font = ImageFont.load_default(size=70)
    d.text((300, 80), "SUNSET", fill=(255, 255, 255), font=font, anchor="mm")

    b = Image.new("RGB", (600, 600), (235, 230, 220))
    d = ImageDraw.Draw(b)
    for i in range(12):  # concentric rings + portrait-like shape
        r = 280 - i * 22
        col = (200, 40, 40) if i % 2 == 0 else (20, 60, 140)
        d.ellipse([300 - r, 300 - r, 300 + r, 300 + r], outline=col, width=10)
    d.ellipse([220, 170, 380, 350], fill=(240, 190, 150))
    d.ellipse([255, 230, 280, 255], fill=(30, 30, 30))
    d.ellipse([320, 230, 345, 255], fill=(30, 30, 30))
    d.arc([260, 260, 340, 320], 20, 160, fill=(150, 30, 30), width=6)
    return [a, b]


def square(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    s = min(img.size)
    return ImageOps.fit(img, (s, s), Image.Resampling.LANCZOS)


def render_leds(pixels: Image.Image, mono_colour: tuple[int, int, int] | None = None) -> Image.Image:
    """Draw each pixel as a round LED. pixels: RGB, or mode '1' with mono_colour."""
    n = pixels.width
    pitch = PANEL_PX / n
    out = Image.new("RGB", (PANEL_PX, PANEL_PX), (12, 12, 12))
    d = ImageDraw.Draw(out)
    px = pixels.load()
    for y in range(n):
        for x in range(n):
            if mono_colour is None:
                col = px[x, y]
            else:
                col = mono_colour if px[x, y] else (40, 18, 18)
            cx, cy = (x + 0.5) * pitch, (y + 0.5) * pitch
            r = pitch * 0.42
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    return out


def variants(cover: Image.Image) -> list[tuple[str, Image.Image]]:
    c = square(cover)
    rgb64 = ImageEnhance.Color(c.resize((64, 64), Image.Resampling.LANCZOS)).enhance(1.15)
    rgb32 = ImageEnhance.Color(c.resize((32, 32), Image.Resampling.LANCZOS)).enhance(1.15)
    grey32 = ImageOps.autocontrast(c.convert("L").resize((32, 32), Image.Resampling.LANCZOS))
    thresh = grey32.point(lambda v: 255 if v > 128 else 0).convert("1", dither=Image.Dither.NONE)
    dither = grey32.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
    red = (255, 40, 30)
    return [
        ("Original", c.resize((PANEL_PX, PANEL_PX), Image.Resampling.LANCZOS)),
        ("64x64 RGB (HUB75)", render_leds(rgb64)),
        ("32x32 RGB (HUB75)", render_leds(rgb32)),
        ("32x32 MAX7219 Schwelle", render_leds(thresh, red)),
        ("32x32 MAX7219 Dithering", render_leds(dither, red)),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="*")
    ap.add_argument("-o", "--output", default="preview.png")
    args = ap.parse_args()
    covers = [Image.open(p) for p in args.images] or synthetic_covers()
    rows = [variants(c) for c in covers]
    gap, label_h = 20, 40
    cols = len(rows[0])
    sheet = Image.new("RGB", (cols * (PANEL_PX + gap) + gap, len(rows) * (PANEL_PX + label_h + gap) + gap),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=22)
    for r, row in enumerate(rows):
        for c, (label, img) in enumerate(row):
            x = gap + c * (PANEL_PX + gap)
            y = gap + r * (PANEL_PX + label_h + gap)
            d.text((x, y), label, fill=(0, 0, 0), font=font)
            sheet.paste(img, (x, y + label_h))
    sheet.save(args.output)
    print(f"saved {Path(args.output).resolve()}")


if __name__ == "__main__":
    main()
