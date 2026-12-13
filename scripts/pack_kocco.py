#!/usr/bin/env python3
"""Packs recorded Kocco frames (PNG, transparent) into what the profile uses.

  python3 scripts/pack_kocco.py sheet <frames dir> assets/src/kocco-film.webp 30 176
  python3 scripts/pack_kocco.py loop  <frames dir> assets/kocco-wave.webp 16 260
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


mode, frames_dir, out, a, b = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
frames = [soften(Image.open(p), b) for p in sorted(frames_dir.glob("*.png"))]
if mode == "sheet":
    cols, size = a, b
    rows = -(-len(frames) // cols)
    sheet = Image.new("RGBA", (cols * size, rows * size), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % cols) * size, (i // cols) * size))
    sheet.save(out, "WEBP", quality=46, alpha_quality=60, method=4)
    print(out, len(frames), "frames", f"{cols}x{rows}", f"{out.stat().st_size / 1e6:.2f} MB")
else:
    fps = a
    frames[0].save(out, "WEBP", save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0, quality=62, method=3)
    print(out, len(frames), "frames", f"{out.stat().st_size / 1e6:.2f} MB")
