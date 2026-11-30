#!/usr/bin/env python3
"""Generate the data-driven profile SVGs: the commit counter and the lantern night.

Pure Python standard library. Reads the GitHub REST and GraphQL APIs;
GraphQL needs the GITHUB_TOKEN env var (GitHub Actions provides one).
Any API error aborts the run, so the previous images are kept.

Usage:
  GITHUB_TOKEN=... python assets/generate-stats-card.py pon0212
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

from iso import (AMBER, CREAM, INK, LILAC, MINT, MONO, MUTED, PANEL, PINK, PURPLE, SANS, SKY, Iso, anim, keys, move,
                 shade, stars, svg, text)
from scene_lanterns import render_lanterns

COMMITS_OUT_PATH = Path(__file__).resolve().parent / "builder-3d.svg"
LANTERNS_OUT_PATH = Path(__file__).resolve().parent / "contrib-lanterns.svg"

CALENDAR_QUERY = """query($login: String!) {
  user(login: $login) { contributionsCollection { contributionCalendar {
    totalContributions
    weeks { contributionDays { date contributionCount contributionLevel } }
  } } }
}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

FLOOR_COLOURS = [PINK, PURPLE, SKY, AMBER, MINT]
GROUND = 340  # screen height of the centre of each building's footprint


def github_get(url: str) -> dict | list:
    headers = {
        "User-Agent": "pon0212-stats-3d",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def github_graphql(query: str, variables: dict) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required to read the contribution calendar")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={"User-Agent": "pon0212-stats-3d", "Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_contributions(username: str) -> tuple[int, list[list[tuple[str, int, int]]]]:
    """Total contributions of the last year, plus weeks of (date, count, level 0-4)."""
    reply = github_graphql(CALENDAR_QUERY, {"login": username})
    if reply.get("errors"):
        raise RuntimeError(f"GitHub GraphQL error: {reply['errors'][0]['message']}")
    calendar = reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(day["date"], day["contributionCount"], LEVELS[day["contributionLevel"]])
              for day in week["contributionDays"]] for week in calendar["weeks"]]
    return calendar["totalContributions"], weeks


def fetch_commit_timeline(username: str, num_days: int = 14) -> tuple[int, list[tuple[str, int]]]:
    """Fetch total commit count and last `num_days` active commit dates."""
    day_counts: Counter[str] = Counter()
    total_commits = 0
    for page in (1, 2):
        url = f"https://api.github.com/search/commits?q=author:{username}&sort=author-date&order=desc&per_page=100&page={page}"
        data = github_get(url)
        if data.get("incomplete_results"):
            raise RuntimeError("GitHub commit search returned incomplete results")
        if page == 1:
            total_commits = int(data.get("total_count", 0))
        items = data.get("items", [])
        for item in items:
            dt = item.get("commit", {}).get("author", {}).get("date", "")
            if len(dt) >= 10:
                day_counts[dt[:10]] += 1
        if len(items) < 100:
            break

    if not day_counts:
        raise RuntimeError("GitHub commit search returned no commits")

    recent_days = sorted(day_counts.items(), key=lambda kv: kv[0], reverse=True)[:num_days]
    recent_days.sort(key=lambda kv: kv[0])
    formatted = [(d[5:].replace("-", "/"), c) for d, c in recent_days]  # MM/DD
    return total_commits, formatted


def floor_height(biggest: int) -> float:
    """One commit is one floor; floors get thinner only when the busiest day would not fit."""
    return min(8.0, 190 / biggest)


def floor(x: float, level: int, height: float, day: int) -> str:
    at = Iso(x, GROUND)
    z = level * height
    colour = shade(FLOOR_COLOURS[day % len(FLOOR_COLOURS)], -0.18)
    body = at.box(-15, -15, z, 30, 30, height, colour)
    if height >= 5:
        glass = AMBER if (level + day * 2) % 3 else "#2a2140"
        pane = lambda u, w: f'<rect x="{u}" y="{-z - height + 1.8:.2f}" width="{w}" height="{height - 3.4:.2f}" fill="{glass}"/>'
        body += at.wall_y(15, pane(-10, 7) + pane(2, 7)) + at.wall_x(15, pane(-5, 9))
    return body


def drone(path: list[tuple[float, float, float]], loads: list[str], duration: float) -> str:
    """The courier: follows `path` (time, x, y) with the next brick hanging underneath."""
    points = ";".join(f"{x},{y}" for _, x, y in path)
    times = keys(*(t / duration for t, _, _ in path))
    rotors = "".join(
        f'<line x1="{dx}" y1="0" x2="{dx}" y2="-6" stroke="{CREAM}" stroke-width="2"/>'
        f'<ellipse cx="{dx}" cy="-7" rx="13" ry="2.6" fill="{CREAM}">{anim("rx", "13;3;13", 0.16)}</ellipse>'
        for dx in (-23, 23))
    return (f'<g class="drone"><animateTransform attributeName="transform" type="translate" values="{points}" {times} '
            f'dur="{duration:.2f}s" repeatCount="indefinite"/>'
            f'<line x1="0" y1="8" x2="0" y2="30" stroke="{LILAC}" stroke-width="1.6"/>{"".join(loads)}'
            f'<path d="M-23,0 H23" stroke="{LILAC}" stroke-width="3"/>{rotors}'
            f'<rect x="-13" y="-6" width="26" height="15" rx="7" fill="{PINK}" stroke="{INK}"/>'
            f'<circle cy="2" r="4" fill="#120f1f"/><circle cy="2" r="1.6" fill="{MINT}">{anim("opacity", "1;1;0;1", 2)}</circle></g>')


def construction(xs: list[float], counts: list[int]) -> str:
    """The looping delivery: the drone visits each day and drops one floor per commit."""
    height = floor_height(max(counts))
    step = min(0.45, 20 / sum(counts))  # seconds per floor
    travel, hold = 0.6, 6.0
    duration = len(counts) * travel + sum(counts) * step + hold
    reset = (duration - 0.5) / duration

    def altitude(level: int) -> float:
        return round(GROUND - (level + 1) * height - 52, 2)

    floors, loads, path = "", [], [(0.0, xs[0], altitude(0))]
    now, loaded_from = 0.0, 0.0
    for day, (x, count) in enumerate(zip(xs, counts)):
        now += travel
        for level in range(count):
            path.append((now, x, altitude(level)))
            start, landed = now / duration, (now + step * 0.8) / duration
            floors += (f'<g class="floor"><animate attributeName="opacity" values="0;1;0" {keys(0, start, reset)} calcMode="discrete" '
                       f'dur="{duration:.2f}s" repeatCount="indefinite"/>'
                       f'<animateTransform attributeName="transform" type="translate" values="0,-22;0,-22;0,0;0,0" '
                       f'{keys(0, start, landed, 1)} dur="{duration:.2f}s" repeatCount="indefinite"/>'
                       f'{floor(x, level, height, day)}</g>')
            now += step
        path.append((now, x, altitude(count - 1)))

        released = (now - step) / duration
        brick = Iso(0, 30).box(-15, -15, -height, 30, 30, height, shade(FLOOR_COLOURS[day % len(FLOOR_COLOURS)], -0.18))
        shown = (anim("opacity", "1;0", round(duration, 2), keys(0, released) + ' calcMode="discrete"') if day == 0 else
                 anim("opacity", "0;1;0", round(duration, 2), keys(0, loaded_from, released) + ' calcMode="discrete"'))
        loads.append(f'<g>{shown}{brick}</g>')
        loaded_from = now / duration

    # fly home above the finished skyline
    path += [(now + 1.2, xs[-1], 96), (duration - 1.5, xs[0], 96), (duration, xs[0], altitude(0))]
    return floors + drone(path, loads, duration)


def car(y: float, colour: str, values: str, seconds: float, begin: float) -> str:
    offset = f'begin="-{begin}s"'
    return (f'<g>{move(values, seconds, offset)}<g transform="translate(0 {y})">'
            f'<rect x="-17" y="-9" width="34" height="11" rx="4" fill="{colour}" stroke="{INK}"/>'
            f'<path d="M-9,-9 L-5,-16 H7 L11,-9 Z" fill="{CREAM}" stroke="{INK}"/>'
            + "".join(f'<circle cx="{x}" cy="3" r="4" fill="{INK}" stroke="{LILAC}"/>' for x in (-9, 9))
            + '</g></g>')


def render_commit_counter_svg(username: str, total_commits: int, days: list[tuple[str, int]]) -> str:
    """A street where a drone builds one tower per active day, one floor per commit."""
    n = len(days)
    xs = [480.0] if n == 1 else [round(70 + i * 820 / (n - 1), 1) for i in range(n)]

    body = stars([(250, 28), (330, 62), (420, 30), (505, 70), (570, 24), (700, 50), (200, 150), (620, 140), (936, 100),
                  (26, 120), (90, 40), (380, 190), (780, 170)])
    body += f'<circle cx="650" cy="40" r="15" fill="#ffe9a8"/><circle cx="643" cy="35" r="13" fill="#16111f"/>'
    for y, seconds, begin in [(86, 46, 6), (158, 62, 40)]:
        offset = f'begin="-{begin}s"'
        body += (f'<g opacity="0.35">{move(f"-90,{y}; 1050,{y}", seconds, offset)}'
                 f'<path d="M0,0 h58 a11,11 0 0,0 -8,-18 a16,16 0 0,0 -29,-5 a12,12 0 0,0 -21,23 Z" fill="{LILAC}"/></g>')

    body += (f'<rect x="744" y="24" width="180" height="44" rx="10" fill="{PANEL}" stroke="{PINK}"/>'
             + text(834, 53, f"{total_commits} commits", 20, PINK, SANS, 800, "middle"))

    for (label, _), x in zip(days, xs):
        body += Iso(x, GROUND).island(18, "#4b3d6e", 4)
        body += text(x, GROUND + 33, label, 11, MUTED, MONO, 400, "middle")

    road = GROUND + 42
    body += (f'<rect x="12" y="{road}" width="936" height="30" rx="8" fill="{PANEL}"/>'
             f'<line x1="22" y1="{road + 15}" x2="938" y2="{road + 15}" stroke="{LILAC}" stroke-width="2" stroke-dasharray="12 12" opacity="0.6">'
             f'{anim("stroke-dashoffset", "0;48", 2)}</line>')
    body += (car(road + 12, PINK, "-40,0; 1000,0", 11, 2) + car(road + 24, MINT, "1000,0; -40,0", 15, 9)
             + car(road + 12, AMBER, "-40,0; 1000,0", 11, 7.5))

    body += construction(xs, [count for _, count in days])

    return svg(960, road + 40, f"{total_commits} commits by {username}; commits on the last {n} active days", body)


def main() -> None:
    username = sys.argv[1] if len(sys.argv) > 1 else "pon0212"
    # Fetch everything before writing: any API error aborts and keeps the old images.
    total_commits, commit_days = fetch_commit_timeline(username)
    contributions, weeks = fetch_contributions(username)

    COMMITS_OUT_PATH.write_text(render_commit_counter_svg(username, total_commits, commit_days), encoding="utf-8")
    print(f"Generated {COMMITS_OUT_PATH}")
    LANTERNS_OUT_PATH.write_text(render_lanterns(username, contributions, weeks), encoding="utf-8")
    print(f"Generated {LANTERNS_OUT_PATH}")


if __name__ == "__main__":
    main()
