#!/usr/bin/env python3
"""Builds assets/kocco-<mood>.svg: one small looping card of the real 3D Kocco per mood.

Each card plays a single-row sprite strip (assets/src/mood-<mood>.webp) forwards then
backwards, so the loop has no seam. scripts/kocco_live.py picks which card the profile shows.

Run: python3 scripts/build_moods.py
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAMES, CELL, FPS, SIZE, SHOWN = 90, 160, 30, 300, 250

for mood in ["idle", "sleepy", "wave", "pet", "tickle", "party"]:
    sheet = base64.b64encode((ROOT / "assets" / "src" / f"mood-{mood}.webp").read_bytes()).decode()
    edge = (SIZE - SHOWN) / 2
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}">'
        f"<style>.k{{animation:k {FRAMES / FPS}s steps({FRAMES}) infinite alternate}}"
        f"@keyframes k{{to{{transform:translateX(-{FRAMES * CELL}px)}}}}"
        "@media (prefers-reduced-motion:reduce){.k{animation:none}}</style>"
        '<defs><radialGradient id="g" cx="50%" cy="46%" r="70%"><stop offset="0" stop-color="#1B2C52"/>'
        '<stop offset="1" stop-color="#070B14"/></radialGradient></defs>'
        f'<rect width="{SIZE}" height="{SIZE}" rx="22" fill="url(#g)"/>'
        f'<svg x="{edge}" y="{edge}" width="{SHOWN}" height="{SHOWN}" viewBox="0 0 {CELL} {CELL}">'
        f'<g class="k"><image href="data:image/webp;base64,{sheet}" width="{FRAMES * CELL}" height="{CELL}"/></g></svg></svg>'
    )
    out = ROOT / "assets" / f"kocco-{mood}.svg"
    out.write_text(svg)
    print(out.name, f"{len(svg) / 1e6:.2f} MB")
