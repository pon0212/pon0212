#!/usr/bin/env python3
"""Generate a rich 3D isometric GitHub Stats SVG card for a GitHub user.

Pure Python standard library — fetches public GitHub REST API data
(uses GITHUB_TOKEN env var if set to avoid rate limits).
Usage:
  python assets/generate-stats-card.py pon0212
"""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parent / "github-stats-3d.svg"
COMMITS_OUT_PATH = Path(__file__).resolve().parent / "builder-3d.svg"

PINK_LIGHT = "#FBCFE8"
PINK_MAIN = "#F472B6"
PINK_DEEP = "#DB2777"
PURPLE = "#A855F7"
CYAN = "#22D3EE"
AMBER = "#F59E0B"
EMERALD = "#34D399"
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


def pts(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{px},{py}" for px, py in coords)


def draw_iso_platform(cx: float, cy: float, w: float, d: float, h: float, ox: float, oy: float) -> str:
    hw, hd = w / 2.0, d / 2.0
    t0 = iso_project(cx - hw, cy - hd, 0, ox, oy)
    t1 = iso_project(cx + hw, cy - hd, 0, ox, oy)
    t2 = iso_project(cx + hw, cy + hd, 0, ox, oy)
    t3 = iso_project(cx - hw, cy + hd, 0, ox, oy)
    b1 = iso_project(cx + hw, cy - hd, -h, ox, oy)
    b2 = iso_project(cx + hw, cy + hd, -h, ox, oy)
    b3 = iso_project(cx - hw, cy + hd, -h, ox, oy)
    return (
        f'<g stroke-linejoin="round">'
        f'  <polygon points="{pts([t3, t2, b2, b3])}" fill="#171222" stroke="rgba(255,255,255,0.06)" stroke-width="0.6"/>'
        f'  <polygon points="{pts([t2, t1, b1, b2])}" fill="#0F0B17" stroke="rgba(255,255,255,0.05)" stroke-width="0.6"/>'
        f'  <polygon points="{pts([t0, t1, t2, t3])}" fill="#1E182B" stroke="{PINK_MAIN}" stroke-opacity="0.32" stroke-width="0.9"/>'
        f'</g>'
    )


def draw_iso_bar(cx: float, cy: float, w: float, d: float, h: float, ox: float, oy: float, idx: int) -> str:
    hw, hd = w / 2.0, d / 2.0
    t0 = iso_project(cx - hw, cy - hd, h, ox, oy)
    t1 = iso_project(cx + hw, cy - hd, h, ox, oy)
    t2 = iso_project(cx + hw, cy + hd, h, ox, oy)
    t3 = iso_project(cx - hw, cy + hd, h, ox, oy)
    b1 = iso_project(cx + hw, cy - hd, 0, ox, oy)
    b2 = iso_project(cx + hw, cy + hd, 0, ox, oy)
    b3 = iso_project(cx - hw, cy + hd, 0, ox, oy)

    s0 = iso_project(cx - hw + 3, cy - hd + 3, 0.4, ox, oy)
    s1 = iso_project(cx + hw + 3, cy - hd + 3, 0.4, ox, oy)
    s2 = iso_project(cx + hw + 3, cy + hd + 3, 0.4, ox, oy)
    s3 = iso_project(cx - hw + 3, cy + hd + 3, 0.4, ox, oy)

    return (
        f'<polygon points="{pts([s0, s1, s2, s3])}" fill="#05070B" fill-opacity="0.55"/>'
        f'<g stroke-linejoin="round">'
        f'  <polygon points="{pts([t3, t2, b2, b3])}" fill="url(#barLeft{idx})" stroke="rgba(255,255,255,0.08)" stroke-width="0.6"/>'
        f'  <polygon points="{pts([t2, t1, b1, b2])}" fill="url(#barRight{idx})" stroke="rgba(255,255,255,0.06)" stroke-width="0.6"/>'
        f'  <polygon points="{pts([t0, t1, t2, t3])}" fill="url(#barTop{idx})" stroke="rgba(255,255,255,0.48)" stroke-width="0.9"/>'
        f'</g>'
    )


def fetch_stats(username: str) -> dict:
    user = github_get(f"https://api.github.com/users/{username}")
    repos = github_get(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner")

    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)

    lang_bytes: Counter[str] = Counter()
    for r in repos:
        if r.get("fork"):
            continue
        langs_url = r.get("languages_url")
        if langs_url:
            try:
                repo_langs = github_get(langs_url)
                for lname, bcount in repo_langs.items():
                    lang_bytes[lname] += int(bcount)
            except urllib.error.URLError:
                lang = r.get("language")
                if lang:
                    lang_bytes[lang] += 1000
        elif r.get("language"):
            lang_bytes[r["language"]] += 1000

    top_langs = lang_bytes.most_common(5)
    total_bytes = sum(c for _, c in top_langs) or 1
    langs_pct = [(name, round(count * 100 / total_bytes, 1)) for name, count in top_langs]

    joined_year = str(user.get("created_at", "2024"))[:4]
    return {
        "username": username,
        "public_repos": user.get("public_repos", len(repos)),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "stars": stars,
        "forks": forks,
        "joined": joined_year,
        "top_langs": langs_pct,
    }


def render_svg(stats: dict) -> str:
    W, H = 960, 320
    ox, oy = 615, 244

    # 3x2 grid of sleek glassmorphic stat cards on the left
    stat_cards = [
        ("REPOSITORIES", str(stats["public_repos"]), PINK_MAIN),
        ("TOTAL STARS", str(stats["stars"]), PURPLE),
        ("FOLLOWERS", str(stats["followers"]), CYAN),
        ("FOLLOWING", str(stats["following"]), AMBER),
        ("FORKS", str(stats["forks"]), EMERALD),
        ("MEMBER SINCE", str(stats["joined"]), PINK_LIGHT),
    ]

    cards_svg = []
    for i, (label, val, col) in enumerate(stat_cards):
        col_x = 46 + (i % 2) * 184
        row_y = 92 + (i // 2) * 68
        cards_svg.append(
            f'<g transform="translate({col_x}, {row_y})">'
            f'  <rect width="170" height="58" rx="11" fill="#121624" stroke="{col}" stroke-opacity="0.38" stroke-width="1.1"/>'
            f'  <rect x="12" y="0" width="52" height="2.5" rx="1.2" fill="{col}"/>'
            f'  <text x="14" y="22" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="{TEXT_MUTED}" letter-spacing="0.9">{label}</text>'
            f'  <text x="14" y="47" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="22" font-weight="800" fill="{col}">{val}</text>'
            f'</g>'
        )

    langs = stats["top_langs"] or [("C#", 45.0), ("TypeScript", 25.0), ("Python", 15.0), ("C++", 10.0), ("HTML", 5.0)]
    max_pct = max(p for _, p in langs) or 1.0

    # Isometric stage platform under the bars
    platform_svg = draw_iso_platform(-5, 5, 210, 120, 12, ox, oy)

    bars_svg = []
    legend_svg = []
    grad_defs = []
    for idx, (lang, pct) in enumerate(langs):
        bar_h = max(24.0, (pct / max_pct) * 128.0)
        cx = -74 + idx * 36
        cy = 24 - idx * 12
        colors = LANG_PALETTE[idx % len(LANG_PALETTE)]
        safe_lang = html.escape(lang)
        grad_defs.append(
            f'<linearGradient id="barTop{idx}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="100%" stop-color="{colors[0]}"/></linearGradient>'
            f'<linearGradient id="barLeft{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{colors[1]}"/><stop offset="100%" stop-color="{colors[2]}"/></linearGradient>'
            f'<linearGradient id="barRight{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{colors[2]}"/><stop offset="100%" stop-color="#090C12"/></linearGradient>'
        )

        # Floating % label above bar
        top_pt = iso_project(cx, cy, bar_h + 12, ox, oy)
        bars_svg.append(
            f'<g>'
            f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="{3.1 + idx * 0.3:.1f}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'  {draw_iso_bar(cx, cy, 24, 24, bar_h, ox, oy, idx)}'
            f'  <text x="{top_pt[0]}" y="{top_pt[1]}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" font-weight="700" fill="{colors[0]}">{pct}%</text>'
            f'</g>'
        )

        # Legend row with mini progress bar
        ly = 96 + idx * 40
        bar_w = max(8, round((pct / 100.0) * 140, 1))
        legend_svg.append(
            f'<g transform="translate(765, {ly})">'
            f'  <circle cx="0" cy="0" r="4.5" fill="{colors[1]}"/>'
            f'  <text x="12" y="4" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{safe_lang}</text>'
            f'  <text x="150" y="4" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="{colors[0]}">{pct}%</text>'
            f'  <rect x="12" y="11" width="138" height="4" rx="2" fill="#1E2433"/>'
            f'  <rect x="12" y="11" width="{bar_w}" height="4" rx="2" fill="{colors[1]}"/>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub 3D Stats for {html.escape(stats['username'])}">
  <defs>
    <linearGradient id="bgStats" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090C12"/>
      <stop offset="100%" stop-color="#191024"/>
    </linearGradient>
    <radialGradient id="pinkGlowStats" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{PINK_MAIN}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{PINK_MAIN}" stop-opacity="0"/>
    </radialGradient>
    {''.join(grad_defs)}
  </defs>
  <rect width="{W}" height="{H}" rx="18" fill="url(#bgStats)" stroke="#3B1D4A" stroke-width="1.2"/>
  <ellipse cx="620" cy="175" rx="210" ry="110" fill="url(#pinkGlowStats)"/>

  <text x="46" y="44" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2">GITHUB 3D TELEMETRY · @{html.escape(stats['username'].upper())}</text>
  <text x="46" y="65" font-family="system-ui, sans-serif" font-size="12" fill="{TEXT_MUTED}">Live repository metrics &amp; 3D language distribution (by code volume)</text>

  {''.join(cards_svg)}

  <text x="615" y="54" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="{PINK_MAIN}" letter-spacing="1.2">TOP LANGUAGES (3D)</text>
  {platform_svg}
  {''.join(bars_svg)}
  {''.join(legend_svg)}
</svg>
"""


def fetch_commit_timeline(username: str, num_days: int = 14) -> tuple[int, list[tuple[str, int]]]:
    """Fetch total commit count and last `num_days` active commit dates."""
    day_counts: Counter[str] = Counter()
    total_commits = 0
    for page in (1, 2):
        url = f"https://api.github.com/search/commits?q=author:{username}&sort=author-date&order=desc&per_page=100&page={page}"
        data = github_get(url)
        if page == 1:
            total_commits = int(data.get("total_count", 0))
        items = data.get("items", [])
        for item in items:
            dt = item.get("commit", {}).get("author", {}).get("date", "")
            if len(dt) >= 10:
                day_counts[dt[:10]] += 1
        if len(items) < 100:
            break

    recent_days = sorted(day_counts.items(), key=lambda kv: kv[0], reverse=True)[:num_days]
    recent_days.sort(key=lambda kv: kv[0])
    formatted = [(d[5:].replace("-", "/"), c) for d, c in recent_days]  # MM/DD
    return total_commits, formatted


def render_commit_counter_svg(username: str, total_commits: int, days: list[tuple[str, int]]) -> str:
    """Render an animated 3D isometric live commit counter & skyline across many days."""
    W, H = 960, 295
    dur = 10.5
    if not days:
        days = [(f"11/{d:02d}", (d * 3) % 14 + 2) for d in range(17, 31)]
    max_c = max(c for _, c in days) or 1

    n = len(days)
    start_x = 94
    end_x = 866
    step_x = (end_x - start_x) / max(1, n - 1)
    compact = n > 9

    palettes = [
        ("#D8B4FE", "#A855F7", "#6B21A8", "#C084FC"),
        ("#A5F3FC", "#22D3EE", "#0E7490", "#22D3EE"),
        ("#FBCFE8", "#F472B6", "#DB2777", "#F472B6"),
    ]

    grad_defs = []
    plots_svg = []
    towers_svg = []
    labels_svg = []
    counter_steps_svg = []

    running_sum = 0
    for idx, (day_label, count) in enumerate(days):
        cx = round(start_x + idx * step_x, 1)
        cy = 172
        bar_h = max(24.0, round((count / max_c) * 86.0, 1))
        top_c, left_c, right_c, accent = palettes[idx % len(palettes)]

        grad_defs.append(
            f'<linearGradient id="cTop{idx}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="100%" stop-color="{top_c}"/></linearGradient>'
            f'<linearGradient id="cLeft{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{left_c}"/><stop offset="100%" stop-color="{right_c}"/></linearGradient>'
            f'<linearGradient id="cRight{idx}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{right_c}"/><stop offset="100%" stop-color="#090C12"/></linearGradient>'
        )

        plot_size = 34 if compact else 50
        plots_svg.append(draw_iso_platform(0, 0, plot_size, plot_size, 5, cx, cy))

        trigger = 0.06 + (idx / max(1, n - 1)) * 0.82
        t0 = max(0.01, trigger - 0.04)
        t1 = min(0.94, trigger + 0.04)
        key_times = f"0; {t0:.3f}; {t1:.3f}; 0.95; 1"

        hw = hd = 11.5 if compact else 16.5
        pt0 = iso_project(-hw, -hd, bar_h, cx, cy)
        pt1 = iso_project(hw, -hd, bar_h, cx, cy)
        pt2 = iso_project(hw, hd, bar_h, cx, cy)
        pt3 = iso_project(-hw, hd, bar_h, cx, cy)
        pb1 = iso_project(hw, -hd, 0, cx, cy)
        pb2 = iso_project(hw, hd, 0, cx, cy)
        pb3 = iso_project(-hw, hd, 0, cx, cy)

        badge_pt = iso_project(0, 0, bar_h + 18, cx, cy)
        bw = 32 if compact else 40
        towers_svg.append(
            f'<g>'
            f'  <animate attributeName="opacity" values="0.16; 0.16; 1; 1; 0.16" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  <animateTransform attributeName="transform" type="translate" values="0,22; 0,22; 0,0; 0,0; 0,22" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  <g stroke-linejoin="round">'
            f'    <polygon points="{pts([pt3, pt2, pb2, pb3])}" fill="url(#cLeft{idx})" stroke="rgba(255,255,255,0.08)" stroke-width="0.6"/>'
            f'    <polygon points="{pts([pt2, pt1, pb1, pb2])}" fill="url(#cRight{idx})" stroke="rgba(255,255,255,0.06)" stroke-width="0.6"/>'
            f'    <polygon points="{pts([pt0, pt1, pt2, pt3])}" fill="url(#cTop{idx})" stroke="rgba(255,255,255,0.5)" stroke-width="0.85"/>'
            f'  </g>'
            f'  <rect x="{badge_pt[0] - bw / 2}" y="{badge_pt[1] - 11}" width="{bw}" height="16" rx="8" fill="#121624" stroke="{accent}" stroke-width="0.9"/>'
            f'  <text x="{badge_pt[0]}" y="{badge_pt[1]}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9" font-weight="700" fill="{top_c}">+{count}</text>'
            f'</g>'
        )

        lbl_size = "9.5" if compact else "11"
        sub_txt = f"{count}c" if compact else f"{count} commits"
        labels_svg.append(
            f'<g>'
            f'  <animate attributeName="opacity" values="0.35; 0.35; 1; 1; 0.35" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  <text x="{cx}" y="212" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="{lbl_size}" font-weight="700" fill="{accent}">{day_label}</text>'
            f'  <text x="{cx}" y="226" text-anchor="middle" font-family="system-ui, sans-serif" font-size="9.5" fill="{TEXT_MUTED}">{sub_txt}</text>'
            f'</g>'
        )

        running_sum += count
        next_t = min(0.95, trigger + (0.82 / max(1, n - 1)))
        if idx == n - 1:
            counter_steps_svg.append(
                f'<text x="900" y="47" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="800" fill="{PINK_LIGHT}" opacity="0">'
                f'  TOTAL: {total_commits} COMMITS'
                f'  <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t0:.3f};{t1:.3f};0.95;1" dur="{dur}s" repeatCount="indefinite"/>'
                f'</text>'
            )
        else:
            counter_steps_svg.append(
                f'<text x="900" y="47" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="800" fill="{CYAN}" opacity="0">'
                f'  RECENT: +{running_sum}'
                f'  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{t0:.3f};{t1:.3f};{max(t1 + 0.001, next_t - 0.005):.3f};{next_t:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
                f'</text>'
            )

    slider_svg = f"""
  <g>
    <animateTransform attributeName="transform" type="translate" values="68,0; 892,0; 68,0" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
    <line x1="0" y1="68" x2="0" y2="196" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.85"/>
    <rect x="-8" y="62" width="16" height="8" rx="4" fill="{PINK_LIGHT}"/>
  </g>
  <rect x="68" y="250" width="824" height="8" rx="4" fill="#181D2B" stroke="#3B1D4A" stroke-width="1"/>
  <rect x="68" y="250" width="0" height="8" rx="4" fill="url(#commitBarGrad)">
    <animate attributeName="width" values="0; 824; 0" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
  </rect>
  <circle cx="68" cy="254" r="7" fill="{PINK_LIGHT}" stroke="{PINK_DEEP}" stroke-width="2">
    <animate attributeName="cx" values="68; 892; 68" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
  </circle>
"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="3D Live Commit Counter for {html.escape(username)}">
  <defs>
    <linearGradient id="bgCommits" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090C12"/>
      <stop offset="100%" stop-color="#191024"/>
    </linearGradient>
    <linearGradient id="commitBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FDF2F8"/>
      <stop offset="50%" stop-color="{PINK_MAIN}"/>
      <stop offset="100%" stop-color="{PURPLE}"/>
    </linearGradient>
    <radialGradient id="pinkGlowCommits" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{PINK_MAIN}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{PINK_MAIN}" stop-opacity="0"/>
    </radialGradient>
    {''.join(grad_defs)}
  </defs>
  <rect width="{W}" height="{H}" rx="18" fill="url(#bgCommits)" stroke="#3B1D4A" stroke-width="1.2"/>
  <ellipse cx="480" cy="155" rx="410" ry="90" fill="url(#pinkGlowCommits)"/>

  <text x="46" y="44" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2">3D COMMIT COUNTER · @{html.escape(username.upper())}</text>
  <text x="46" y="63" font-family="system-ui, sans-serif" font-size="11.5" fill="{TEXT_MUTED}">Last {n} active days &amp; live commit accumulation</text>

  <rect x="708" y="25" width="206" height="32" rx="16" fill="#131824" stroke="{PINK_MAIN}" stroke-opacity="0.5"/>
  {''.join(counter_steps_svg)}

  {''.join(plots_svg)}
  {''.join(towers_svg)}
  {''.join(labels_svg)}
  {slider_svg}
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
            "followers": 10,
            "following": 0,
            "stars": 4,
            "forks": 0,
            "joined": "2024",
            "top_langs": [("C#", 45.0), ("TypeScript", 25.0), ("Python", 15.0), ("C++", 10.0), ("HTML", 5.0)],
        }
    svg = render_svg(stats)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUT_PATH}")

    try:
        total_commits, commit_days = fetch_commit_timeline(username)
    except urllib.error.URLError as exc:
        print(f"Warning: GitHub commit fetch failed ({exc}); using fallback timeline.", file=sys.stderr)
        total_commits, commit_days = 104, []
    commits_svg = render_commit_counter_svg(username, total_commits, commit_days)
    COMMITS_OUT_PATH.write_text(commits_svg, encoding="utf-8")
    print(f"Generated {COMMITS_OUT_PATH}")


if __name__ == "__main__":
    main()
