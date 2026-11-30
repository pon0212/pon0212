#!/usr/bin/env python3
"""Generate a 3D isometric GitHub Stats SVG card for a GitHub user.

Pure Python standard library — fetches public GitHub REST API data
(uses GITHUB_TOKEN env var if set to avoid rate limits).
Usage:
  python assets/generate-stats-card.py pon0212
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parent / "github-stats-3d.svg"

BG_DARK = "#0D1117"
PINK_LIGHT = "#FBCFE8"
PINK_MAIN = "#F472B6"
PINK_DEEP = "#DB2777"
PURPLE = "#A855F7"
CYAN = "#22D3EE"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

LANG_PALETTE = [
    ("#FBCFE8", "#F472B6", "#DB2777"),
    ("#D8B4FE", "#A855F7", "#6B21A8"),
    ("#A5F3FC", "#22D3EE", "#0E7490"),
    ("#FDE68A", "#F59E0B", "#B45309"),
    ("#6EE7B7", "#10B981", "#047857"),
]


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


def iso_project(x: float, y: float, z: float, ox: float, oy: float) -> tuple[float, float]:
    cos30 = 0.8660254037844386
    sin30 = 0.5
    return round(ox + (x - y) * cos30, 2), round(oy + (x + y) * sin30 - z, 2)


def draw_iso_bar(cx: float, cy: float, w: float, d: float, h: float, ox: float, oy: float, idx: int) -> str:
    hw, hd = w / 2.0, d / 2.0
    t0 = iso_project(cx - hw, cy - hd, h, ox, oy)
    t1 = iso_project(cx + hw, cy - hd, h, ox, oy)
    t2 = iso_project(cx + hw, cy + hd, h, ox, oy)
    t3 = iso_project(cx - hw, cy + hd, h, ox, oy)
    b1 = iso_project(cx + hw, cy - hd, 0, ox, oy)
    b2 = iso_project(cx + hw, cy + hd, 0, ox, oy)
    b3 = iso_project(cx - hw, cy + hd, 0, ox, oy)

    # Ground shadow
    s0 = iso_project(cx - hw + 3, cy - hd + 3, 0, ox, oy)
    s1 = iso_project(cx + hw + 3, cy - hd + 3, 0, ox, oy)
    s2 = iso_project(cx + hw + 3, cy + hd + 3, 0, ox, oy)
    s3 = iso_project(cx - hw + 3, cy + hd + 3, 0, ox, oy)

    def pts(coords: list[tuple[float, float]]) -> str:
        return " ".join(f"{px},{py}" for px, py in coords)

    return (
        f'<polygon points="{pts([s0, s1, s2, s3])}" fill="#05070B" fill-opacity="0.5"/>'
        f'<g stroke-linejoin="round">'
        f'<polygon points="{pts([t3, t2, b2, b3])}" fill="url(#barLeft{idx})" stroke="rgba(255,255,255,0.08)" stroke-width="0.6"/>'
        f'<polygon points="{pts([t2, t1, b1, b2])}" fill="url(#barRight{idx})" stroke="rgba(255,255,255,0.06)" stroke-width="0.6"/>'
        f'<polygon points="{pts([t0, t1, t2, t3])}" fill="url(#barTop{idx})" stroke="rgba(255,255,255,0.4)" stroke-width="0.9"/>'
        f"</g>"
    )


def fetch_stats(username: str) -> dict:
    user = github_get(f"https://api.github.com/users/{username}")
    repos = github_get(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner")

    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)
    lang_counts: Counter[str] = Counter()
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        if lang:
            lang_counts[lang] += 1

    top_langs = lang_counts.most_common(5)
    total_lang_repos = sum(c for _, c in top_langs) or 1
    langs_pct = [(name, round(count * 100 / total_lang_repos, 1)) for name, count in top_langs]

    return {
        "username": username,
        "public_repos": user.get("public_repos", len(repos)),
        "followers": user.get("followers", 0),
        "stars": stars,
        "forks": forks,
        "top_langs": langs_pct,
    }


def render_svg(stats: dict) -> str:
    W, H = 960, 290
    ox, oy = 685, 225

    stat_cards = [
        ("REPOSITORIES", str(stats["public_repos"]), PINK_MAIN),
        ("TOTAL STARS", str(stats["stars"]), PURPLE),
        ("FOLLOWERS", str(stats["followers"]), CYAN),
        ("FORKS", str(stats["forks"]), PINK_LIGHT),
    ]

    cards_svg = []
    for i, (label, val, col) in enumerate(stat_cards):
        col_x = 52 + (i % 2) * 195
        row_y = 88 + (i // 2) * 84
        cards_svg.append(
            f'<g transform="translate({col_x}, {row_y})">'
            f'  <rect width="178" height="68" rx="12" fill="#131824" stroke="{col}" stroke-opacity="0.4"/>'
            f'  <text x="16" y="25" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" fill="{TEXT_MUTED}" letter-spacing="1">{label}</text>'
            f'  <text x="16" y="53" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="25" font-weight="800" fill="{col}">{val}</text>'
            f'</g>'
        )

    # 3D isometric language bars
    langs = stats["top_langs"] or [("C#", 40.0), ("Python", 25.0), ("TypeScript", 20.0), ("C++", 15.0)]
    max_pct = max(p for _, p in langs) or 1.0

    bars_svg = []
    legend_svg = []
    grad_defs = []
    for idx, (lang, pct) in enumerate(langs):
        bar_h = max(24.0, (pct / max_pct) * 125.0)
        cx = -70 + idx * 38
        cy = 30 - idx * 14
        colors = LANG_PALETTE[idx % len(LANG_PALETTE)]
        grad_defs.append(
            f'<linearGradient id="barTop{idx}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="100%" stop-color="{colors[0]}"/></linearGradient>'
            f'<linearGradient id="barLeft{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{colors[1]}"/><stop offset="100%" stop-color="{colors[2]}"/></linearGradient>'
            f'<linearGradient id="barRight{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{colors[2]}"/><stop offset="100%" stop-color="#090C12"/></linearGradient>'
        )
        bars_svg.append(
            f'<g>'
            f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="{3.2 + idx * 0.3:.1f}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'  {draw_iso_bar(cx, cy, 26, 26, bar_h, ox, oy, idx)}'
            f'</g>'
        )
        ly = 88 + idx * 34
        legend_svg.append(
            f'<g transform="translate(795, {ly})">'
            f'  <circle cx="0" cy="0" r="5" fill="{colors[1]}"/>'
            f'  <text x="12" y="4" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" fill="{TEXT_PRIMARY}">{lang}</text>'
            f'  <text x="125" y="4" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" fill="{TEXT_MUTED}">{pct}%</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub 3D Stats for {stats['username']}">
  <defs>
    <linearGradient id="bgStats" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#191024"/>
    </linearGradient>
    <radialGradient id="pinkGlowStats" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{PINK_MAIN}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{PINK_MAIN}" stop-opacity="0"/>
    </radialGradient>
    {''.join(grad_defs)}
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#bgStats)" stroke="#2D1B36" stroke-width="1.2"/>
  <ellipse cx="660" cy="160" rx="220" ry="110" fill="url(#pinkGlowStats)"/>

  <text x="52" y="44" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2">GITHUB 3D TELEMETRY · @{stats['username'].upper()}</text>
  <text x="52" y="64" font-family="system-ui, sans-serif" font-size="12" fill="{TEXT_MUTED}">Live repository metrics &amp; 3D language distribution</text>

  {''.join(cards_svg)}

  <text x="645" y="54" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" fill="{PINK_MAIN}" letter-spacing="1">TOP LANGUAGES (3D)</text>
  {''.join(bars_svg)}
  {''.join(legend_svg)}
</svg>
"""


def main() -> None:
    username = sys.argv[1] if len(sys.argv) > 1 else "pon0212"
    try:
        stats = fetch_stats(username)
    except urllib.error.URLError as exc:
        print(f"Warning: GitHub API fetch failed ({exc}); using fallback stats.", file=sys.stderr)
        stats = {
            "username": username,
            "public_repos": 8,
            "followers": 0,
            "stars": 3,
            "forks": 0,
            "top_langs": [("C#", 42.9), ("Python", 14.3), ("TypeScript", 14.3), ("C++", 14.3), ("Makefile", 14.2)],
        }
    svg = render_svg(stats)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUT_PATH}")


if __name__ == "__main__":
    main()
