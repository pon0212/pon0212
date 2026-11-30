"""Lantern night over an old town: every active day releases a lantern, and busier days make bigger ones."""

from __future__ import annotations

import math
import random

from iso import AMBER, CREAM, INK, PANEL, PINK, PURPLE, RED, SANS, SKY, anim, keys, move, stars, svg, text, transform

W, H = 960, 380
RIVER = 316  # where the houses meet the water
LANTERN_COLOURS = [PINK, RED, AMBER, "#fb923c", PURPLE]


def lantern_size(level: int, lanterns: int) -> float:
    """Drawing scale for one lantern; all shrink a little when the sky gets crowded."""
    return round({1: 0.62, 2: 0.9, 3: 1.2, 4: 1.55}[level] * min(1.0, math.sqrt(90 / max(1, lanterns))), 3)


def lantern(date: str, level: int, crowd: int) -> str:
    """A lantern rising from the river on its own course, chosen by its date so it never jumps between runs."""
    rng = random.Random(date)
    size = lantern_size(level, crowd)
    colour = rng.choice(LANTERN_COLOURS)
    seconds = round(rng.uniform(16, 34), 2)
    begin = f'begin="-{rng.uniform(0, seconds):.2f}s"'
    start = rng.uniform(30, 930)
    drift = rng.uniform(-50, 50)
    path = f"{start:.0f},{RIVER + 28}; {start + drift:.0f},-40"
    body = (f'<ellipse rx="19" ry="21" fill="{colour}" opacity="0.18"/>'
            f'<ellipse rx="11" ry="13" fill="{colour}" stroke="{INK}"/>'
            f'<path d="M0,-13 V13 M-6,-11 Q-11,0 -6,11 M6,-11 Q11,0 6,11" fill="none" stroke="#ffe9a8" stroke-width="1.1"/>'
            f'<rect x="-6" y="-17" width="12" height="5" rx="1.5" fill="#7a5266" stroke="{INK}"/>'
            f'<rect x="-6" y="12" width="12" height="5" rx="1.5" fill="#7a5266" stroke="{INK}"/>'
            f'<path d="M0,17 v9 M-3,17 l-1,7 M3,17 l1,7" stroke="{AMBER}" stroke-width="1.2"/>')
    # fade in as it leaves the water, so a new lantern never pops into view
    return (f'<g class="lantern">{transform("translate", path, seconds, begin)}{anim("opacity", "0;1;1", seconds, keys(0, 0.06, 1) + " " + begin)}'
            f'<g>{transform("rotate", "-7;7;-7", round(rng.uniform(3, 5), 1))}<g transform="scale({size})">{body}</g></g></g>')


def sky() -> str:
    rng = random.Random("sky")
    return (f'<rect width="{W}" height="{H}" rx="16" fill="#181233"/>'
            + stars([(rng.uniform(20, 940), rng.uniform(16, 170)) for _ in range(26)])
            + '<circle cx="96" cy="66" r="30" fill="#ffe9a8"/><circle cx="86" cy="58" r="5" fill="#f3d98a"/>'
              '<circle cx="108" cy="78" r="7" fill="#f3d98a"/>')


def old_town() -> str:
    rng = random.Random("houses")
    body, x = "", -6
    while x < W:
        width, height = rng.randint(62, 100), rng.randint(46, 92)
        top = RIVER - height
        wall = rng.choice(["#4a2f4f", "#3d2a56", "#563646"])
        body += (f'<rect x="{x}" y="{top}" width="{width - 4}" height="{height}" fill="{wall}" stroke="{INK}"/>'
                 f'<path d="M{x - 8},{top + 3} Q{x + 8},{top - 2} {x + 14},{top - 17} H{x + width - 18} '
                 f'Q{x + width - 12},{top - 2} {x + width + 4},{top + 3} Z" fill="#8a4d4a" stroke="{INK}"/>')
        for wx in range(x + 10, x + width - 22, 24):
            body += (f'<rect x="{wx}" y="{top + 16}" width="14" height="18" rx="2" fill="{AMBER}" stroke="{INK}">'
                     f'{anim("opacity", "1;0.65;1", round(rng.uniform(2, 5), 1))}</rect>'
                     f'<path d="M{wx + 7},{top + 16} v18 M{wx},{top + 25} h14" stroke="{INK}"/>')
        x += width
    return body


def river() -> str:
    rng = random.Random("ripples")
    body = (f'<rect y="{RIVER}" width="{W}" height="{H - RIVER - 16}" fill="#1c2a5c"/>'
            f'<rect y="{H - 36}" width="{W}" height="36" rx="16" fill="#1c2a5c"/>')
    for _ in range(34):
        x, y = rng.uniform(0, 930), rng.uniform(RIVER + 6, H - 8)
        body += (f'<rect x="{x:.0f}" y="{y:.0f}" width="{rng.randint(14, 34)}" height="2.4" rx="1.2" '
                 f'fill="{rng.choice([AMBER, PINK, SKY])}" opacity="0.5">'
                 f'{anim("x", f"{x:.0f};{x + 16:.0f};{x:.0f}", round(rng.uniform(2.5, 5), 1))}</rect>')
    return body


def boat() -> str:
    """The cat, rowing up and down the river."""
    body = (f'<path d="M-46,0 H46 L30,14 H-30 Z" fill="#9a6b55" stroke="{INK}"/>'
            f'<path d="M-46,0 l-10,-9 M46,0 l10,-9" stroke="#9a6b55" stroke-width="4"/>'
            f'<ellipse cx="6" cy="-9" rx="14" ry="9" fill="#f0a25c" stroke="{INK}"/>'
            f'<circle cx="-8" cy="-15" r="9" fill="#f0a25c" stroke="{INK}"/>'
            f'<path d="M-15,-20 l1,-9 l7,6 z M-6,-23 l7,-6 l1,10 z" fill="#f0a25c" stroke="{INK}"/>'
            f'<circle cx="-11" cy="-16" r="1.4" fill="{INK}"/>')
    y, seconds = H - 32, 38
    turn = keys(0, 0.5) + ' calcMode="discrete"'

    def facing(direction: str, values: str, shown: int, flip: int) -> str:
        return (f'<g data-facing="{direction}" opacity="{shown}">{anim("opacity", values, seconds, turn)}'
                f'<g transform="scale({flip} 1)">{body}</g></g>')

    # drawn looking left, so the trip to the right uses a mirrored copy
    return (f'<g class="boat">{move(f"120,{y}; 820,{y}; 120,{y}", seconds)}<g>{move("0,0; 0,3; 0,0", 2.2)}'
            f'{facing("right", "1;0", 1, -1)}{facing("left", "0;1", 0, 1)}</g></g>')


def render_lanterns(username: str, total: int, weeks) -> str:
    active = [(date, level) for week in weeks for date, _count, level in week if level]
    # small ones first, so the big lanterns float in front of them
    flying = "".join(lantern(date, level, len(active)) for date, level in sorted(active, key=lambda day: day[1]))
    badge = (f'<rect x="704" y="24" width="228" height="44" rx="10" fill="{PANEL}" stroke="{PINK}"/>'
             + text(818, 53, f"{total} contributions", 20, PINK, SANS, 800, "middle"))
    return svg(W, H, f"Lantern night of {username}: {total} contributions in the last year, one lantern per active day",
               sky() + old_town() + river() + flying + boat() + badge)
