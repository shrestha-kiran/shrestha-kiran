#!/usr/bin/env python3
"""Builds the two profile images from the thumbnails in assets/src.

  assets/hero.svg  the woaa.social hero: Kocco with example posts in orbit
  assets/feed.svg  five example posts for a made-up bakery

Run: python3 scripts/build_assets.py
"""
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
FONT = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

INK = "#F4F6FB"
SOFT = "#B9C2D6"
MUTED = "#8E99B3"
BLUE = "#7FA8FF"
NIGHT = "#070B14"


def data(name):
    kind = "png" if name.endswith(".png") else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode((SRC / name).read_bytes()).decode()


def panel(w, h, ident):
    return (
        f'<defs><radialGradient id="{ident}" cx="50%" cy="42%" r="70%">'
        f'<stop offset="0" stop-color="#22355F"/><stop offset="0.45" stop-color="#101A30"/>'
        f'<stop offset="1" stop-color="{NIGHT}"/></radialGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="32" fill="url(#{ident})"/>'
    )


def hero():
    W, H = 1280, 716
    cx, cy, rx, ry = 640, 318, 446, 116
    cw, ch = 76, 128
    names = ["market", "barber", "bouquet", "croissant", "gym", "window", "chair", "slices", "dumbbell", "baguette", "scissors", "workout"]
    orbit = f"M{cx - rx} {cy} a{rx} {ry} 0 1 0 {rx * 2} 0 a{rx} {ry} 0 1 0 {-rx * 2} 0"
    defs = f'<clipPath id="r"><rect x="{-cw / 2}" y="{-ch / 2}" width="{cw}" height="{ch}" rx="10"/></clipPath>'
    defs += f'<clipPath id="back"><rect x="0" y="0" width="{W}" height="{cy}"/></clipPath>'
    defs += f'<clipPath id="front"><rect x="0" y="{cy}" width="{W}" height="{H - cy}"/></clipPath>'
    for n in names:
        defs += (
            f'<g id="c-{n}"><image href="{data(f"orbit-{n}.jpg")}" x="{-cw / 2}" y="{-ch / 2}" width="{cw}" height="{ch}" clip-path="url(#r)"/>'
            f'<rect x="{-cw / 2}" y="{-ch / 2}" width="{cw}" height="{ch}" rx="10" fill="none" stroke="#FFFFFF" stroke-opacity="0.22"/></g>'
        )
    turn = 48
    cards = "".join(
        f'<g class="card" style="animation-delay:-{i * turn / len(names):.2f}s"><g class="size" style="animation-delay:-{i * turn / len(names):.2f}s"><use href="#c-{n}"/></g></g>'
        for i, n in enumerate(names)
    )
    style = f"""
text{{font-family:{FONT}}}
.card{{offset-path:path('{orbit}');offset-rotate:0deg;animation:orbit {turn}s linear infinite}}
.size{{animation:depth {turn}s linear infinite}}
.kocco{{animation:bob 5s ease-in-out infinite alternate}}
@keyframes orbit{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
@keyframes depth{{0%{{transform:scale(.84);opacity:.8}}25%{{transform:scale(1.16);opacity:1}}50%{{transform:scale(.84);opacity:.8}}75%{{transform:scale(.56);opacity:.5}}100%{{transform:scale(.84);opacity:.8}}}}
@keyframes bob{{from{{transform:translateY(-6px)}}to{{transform:translateY(6px)}}}}
@media (prefers-reduced-motion:reduce){{.card,.size,.kocco{{animation-play-state:paused}}}}
"""
    body = (
        panel(W, H, "sky")
        + f'<text x="{cx}" y="122" text-anchor="middle" font-size="92" font-weight="700" letter-spacing="-4" fill="{INK}">Your website in.</text>'
        + f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#FFFFFF" stroke-opacity="0.06"/>'
        + f'<g clip-path="url(#back)">{cards}</g>'
        + f'<g class="kocco"><image href="{data("kocco.png")}" x="{cx - 104}" y="{cy - 112}" width="208" height="208"/>'
        + f'<g transform="translate({cx + 86} {cy - 118})"><rect width="132" height="36" rx="10" fill="#E9EDF6"/><path d="M18 36l0 9 10-9z" fill="#E9EDF6"/>'
        + f'<text x="66" y="24" text-anchor="middle" font-size="16" font-weight="600" fill="#101A30">Hi! I’m Kocco.</text></g></g>'
        + f'<g clip-path="url(#front)">{cards}</g>'
        + f'<text x="{cx}" y="560" text-anchor="middle" font-size="92" font-weight="700" letter-spacing="-4" fill="{SOFT}">Your marketing out.</text>'
        + f'<text x="{cx}" y="612" text-anchor="middle" font-size="23" fill="{SOFT}">Kocco reads your website, then makes and publishes your videos, photos and posts every day.</text>'
        + f'<g transform="translate({cx - 270} 638)"><rect width="540" height="56" rx="28" fill="#05080F" stroke="#31456F" stroke-width="1.5"/>'
        + f'<text x="26" y="35" font-size="19" fill="{INK}">https://</text><text x="98" y="35" font-size="19" fill="{MUTED}">yourbusiness.com</text>'
        + f'<rect x="276" y="6" width="258" height="44" rx="22" fill="{BLUE}"/>'
        + f'<text x="405" y="34" text-anchor="middle" font-size="18" font-weight="600" fill="#0B1220">Start with your website</text></g>'
    )
    alt = "woaa.social. Your website in, your marketing out. Kocco, a small blue robot, with example posts circling it."
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}"><style>{style}</style><defs>{defs}</defs>{body}</svg>\n'


POSTS = [
    ("Video", "feed-market.jpg", ["POV: the first", "tray at 7am"], ["Out of the oven, onto the", "counter, gone by nine."]),
    ("Image", "feed-croissant.jpg", ["Forty layers", "of butter"], ["Laminated by hand. Croissant", "Wednesday is back."]),
    ("Carousel, 5 slides", "feed-slices.jpg", ["36 hours,", "slide by slide"], ["From flour to first slice,", "one step per slide."]),
    ("Text post", None, ["Good bread", "takes time.", "Ours takes", "36 hours."], ["Pick up a loaf, Tuesday", "to Saturday."]),
    ("Image", "feed-window.jpg", ["Open till 3,", "Tuesday", "to Saturday"], ["The window is full. Come", "early for the croissants."]),
]


def feed():
    cw, ch, gap, pad = 224, 372, 24, 32
    W, H = pad * 2 + cw * 5 + gap * 4, ch + pad * 2
    defs = (
        f'<clipPath id="card"><rect width="{cw}" height="{ch}" rx="16"/></clipPath>'
        '<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.3" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0.82"/></linearGradient>'
        '<linearGradient id="plain" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#05080F"/><stop offset="1" stop-color="#1B2C52"/></linearGradient>'
    )
    out = panel(W, H, "sky2")
    for i, (kind, image, title, caption) in enumerate(POSTS):
        x = pad + i * (cw + gap)
        g = f'<g transform="translate({x} {pad})"><g clip-path="url(#card)">'
        if image:
            g += f'<image href="{data(image)}" width="{cw}" height="{ch}" preserveAspectRatio="xMidYMid slice"/><rect width="{cw}" height="{ch}" fill="url(#shade)"/>'
        else:
            g += f'<rect width="{cw}" height="{ch}" fill="url(#plain)"/>'
        g += "</g>"
        g += f'<rect width="{cw}" height="{ch}" rx="16" fill="none" stroke="#FFFFFF" stroke-opacity="0.16"/>'
        chip = len(kind) * 7.2 + 22
        g += f'<rect x="12" y="12" width="{chip:.0f}" height="24" rx="12" fill="#05080F" fill-opacity="0.78"/>'
        g += f'<text x="{12 + chip / 2:.0f}" y="29" text-anchor="middle" font-size="13" fill="{INK}">{kind}</text>'
        size = 30 if image is None else 24
        lead = size * 1.12
        cap_y = ch - 18 - (len(caption) - 1) * 17
        handle_y = cap_y - 22
        top = (118 if image is None else handle_y - 28 - (len(title) - 1) * lead)
        for n, line in enumerate(title):
            g += f'<text x="14" y="{top + n * lead:.0f}" font-size="{size}" font-weight="700" letter-spacing="-0.6" fill="{INK}">{line}</text>'
        g += f'<text x="14" y="{handle_y}" font-size="14" font-weight="600" fill="{INK}">@ridgeviewkitchen</text>'
        for n, line in enumerate(caption):
            g += f'<text x="14" y="{cap_y + n * 17}" font-size="13" fill="{SOFT}">{line}</text>'
        out += g + "</g>"
    alt = "Five example posts for a made-up bakery: a video, two images, a carousel and a text post."
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}"><style>text{{font-family:{FONT}}}</style><defs>{defs}</defs>{out}</svg>\n'


if __name__ == "__main__":
    (ROOT / "assets" / "hero.svg").write_text(hero())
    (ROOT / "assets" / "feed.svg").write_text(feed())
    print("wrote assets/hero.svg and assets/feed.svg")
