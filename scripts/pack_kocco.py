#!/usr/bin/env python3
"""Packs recorded Kocco frames (PNG, transparent) into the sprite sheets the film plays.

  python3 scripts/pack_kocco.py <frames dir> assets/src/kocco-film 18 216 180

writes kocco-film-0.webp, kocco-film-1.webp ... each holding 180 frames, 18 to a row,
216 px a frame. Several sheets keep each image small enough for phones to decode.
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def soften(frame, size):
    """Resize and fade the outer edge, so the glow never shows the square it was rendered in."""
    frame = frame.convert("RGBA").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    inset = int(size * 0.03)
    ImageDraw.Draw(mask).ellipse([inset, inset, size - inset, size - inset], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(size * 0.03))
    frame.putalpha(ImageChops.multiply(frame.getchannel("A"), mask))
    return frame


frames_dir, prefix = Path(sys.argv[1]), sys.argv[2]
cols, size, per = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
paths = sorted(frames_dir.glob("*.png"))
for n in range(0, len(paths), per):
    frames = [soften(Image.open(p), size) for p in paths[n:n + per]]
    sheet = Image.new("RGBA", (cols * size, -(-len(frames) // cols) * size), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % cols) * size, (i // cols) * size))
    out = Path(f"{prefix}-{n // per}.webp")
    sheet.save(out, "WEBP", quality=36, alpha_quality=50, method=4)
    print(out, len(frames), "frames", sheet.size, f"{out.stat().st_size / 1e6:.2f} MB")
