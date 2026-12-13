#!/usr/bin/env python3
"""Keeps the live Kocco on the profile up to date.

  python3 scripts/kocco_live.py act <hi|pet|tickle|party> <github login>   a visitor did something
  python3 scripts/kocco_live.py tick                                       an hour passed

State lives in data/kocco.json. Each run works out Kocco's mood, then rewrites
assets/status.svg and the block between the kocco markers in README.md. Nothing is
written when nothing changed, so the hourly run only commits when the mood moves.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "kocco.json"
REPO = "shrestha-kiran/shrestha-kiran"
SITE = "https://www.worldofaiagent.com"
HOME = ZoneInfo("America/Denver")        # where Kiran is; Kocco sleeps when it is night there
NIGHT = (23, 7)                          # asleep from 23:00 to 07:00
LINGER = timedelta(minutes=60)           # how long a visitor's action keeps its mood

ACTIONS = {  # action: (mood card, counter label, link label, past tense, headline)
    "hi": ("wave", "Hellos", "Say hi", "said hi", "Kocco says hi back."),
    "pet": ("pet", "Pets", "Pet it", "petted it", "Kocco is purring."),
    "tickle": ("tickle", "Tickles", "Tickle it", "tickled it", "Kocco can't stop laughing."),
    "party": ("party", "Parties", "Throw a party", "threw a party", "Kocco is throwing a party."),
}
INK, SOFT, MUTED, BLUE = "#F4F6FB", "#B9C2D6", "#8E99B3", "#7FA8FF"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def load():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"version": 0, "mood": "", "last": None, "counts": {a: 0 for a in ACTIONS}, "recent": []}


def is_night(now):
    hour = now.astimezone(HOME).hour
    return hour >= NIGHT[0] or hour < NIGHT[1]


def resolve(state, now):
    """Kocco's mood right now: the last visitor's action for an hour, then asleep or idle."""
    last = state["last"]
    if last and now - datetime.fromisoformat(last["at"]) < LINGER:
        return ACTIONS[last["what"]][0]
    return "sleepy" if is_night(now) else "idle"


def short(login):
    return login if len(login) <= 20 else login[:19] + "…"


def describe(state):
    """Headline and second line for the current mood."""
    mood, last = state["mood"], state["last"]
    if mood == "sleepy":
        return "Kocco is asleep.", "It is night where Kiran is. Wake it if you dare."
    if mood == "idle":
        return "Kocco is awake and bored.", "Nobody has poked it for a while. Go on."
    what = last["what"]
    woke = " and woke it up" if last.get("woke") else ""
    return ACTIONS[what][4], f"@{short(last['who'])} {ACTIONS[what][3]}{woke}."


def text(x, y, size, body, fill=INK, weight=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(body)}</text>'


def card(state):
    headline, line = describe(state)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 300" width="660" height="300">',
        f"<style>text{{font-family:{FONT}}}.dot{{animation:dot 1.6s ease-in-out infinite}}@keyframes dot{{50%{{opacity:.25}}}}</style>",
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#131F3A"/><stop offset="1" stop-color="#070B14"/></linearGradient></defs>',
        '<rect width="660" height="300" rx="22" fill="url(#g)"/>',
        '<circle class="dot" cx="35" cy="40" r="5" fill="#5BE3A0"/>',
        text(48, 44.5, 12, "KOCCO, LIVE", BLUE, 700, extra=' letter-spacing="1.4"'),
        text(30, 96, 29, headline, INK, 700),
        text(30, 124, 15.5, line, SOFT),
    ]
    for i, (action, spec) in enumerate(ACTIONS.items()):
        x = 30 + i * 84
        parts.append(f'<rect x="{x}" y="150" width="74" height="66" rx="12" fill="#FFFFFF" fill-opacity="0.05" stroke="#FFFFFF" stroke-opacity="0.08"/>')
        parts.append(text(x + 37, 181, 24, str(state["counts"][action]), INK, 700, "middle"))
        parts.append(text(x + 37, 202, 11.5, spec[1], MUTED, 500, "middle"))
    parts.append(text(396, 162, 11, "LAST VISITORS", MUTED, 700, extra=' letter-spacing="1.2"'))
    if state["recent"]:
        for i, visit in enumerate(state["recent"][:4]):
            parts.append(text(396, 186 + i * 22, 13.5, f"@{short(visit['who'])}", INK, 600))
            parts.append(text(630, 186 + i * 22, 12.5, ACTIONS[visit["what"]][3], MUTED, 400, "end"))
    else:
        parts.append(text(396, 186, 13.5, "Nobody yet. Be the first.", SOFT))
    parts.append(text(30, 266, 12.5, "Pick an action below. Kocco reacts here within a minute.", MUTED))
    return "".join(parts) + "</svg>"


def link(action):
    return (f"https://github.com/{REPO}/issues/new?title=kocco%7C{action}"
            "&body=Just+press+%22Submit+new+issue%22.+Kocco+reacts+on+the+profile+within+a+minute.")


def block(state):
    headline, line = describe(state)
    counts = ", ".join(f"{state['counts'][a]} {spec[1].lower()}" for a, spec in ACTIONS.items())
    links = "\n&nbsp;&nbsp;|&nbsp;&nbsp;".join(f'<a href="{link(a)}"><b>{spec[2]}</b></a>' for a, spec in ACTIONS.items())
    return f"""<!-- kocco:start -->
<h3 align="center">Kocco lives here. Go on, poke it.</h3>

<p align="center">
<a href="{SITE}"><img src="assets/kocco-{state['mood']}.svg" width="30%" alt="Kocco, a small blue 3D robot, right now."/></a> <a href="{SITE}"><img src="assets/status.svg?v={state['version']}" width="66%" alt="{escape(headline)} {escape(line)} So far: {counts}."/></a>
</p>

<p align="center">
{links}
<br/>
<sub>Each one opens a ready-made issue. Press Submit and Kocco reacts here within a minute. It sleeps at night.</sub>
</p>
<!-- kocco:end -->"""


def main():
    now = datetime.now(timezone.utc).replace(microsecond=0)
    state = load()
    before = json.dumps(state, sort_keys=True)
    reply = ""
    if sys.argv[1] == "act":
        action, who = sys.argv[2].strip().lower(), sys.argv[3]
        if action not in ACTIONS or not re.fullmatch(r"[A-Za-z0-9-]{1,39}(\[bot\])?", who):
            print("Kocco did not understand that. Use one of the links on the profile.")
            return
        visit = {"who": who, "what": action, "at": now.isoformat()}
        state["last"] = dict(visit, woke=resolve(state, now) == "sleepy")
        state["counts"][action] += 1
        state["recent"] = [visit] + state["recent"][:3]
        reply = f"{ACTIONS[action][4]} Thanks, @{who}. Look at the profile in a minute."
    state["mood"] = resolve(state, now)
    if json.dumps(state, sort_keys=True) != before:
        state["version"] += 1
        STATE.parent.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1) + "\n")
    (ROOT / "assets" / "status.svg").write_text(card(state))
    readme = ROOT / "README.md"
    readme.write_text(re.sub(r"<!-- kocco:start -->.*<!-- kocco:end -->", lambda _: block(state), readme.read_text(), flags=re.S))
    print(reply or f"mood: {state['mood']}")


main()
