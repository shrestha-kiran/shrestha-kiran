#!/usr/bin/env python3
"""Builds assets/film.svg: an 18 second looping film starring the real 3D Kocco.

Kocco is a sprite sheet (assets/src/kocco-film.webp, 216 frames recorded from the
product's own 3D avatar). Everything else is SVG animated with CSS on one 18 s clock:

   0.0  Kocco waves            3.0  a website address is typed
   6.5  Kocco reads it, the business book fills in
  10.5  Kocco celebrates, posts fly out
  13.4  the headline lands     17.5  fade and loop

Run: python3 scripts/build_film.py
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
W, H, T = 1280, 760, 18.0
COLS, ROWS, CELL = 30, 18, 176          # sprite sheet layout
KX, KY, KSIZE = 640, 322, 348           # where Kocco stands and how big

INK, SOFT, MUTED, BLUE, NIGHT = "#F4F6FB", "#B9C2D6", "#8E99B3", "#7FA8FF", "#070B14"
FONT = "'Inter woaa',Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def uri(name, kind):
    return f"data:{kind};base64," + base64.b64encode((SRC / name).read_bytes()).decode()


def pct(seconds):
    return f"{max(0.0, min(100.0, seconds / T * 100)):.3f}%"


RULES = []


def show(name, start, end, enter="translateY(14px) scale(.96)", fade=0.35):
    """Keyframes for something that is on screen from `start` to `end` seconds."""
    RULES.append(
        f"@keyframes {name}{{0%,{pct(start)}{{opacity:0;transform:{enter}}}"
        f"{pct(start + fade)},{pct(end)}{{opacity:1;transform:none}}"
        f"{pct(end + fade)},100%{{opacity:0;transform:none}}}}"
    )
    return f".{name}{{opacity:0;transform-box:fill-box;transform-origin:center;animation:{name} {T}s linear infinite}}"


def text(x, y, size, body, fill=INK, weight=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{body}</text>'


def bubble(cls, line):
    w = len(line) * 10.4 + 40
    x, y = KX - w / 2, 78
    return (f'<g class="{cls}"><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="48" rx="14" fill="#E9EDF6"/>'
            f'<path d="M{KX - 9} {y + 47}l9 12 9-12z" fill="#E9EDF6"/>'
            + text(KX, y + 31, 20, line, "#101A30", 600, "middle") + "</g>")


def build():
    css = [
        f"@font-face{{font-family:'Inter woaa';font-weight:400 700;src:url({uri('inter.woff2', 'font/woff2')}) format('woff2')}}",
        f"text{{font-family:{FONT}}}",
        f".cols{{animation:cols {T / ROWS}s steps({COLS}) infinite}}.rows{{animation:rows {T}s steps({ROWS}) infinite}}",
        f"@keyframes cols{{to{{transform:translateX(-{COLS * CELL}px)}}}}@keyframes rows{{to{{transform:translateY(-{ROWS * CELL}px)}}}}",
    ]
    body = []

    # stage
    body.append(
        f'<defs><radialGradient id="sky" cx="50%" cy="44%" r="72%"><stop offset="0" stop-color="#22355F"/>'
        f'<stop offset="0.45" stop-color="#101A30"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>'
        f'<clipPath id="card"><rect x="-52" y="-87" width="104" height="174" rx="12"/></clipPath>'
        f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.35" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.85"/></linearGradient>'
        f'<linearGradient id="plain" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#05080F"/><stop offset="1" stop-color="#22386B"/></linearGradient></defs>'
        f'<rect width="{W}" height="{H}" rx="32" fill="url(#sky)"/>'
        f'<ellipse cx="{KX}" cy="{KY + 8}" rx="330" ry="92" fill="none" stroke="#FFFFFF" stroke-opacity="0.07"/>'
        f'<ellipse cx="{KX}" cy="{KY + 8}" rx="470" ry="132" fill="none" stroke="#FFFFFF" stroke-opacity="0.04"/>'
        + text(48, 62, 20, "woaa.social", SOFT, 600)
    )

    # the business book, left
    css.append(show("book", 6.8, 17.3))
    facts = [("Our sourdough ferments for 36 hours.", "ridgeview.example/about", 7.5),
             ("Croissants come out of the oven at 7.", "ridgeview.example/menu", 8.4),
             ("Open Tuesday to Saturday, 7am to 3pm.", "ridgeview.example/visit", 9.3)]
    book = (f'<g class="book"><rect x="56" y="186" width="356" height="318" rx="18" fill="#0A1120" stroke="#FFFFFF" stroke-opacity="0.14"/>'
            + text(80, 226, 14, "Business book", BLUE, 600) + text(80, 252, 21, "Ridgeview Kitchen", INK, 600))
    for i, (fact, source, at) in enumerate(facts):
        css.append(show(f"fact{i}", at, 17.3, "translateX(-14px)"))
        y = 292 + i * 70
        book += (f'<g class="fact{i}"><rect x="80" y="{y - 20}" width="3" height="42" rx="1.5" fill="{BLUE}"/>'
                 + text(96, y, 16, fact, INK, 500) + text(96, y + 22, 13, source, MUTED) + "</g>")
    body.append(book + "</g>")

    # the posts, right
    posts = [("feed-market.jpg", "Video", ["POV: the first", "tray at 7am"], 934, 262, -7),
             ("feed-croissant.jpg", "Image", ["Forty layers", "of butter"], 1052, 240, 0),
             ("feed-slices.jpg", "Carousel", ["36 hours,", "slide by slide"], 1170, 262, 7),
             (None, "Text post", ["Good bread", "takes time."], 992, 452, -4),
             ("feed-window.jpg", "Image", ["Open till 3,", "Tue to Sat"], 1112, 452, 4)]
    for i, (image, kind, title, x, y, tilt) in enumerate(posts):
        css.append(show(f"post{i}", 10.8 + i * 0.28, 17.3, f"translate({KX - x}px,{KY - y}px) scale(.2)", 0.55))
        fill = (f'<image href="{uri(image, "image/jpeg")}" x="-52" y="-87" width="104" height="174" preserveAspectRatio="xMidYMid slice" clip-path="url(#card)"/>'
                f'<rect x="-52" y="-87" width="104" height="174" rx="12" fill="url(#shade)"/>') if image else '<rect x="-52" y="-87" width="104" height="174" rx="12" fill="url(#plain)"/>'
        chip = len(kind) * 6.3 + 16
        card = (f'<g class="post{i}"><g transform="translate({x} {y}) rotate({tilt})">{fill}'
                f'<rect x="-52" y="-87" width="104" height="174" rx="12" fill="none" stroke="#FFFFFF" stroke-opacity="0.22"/>'
                f'<rect x="-45" y="-80" width="{chip:.0f}" height="19" rx="9.5" fill="#05080F" fill-opacity="0.8"/>'
                + text(-45 + chip / 2, -66.5, 11, kind, INK, 500, "middle")
                + "".join(text(-44, 44 + n * 16, 14, line, INK, 700) for n, line in enumerate(title))
                + text(-44, 78, 9.5, "@ridgeviewkitchen", SOFT, 500) + "</g></g>")
        body.append(card)

    # pages flying from the address bar into Kocco while it reads
    for i, page in enumerate(["/about", "/menu", "/visit", "reviews"]):
        start = 6.7 + i * 0.75
        name = f"page{i}"
        dx = (-150, -50, 50, 150)[i]
        RULES.append(f"@keyframes {name}{{0%,{pct(start)}{{opacity:0;transform:translate({dx}px,0)}}{pct(start + .25)}{{opacity:1;transform:translate({dx}px,-30px)}}"
                     f"{pct(start + 1.2)}{{opacity:1;transform:translate({dx * .25:.0f}px,-170px) scale(.8)}}{pct(start + 1.5)},100%{{opacity:0;transform:translate(0,-215px) scale(.3)}}}}")
        css.append(f".{name}{{opacity:0;transform-box:fill-box;transform-origin:center;animation:{name} {T}s linear infinite}}")
        w = len(page) * 9 + 26
        body.append(f'<g class="{name}"><rect x="{KX - w / 2:.0f}" y="528" width="{w:.0f}" height="30" rx="15" fill="#16233F" stroke="{BLUE}" stroke-opacity="0.6"/>'
                    + text(KX, 548, 15, page, INK, 500, "middle") + "</g>")

    # Kocco: a window onto the sprite sheet
    body.append(
        f'<svg x="{KX - KSIZE / 2}" y="{KY - KSIZE / 2}" width="{KSIZE}" height="{KSIZE}" viewBox="0 0 {CELL} {CELL}">'
        f'<g class="rows"><g class="cols"><image href="{uri("kocco-film.webp", "image/webp")}" width="{COLS * CELL}" height="{ROWS * CELL}"/></g></g></svg>'
    )

    # what Kocco says
    for i, (line, start, end) in enumerate([("Hi! I’m Kocco.", 0.4, 2.7), ("Paste your website.", 3.2, 6.1),
                                              ("I read websites for fun.", 6.8, 10.1), ("I turn it into a month of posts.", 10.8, 13.1)]):
        css.append(show(f"say{i}", start, end, "translateY(8px) scale(.9)", 0.25))
        body.append(bubble(f"say{i}", line))

    # the address bar, typed
    css.append(show("bar", 3.0, 12.9))
    url = "ridgeview.example"
    RULES.append(f"@keyframes type{{0%,{pct(3.5)}{{transform:translateX(0)}}{pct(5.9)},100%{{transform:translateX({len(url) * 11.1:.0f}px)}}}}")
    RULES.append(f"@keyframes press{{0%,{pct(6.1)}{{transform:scale(1)}}{pct(6.25)}{{transform:scale(.93)}}{pct(6.5)},100%{{transform:scale(1)}}}}")
    css.append(f".cover{{animation:type {T}s steps({len(url)}) infinite}}.press{{transform-box:fill-box;transform-origin:center;animation:press {T}s linear infinite}}")
    bx, by, bw = KX - 270, 566, 540
    body.append(
        f'<g class="bar"><rect x="{bx}" y="{by}" width="{bw}" height="58" rx="29" fill="#05080F" stroke="#31456F" stroke-width="1.5"/>'
        + text(bx + 26, by + 36, 19, "https://", INK) + text(bx + 100, by + 36, 19, url, INK, 400, "start", ' font-family="ui-monospace,Menlo,Consolas,monospace"')
        + f'<g class="cover"><rect x="{bx + 98}" y="{by + 12}" width="250" height="34" fill="#05080F"/><rect x="{bx + 99}" y="{by + 16}" width="2" height="26" fill="{BLUE}"/></g>'
        + f'<g class="press"><rect x="{bx + bw - 176}" y="{by + 7}" width="169" height="44" rx="22" fill="{BLUE}"/>'
        + text(bx + bw - 91.5, by + 35, 17, "Read my site", "#0B1220", 600, "middle") + "</g></g>"
    )

    # the headline and the way in
    css.append(show("line1", 13.4, 17.3, "translateY(-18px)"))
    css.append(show("line2", 13.9, 17.3, "translateY(18px)"))
    css.append(show("cta", 14.4, 17.3))
    body.append(f'<g class="line1">' + text(KX, 116, 78, "Your website in.", INK, 700, "middle", ' letter-spacing="-3.4"') + "</g>")
    body.append(f'<g class="line2">' + text(KX, 716, 78, "Your marketing out.", SOFT, 700, "middle", ' letter-spacing="-3.4"') + "</g>")
    body.append(
        f'<g class="cta"><rect x="{KX - 150}" y="570" width="300" height="52" rx="26" fill="{BLUE}"/>'
        + text(KX, 603, 19, "Start with your website", "#0B1220", 600, "middle") + "</g>"
    )

    # curtain between loops
    RULES.append(f"@keyframes curtain{{0%{{opacity:1}}{pct(0.45)},{pct(17.45)}{{opacity:0}}{pct(17.9)},100%{{opacity:1}}}}")
    css.append(f".curtain{{opacity:0;animation:curtain {T}s linear infinite}}")
    body.append(f'<rect class="curtain" width="{W}" height="{H}" rx="32" fill="{NIGHT}"/>')

    # with reduced motion: no clock, show the finished picture
    still = ("@media (prefers-reduced-motion:reduce){*{animation:none!important}"
             ".book,.fact0,.fact1,.fact2,.post0,.post1,.post2,.post3,.post4,.line1,.line2,.cta{opacity:1!important}}")
    alt = ("A short film. Kocco, a small blue 3D robot, waves, reads a bakery's website into a business book, "
           "then sends out a set of posts. Your website in, your marketing out.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">'
            f'<style>{"".join(css)}{"".join(RULES)}{still}</style>{"".join(body)}</svg>\n')


if __name__ == "__main__":
    out = ROOT / "assets" / "film.svg"
    out.write_text(build())
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1e6:.2f} MB)")
