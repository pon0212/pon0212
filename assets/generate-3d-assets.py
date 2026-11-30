#!/usr/bin/env python3
"""Generate the static animated SVGs for the profile README (standard library only).

Outputs:
  - assets/hero-3d.svg            (scene_hero.py)
  - assets/security-loop-3d.svg   (scene_orbits.py)
  - assets/stack-orbit-3d.svg     (scene_orbits.py)
  - assets/projects-3d.svg
  - assets/footer-3d.svg
"""

from __future__ import annotations

from pathlib import Path

import scene_hero
import scene_orbits
from iso import (AMBER, CREAM, DIM, INK, LILAC, MINT, MONO, MUTED, PINK, PURPLE, RED, SANS, SKY, Iso, anim, keys, move,
                 shade, stars, svg, text, transform)

OUT_DIR = Path(__file__).resolve().parent


# ---- Featured projects: one small moving diorama per repository ----

def globe(g: Iso) -> str:
    s = g.box(18, -4, 0, 22, 14, 20, "#c9755b") + g.box(25, -1, 20, 8, 8, 4, "#8a4d3c")
    s += g.box(-20, -20, 0, 18, 18, 6, "#4b3d6e")
    cx, cy = g.P(-11, -11, 34)
    plane = lambda front: (
        f'<g opacity="{1 if front else 0}">'
        f'<animateMotion dur="4s" repeatCount="indefinite" rotate="auto" path="M {cx + 40},{cy} A 40,15 -14 1,1 {cx - 40},{cy} A 40,15 -14 1,1 {cx + 40},{cy}"/>'
        f'{anim("opacity", "1;0" if front else "0;1", 4, keys(0, 0.5) + " calcMode=\'discrete\'")}'
        f'<path d="M9,0 L-6,-3 L-9,-10 L-11,-9 L-9,-2 L-12,0 L-9,2 L-11,9 L-9,10 L-6,3 Z" fill="{CREAM}" stroke="{INK}"/></g>')
    sphere = (f'<line x1="{cx}" y1="{cy + 22}" x2="{cx}" y2="{cy + 28}" stroke="#4b3d6e" stroke-width="4"/>'
              f'<circle cx="{cx}" cy="{cy}" r="23" fill="#38a8d8" stroke="{INK}"/>')
    for begin in (0, 1.2, 2.4):
        sphere += (f'<ellipse cx="{cx}" cy="{cy}" rx="23" ry="23" fill="none" stroke="#bdeaff" stroke-width="1.2" opacity="0.8">'
                   f'{anim("rx", "23;0;23", 3.6, f"begin=\'-{begin}s\'")}</ellipse>')
    sphere += f'<path d="M{cx - 21},{cy - 9} h42 M{cx - 21},{cy + 9} h42" stroke="#bdeaff" stroke-width="1" opacity="0.7"/>'
    return s + plane(False) + sphere + plane(True)


def tour_map(g: Iso) -> str:
    s = g.floor(0.5, f'<rect x="-42" y="-42" width="84" height="84" rx="4" fill="#e9dcc3" stroke="{INK}"/>'
                     f'<path d="M-42,-6 q22,-16 40,2 t44,-8 v26 q-22,16 -42,0 t-42,6 z" fill="#9fd8e8"/>'
                     f'<path d="M-34,24 H34" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="6 5">{anim("stroke-dashoffset", "0;-22", 1)}</path>')
    px, py = g.P(-14, -24, 4)
    s += (f'<ellipse cx="{px}" cy="{py + 4}" rx="7" ry="3" fill="{INK}" opacity="0.3">{anim("rx", "7;3;7", 1.3)}</ellipse>'
          f'<g transform="translate({px} {py})"><g>{move("0,0; 0,-14; 0,0", 1.3)}'
          f'<path d="M0,0 C-4,-10 -12,-14 -12,-24 a12,12 0 1,1 24,0 C12,-14 4,-10 0,0 Z" fill="{PINK}" stroke="{INK}"/>'
          f'<circle cy="-24" r="4.5" fill="{CREAM}"/></g></g>')
    bus = g.box(-34, 17, 5, 28, 14, 17, AMBER)
    bus += g.wall_y(31, "".join(f'<rect x="{-31 + i * 8}" y="-19" width="5" height="6" fill="#bdeaff"/>' for i in range(3)))
    for wx in (-28, -12):
        x, y = g.P(wx, 31, 5)
        bus += f'<ellipse cx="{x}" cy="{y}" rx="3.6" ry="4.4" fill="{INK}"/>'
    travel = 40
    s += f'<g>{move(f"0,0; {travel * 0.866:.1f},{travel * 0.5}; 0,0", 5)}<g>{move("0,0; 0,-1.5; 0,0", 0.35)}{bus}</g></g>'
    return s


def bubble_sort_frames(values: list[int]) -> list[list[int]]:
    """Slot of every bar after each swap of a bubble sort, starting with the unsorted order."""
    order = list(range(len(values)))
    frames = [list(range(len(values)))]
    for end in range(len(values) - 1, 0, -1):
        for i in range(end):
            if values[order[i]] > values[order[i + 1]]:
                order[i], order[i + 1] = order[i + 1], order[i]
                frames.append([order.index(bar) for bar in range(len(values))])
    return frames


def sorting(g: Iso) -> str:
    values = [38, 14, 52, 24, 44]
    colours = {14: SKY, 24: MINT, 38: AMBER, 44: PINK, 52: PURPLE}
    frames = bubble_sort_frames(values)
    # hold the unsorted row, play each swap, hold the sorted row, then slide back
    sequence = [frames[0]] + frames + [frames[-1], frames[-1], frames[0]]
    times = [i / (len(sequence) - 1) for i in range(len(sequence))]
    step = 22
    s = ""
    origin = g.P(0, 0, 0)
    for bar, value in enumerate(values):
        positions, stamps = [], []
        for n, frame in enumerate(sequence):
            x = (frame[bar] - 2) * step
            if n and frame[bar] > sequence[n - 1][bar]:  # the bar moving right hops over
                before = (sequence[n - 1][bar] - 2) * step
                positions.append(f"{(before + x) / 2:.1f},-16")
                stamps.append((times[n - 1] + times[n]) / 2)
            positions.append(f"{x:.1f},0")
            stamps.append(times[n])
        at = Iso(*origin)
        body = at.box(-7, -7, 0, 14, 14, value, colours[value])
        start = (bar - 2) * step
        s += (f'<g transform="translate({start} 0)">'
              f'<animateTransform attributeName="transform" type="translate" values="{"; ".join(positions)}" {keys(*stamps)} dur="9s" repeatCount="indefinite"/>'
              f'{body}</g>')
    return s


def network(g: Iso) -> str:
    ox, oy = g.P(0, 0, 0)
    s = (f'<path d="M{ox - 44},{oy + 2} q44,30 88,0" fill="none" stroke="{LILAC}" stroke-width="3" stroke-dasharray="6 5">'
         f'{anim("stroke-dashoffset", "0;22", 0.9)}</path>')
    for side, screen in [(-1, MINT), (1, PINK)]:
        pc = Iso(ox + side * 46, oy - 2)
        s += pc.box(-12, -12, 0, 24, 24, 5, "#4b3d6e") + pc.box(-4, -4, 5, 8, 8, 9, "#4b3d6e")
        s += pc.box(-19, -4, 14, 38, 8, 28, "#d7c9e8")
        s += pc.wall_y(4, '<rect x="-15" y="-38" width="30" height="20" fill="#120f1f"/>' + "".join(
            f'<rect x="-11" y="{-34 + i * 5}" width="4" height="2.4" fill="{screen}">{anim("width", "4;22;4", 1.4 + i * 0.5)}</rect>'
            for i in range(3)))
    for begin, path, colour in [(0, f"M{ox - 40},{oy - 46} Q{ox},{oy - 92} {ox + 40},{oy - 46}", MINT),
                                (1, f"M{ox + 40},{oy - 46} Q{ox},{oy - 70} {ox - 40},{oy - 46}", PINK)]:
        s += (f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1" stroke-dasharray="2 5" opacity="0.5"/>'
              f'<g><animateMotion dur="2s" begin="-{begin}s" repeatCount="indefinite" path="{path}"/>'
              f'<rect x="-8" y="-5.5" width="16" height="11" rx="2" fill="{colour}" stroke="{INK}"/>'
              f'<path d="M-8,-5 L0,1 L8,-5" fill="none" stroke="{INK}"/></g>')
    return s


def circuit(g: Iso) -> str:
    s = g.box(-38, -38, 0, 76, 76, 6, "#1f8a62")
    traces = "".join(
        f'<path d="{d}" fill="none" stroke="#8ff0c4" stroke-width="1.8" stroke-dasharray="5 4">{anim("stroke-dashoffset", "0;-18", t)}</path>'
        for d, t in [("M-14,-4 H-32 V-30", 0.8), ("M14,6 H30 V30", 1.1), ("M-4,14 V30 H-28", 0.9), ("M4,-14 V-30 H28", 1.3)])
    s += g.floor(6.5, traces)
    s += g.box(-15, -15, 6, 30, 30, 9, "#2a2438")
    s += g.floor(15.5, f'<circle cx="-8" cy="-8" r="2.4" fill="{CREAM}"/>' + text(0, 6, "MCU", 9, CREAM, MONO, 700, "middle"))
    for i, (x, y, colour) in enumerate([(22, -30, RED), (30, -14, AMBER), (-32, 22, MINT)]):
        s += g.box(x - 3, y - 3, 6, 6, 6, 5, "#d7c9e8")
        lx, ly = g.P(x, y, 14)
        s += f'<circle cx="{lx}" cy="{ly}" r="4" fill="{colour}" stroke="{INK}">{anim("opacity", "1;0.15;0.15", 1.2, f"begin=\'-{i * 0.4}s\' calcMode=\'discrete\'")}</circle>'
    cx, cy = g.P(0, 0, 38)
    for i, r in enumerate([9, 17, 25]):
        s += (f'<path d="M{cx - r},{cy - r * 0.35} Q{cx},{cy - r * 1.35} {cx + r},{cy - r * 0.35}" fill="none" stroke="{SKY}" stroke-width="3" stroke-linecap="round" opacity="0.2">'
              f'{anim("opacity", "0.15;1;0.15", 1.5, f"begin=\'{i * 0.25}s\'")}</path>')
    s += f'<circle cx="{cx}" cy="{cy}" r="3" fill="{SKY}"/>'
    return s


PROJECTS = [
    ("V-Travel", "C#", globe, SKY),
    ("QLTour", "Python", tour_map, AMBER),
    ("DO_AN_CTDL-GT", "C++", sorting, MINT),
    ("LTM", "C#", network, PINK),
    ("IOT", "C++ / ESP32", circuit, MINT),
]


def generate_projects() -> str:
    body = stars([(40, 40), (180, 26), (300, 52), (668, 30), (780, 54), (925, 34), (60, 340), (905, 322), (150, 420), (840, 430)])
    spots = [(240, 112), (480, 112), (720, 112), (360, 318), (600, 318)]
    for (name, lang, draw, accent), (cx, cy) in zip(PROJECTS, spots):
        g = Iso(cx, cy)
        body += g.island(50) + g.floor(0.2, f'<rect x="-45" y="-45" width="90" height="90" rx="6" fill="none" stroke="{accent}" stroke-width="1.5" opacity="0.5"/>')
        body += draw(g)
        body += text(cx, cy + 84, name, 14, CREAM, SANS, 700, "middle") + text(cx, cy + 102, lang, 12, accent, MONO, 400, "middle")
    return svg(960, 438, "Featured projects: " + ", ".join(p[0] for p in PROJECTS), body)


# ---- Footer: rooftops at night ----

def skyline() -> str:
    s = ""
    x = 188
    for i, (width, height) in enumerate([(46, 44), (34, 66), (54, 34), (30, 54), (62, 46), (36, 72), (48, 30), (40, 58), (58, 40), (32, 64), (50, 36), (44, 50)]):
        top = 240 - height
        s += f'<rect x="{x}" y="{top}" width="{width}" height="{height}" fill="{"#251c38" if i % 2 else "#2e2346"}"/>'
        for row in range((height - 8) // 12):
            for col in range((width - 6) // 11):
                if (row * 3 + col * 5 + i) % 4 == 0:
                    s += (f'<rect x="{x + 6 + col * 11}" y="{top + 7 + row * 12}" width="4" height="5" fill="{AMBER}">'
                          f'{anim("opacity", "1;1;0.1;1", round(3 + (row + col * 2 + i) % 7 * 0.9, 1))}</rect>')
        x += width + 2
    return s


def generate_footer() -> str:
    left, right = Iso(96, 168), Iso(864, 168)
    body = stars([(30, 30), (110, 62), (190, 24), (262, 130), (350, 34), (610, 22), (690, 128), (770, 40), (850, 70), (930, 28), (60, 112), (905, 110)])
    body += (f'<line x1="0" y1="0" x2="30" y2="-11" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" opacity="0">'
             f'{move("330,20; 330,20; 150,86", 6, keys(0, 0.8, 1))}{anim("opacity", "0;0;1;0", 6, keys(0, 0.8, 0.86, 1))}</line>')
    body += (f'<circle cx="810" cy="46" r="17" fill="#ffe9a8"/><circle cx="803" cy="40" r="15" fill="#16111f"/>')
    body += skyline()

    # left rooftop: the cat from the header and a turning antenna
    body += left.island(50, "#5a4578", 18) + left.box(-42, -42, 0, 18, 18, 26, "#4b3d6e")
    ax, ay = left.P(-33, -33, 26)
    body += f'<line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay - 30}" stroke="{LILAC}" stroke-width="3"/>'
    body += (f'<ellipse cx="{ax}" cy="{ay - 34}" rx="15" ry="9" fill="{CREAM}" stroke="{INK}">{anim("rx", "15;3;15", 3.2)}</ellipse>'
             f'<circle cx="{ax}" cy="{ay - 34}" r="2.6" fill="{RED}">{anim("opacity", "1;0.2;1", 1)}</circle>')
    body += scene_hero.cat(*left.P(14, 12, 0))

    # right rooftop: a laptop on a crate and a warm mug
    body += right.island(50, "#5a4578", 18) + right.box(-20, -20, 0, 36, 30, 22, "#b97a68")
    body += right.box(-16, -14, 22, 28, 20, 2.5, "#d7c9e8") + right.box(-16, -17, 24, 28, 3, 22, "#d7c9e8")
    body += right.wall_y(-14, '<rect x="-13" y="-43" width="22" height="16" fill="#120f1f"/>' + "".join(
        f'<rect x="-11" y="{-40 + i * 4.5}" width="0" height="2" fill="{c}">{anim("width", f"0;{w};{w};0", 3.6, keys(0, 0.2 + i * 0.2, 0.92, 1))}</rect>'
        for i, (w, c) in enumerate([(16, MINT), (10, PINK), (14, AMBER)])))
    body += right.box(22, 14, 0, 11, 11, 13, CREAM)
    mx, my = right.P(27.5, 19.5, 17)
    for i, dx in enumerate([-3, 3]):
        body += (f'<path d="M{mx + dx},{my} q-6,-7 0,-14 q6,-7 0,-14" fill="none" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" opacity="0">'
                 f'{move("0,6; 0,-14", 2.4, f"begin=\'-{i * 1.2}s\'")}{anim("opacity", "0;0.75;0", 2.4, f"begin=\'-{i * 1.2}s\'")}</path>')

    # a paper plane crossing the sky
    body += (f'<g><animateMotion dur="13s" repeatCount="indefinite" rotate="auto" path="M -30,60 C 180,6 330,82 480,40 S 800,14 1000,58"/>'
             f'<path d="M16,0 L-12,-10 L-5,0 L-12,9 Z" fill="{CREAM}" stroke="{INK}"/><path d="M16,0 L-5,0" stroke="{INK}"/></g>')

    body += text(480, 92, "Stay curious. Stay secure.", 29, CREAM, SANS, 800, "middle")
    body += text(480, 124, "thanks for stopping by · @pon0212", 13, MUTED, MONO, 400, "middle")
    body += f'<rect x="452" y="138" width="56" height="4" rx="2" fill="{PINK}">{anim("width", "56;180;56", 4)}{anim("x", "452;390;452", 4)}</rect>'
    return svg(960, 240, "Stay curious. Stay secure. pon0212", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "hero-3d.svg": scene_hero.build(),
        "security-loop-3d.svg": scene_orbits.generate_security_loop_3d(),
        "stack-orbit-3d.svg": scene_orbits.generate_stack_orbit_3d(),
        "projects-3d.svg": generate_projects(),
        "footer-3d.svg": generate_footer(),
    }
    for name, content in files.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"Generated {path}")


if __name__ == "__main__":
    main()
