#!/usr/bin/env python3
"""Generate animated 3D isometric SVG assets for pon0212's GitHub Profile README.

Pure Python standard library — no external dependencies required.
Outputs:
  - assets/hero-3d.svg
  - assets/security-loop-3d.svg
  - assets/stack-orbit-3d.svg
"""

from __future__ import annotations

import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

# Pink-cyber dark palette matching pon0212's profile
BG_DARK = "#0D1117"
BG_CARD = "#131824"
PINK_LIGHT = "#FBCFE8"
PINK_MAIN = "#F472B6"
PINK_DEEP = "#DB2777"
PINK_DARK = "#9D174D"
PURPLE = "#A855F7"
CYAN = "#22D3EE"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"


def iso_project(x: float, y: float, z: float, ox: float, oy: float, scale: float = 1.0) -> tuple[float, float]:
    """Project 3D coordinates (x, y, z) into 2D isometric SVG space."""
    cos30 = 0.8660254037844386
    sin30 = 0.5
    px = ox + (x - y) * cos30 * scale
    py = oy + (x + y) * sin30 * scale - z * scale
    return round(px, 2), round(py, 2)


def iso_cube_paths(
    cx: float,
    cy: float,
    cz: float,
    w: float,
    d: float,
    h: float,
    ox: float,
    oy: float,
    scale: float = 1.0,
) -> tuple[str, str, str]:
    """Return SVG polygon point strings for (top, left, right) faces of an isometric box."""
    hw, hd = w / 2.0, d / 2.0

    # Top face corners (z = cz + h)
    t0 = iso_project(cx - hw, cy - hd, cz + h, ox, oy, scale)
    t1 = iso_project(cx + hw, cy - hd, cz + h, ox, oy, scale)
    t2 = iso_project(cx + hw, cy + hd, cz + h, ox, oy, scale)
    t3 = iso_project(cx - hw, cy + hd, cz + h, ox, oy, scale)

    # Bottom face corners visible on left/right (z = cz)
    b1 = iso_project(cx + hw, cy - hd, cz, ox, oy, scale)
    b2 = iso_project(cx + hw, cy + hd, cz, ox, oy, scale)
    b3 = iso_project(cx - hw, cy + hd, cz, ox, oy, scale)

    def pts(coords: list[tuple[float, float]]) -> str:
        return " ".join(f"{px},{py}" for px, py in coords)

    top = pts([t0, t1, t2, t3])
    left = pts([t3, t2, b2, b3])
    right = pts([t2, t1, b1, b2])
    return top, left, right


def draw_iso_box(
    cx: float,
    cy: float,
    cz: float,
    w: float,
    d: float,
    h: float,
    ox: float,
    oy: float,
    top_fill: str,
    left_fill: str,
    right_fill: str,
    stroke: str = "rgba(255,255,255,0.12)",
    scale: float = 1.0,
) -> str:
    """Render a 3D isometric box as an SVG <g> element."""
    top, left, right = iso_cube_paths(cx, cy, cz, w, d, h, ox, oy, scale)
    return (
        f'<g stroke="{stroke}" stroke-width="0.8" stroke-linejoin="round">'
        f'<polygon points="{left}" fill="{left_fill}"/>'
        f'<polygon points="{right}" fill="{right_fill}"/>'
        f'<polygon points="{top}" fill="{top_fill}"/>'
        f"</g>"
    )


def svg_header(width: int, height: int, title: str, extra_defs: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="55%" stop-color="#13111C"/>
      <stop offset="100%" stop-color="#1A1025"/>
    </linearGradient>
    <radialGradient id="pinkGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{PINK_MAIN}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{PINK_MAIN}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="pinkText" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PINK_LIGHT}"/>
      <stop offset="50%" stop-color="{PINK_MAIN}"/>
      <stop offset="100%" stop-color="{PURPLE}"/>
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    {extra_defs}
  </defs>
  <rect width="{width}" height="{height}" rx="16" fill="url(#bgGrad)" stroke="#2D1B36" stroke-width="1.2"/>
"""


def generate_hero_3d() -> str:
    """Isometric cyber-skyline hero banner for Nguyen Thi Phuong Nhung."""
    W, H = 960, 320
    ox, oy = 690, 210

    # Grid base
    grid_lines = []
    for i in range(-4, 5):
        p1 = iso_project(i * 28, -112, 0, ox, oy)
        p2 = iso_project(i * 28, 112, 0, ox, oy)
        grid_lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="#F472B6" stroke-opacity="0.12" stroke-width="1"/>')
        q1 = iso_project(-112, i * 28, 0, ox, oy)
        q2 = iso_project(112, i * 28, 0, ox, oy)
        grid_lines.append(f'<line x1="{q1[0]}" y1="{q1[1]}" x2="{q2[0]}" y2="{q2[1]}" stroke="#F472B6" stroke-opacity="0.12" stroke-width="1"/>')

    # Towers: (x, y, w, d, h, color_scheme, bob_amp, dur, delay)
    # Sorted back-to-front by (x + y) for proper painter's algorithm
    towers = [
        (-70, -70, 26, 26, 52, "purple", 5, 4.2, 0.0),
        (-25, -70, 26, 26, 78, "pink", 7, 3.8, 0.5),
        (20, -65, 24, 24, 46, "cyan", 4, 4.5, 1.0),
        (-70, -25, 26, 26, 68, "pink", 6, 4.0, 0.3),
        (-20, -20, 34, 34, 112, "hero", 8, 3.6, 0.8),
        (30, -20, 26, 26, 62, "purple", 5, 4.1, 1.2),
        (-65, 25, 24, 24, 42, "cyan", 4, 4.6, 0.4),
        (-20, 30, 28, 28, 72, "pink", 6, 3.9, 1.5),
        (30, 30, 26, 26, 54, "purple", 5, 4.3, 0.9),
    ]
    towers.sort(key=lambda t: t[0] + t[1])

    palettes = {
        "hero": (PINK_LIGHT, PINK_MAIN, PINK_DEEP),
        "pink": ("#F9A8D4", "#EC4899", "#BE185D"),
        "purple": ("#D8B4FE", "#A855F7", "#6B21A8"),
        "cyan": ("#A5F3FC", "#06B6D4", "#0E7490"),
    }

    tower_svgs = []
    for idx, (x, y, w, d, h, scheme, amp, dur, delay) in enumerate(towers):
        top_c, left_c, right_c = palettes[scheme]
        box = draw_iso_box(x, y, 0, w, d, h, ox, oy, top_c, left_c, right_c)
        # Floating cap on the hero tower
        cap = ""
        if scheme == "hero":
            cap = draw_iso_box(x, y, h + 12, 18, 18, 12, ox, oy, "#FFFFFF", PINK_LIGHT, PINK_MAIN)
        tower_svgs.append(
            f'<g>'
            f'  <animateTransform attributeName="transform" type="translate" '
            f'values="0,0; 0,-{amp}; 0,0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" '
            f'calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'  {box}{cap}'
            f'</g>'
        )

    # Stars / particles
    particles = [
        (460, 55, 2.2, PINK_LIGHT, 3.1),
        (520, 95, 1.8, CYAN, 4.0),
        (845, 70, 2.5, PINK_MAIN, 3.5),
        (870, 150, 1.6, PURPLE, 4.4),
        (500, 240, 2.0, PINK_MAIN, 3.8),
        (830, 255, 2.0, CYAN, 3.3),
    ]
    particle_svg = "".join(
        f'<circle cx="{px}" cy="{py}" r="{r}" fill="{col}" opacity="0.75">'
        f'<animate attributeName="opacity" values="0.2;0.95;0.2" dur="{d}s" repeatCount="indefinite"/>'
        f'</circle>'
        for px, py, r, col, d in particles
    )

    body = f"""
  <ellipse cx="690" cy="180" rx="220" ry="120" fill="url(#pinkGlow)"/>
  {particle_svg}

  <!-- Left Typography -->
  <g transform="translate(52, 68)">
    <rect x="0" y="0" width="214" height="26" rx="13" fill="#1F122B" stroke="{PINK_MAIN}" stroke-opacity="0.55"/>
    <circle cx="16" cy="13" r="4.5" fill="{PINK_MAIN}">
      <animate attributeName="opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="28" y="17" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" fill="{PINK_LIGHT}" font-weight="600">APPSEC &amp; CYBERSECURITY</text>

    <text x="0" y="72" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="33" font-weight="800" fill="{TEXT_PRIMARY}">Nguyễn Thị</text>
    <text x="0" y="114" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="35" font-weight="800" fill="url(#pinkText)">Phương Nhung</text>

    <text x="0" y="148" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="14.5" fill="{TEXT_MUTED}">
      IT Student · Application Security Enthusiast · @pon0212
    </text>

    <!-- Mini terminal prompt -->
    <rect x="0" y="172" width="380" height="36" rx="8" fill="#0B0E14" stroke="#2D1B36"/>
    <text x="14" y="194" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="{PINK_MAIN}">$ whoami</text>
    <text x="84" y="194" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="{TEXT_PRIMARY}">sec-learner &amp;&amp; future AppSec Engineer</text>
  </g>

  <!-- Right 3D Isometric Skyline -->
  <g>
    {''.join(grid_lines)}
    {''.join(tower_svgs)}
  </g>
</svg>
"""
    return svg_header(W, H, "Nguyễn Thị Phương Nhung — 3D Cyber Hero", "") + body


def generate_security_loop_3d() -> str:
    """5-stage 3D isometric AppSec loop: Code -> Audit -> Pentest -> Patch -> Harden."""
    W, H = 960, 230
    stages = [
        ("CODE", "Build cleanly", 120, PINK_LIGHT, PINK_MAIN, PINK_DEEP, 0.0),
        ("AUDIT", "Review &amp; SAST", 295, "#D8B4FE", PURPLE, "#6B21A8", 0.4),
        ("PENTEST", "Burp &amp; OWASP", 480, "#A5F3FC", CYAN, "#0E7490", 0.8),
        ("PATCH", "Fix root cause", 665, "#F9A8D4", "#EC4899", "#BE185D", 1.2),
        ("HARDEN", "Ship securely", 840, PINK_LIGHT, PINK_MAIN, PINK_DEEP, 1.6),
    ]

    connectors = []
    for i in range(len(stages) - 1):
        x1 = stages[i][2] + 46
        x2 = stages[i + 1][2] - 46
        y = 112
        connectors.append(
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{PINK_MAIN}" stroke-opacity="0.35" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<circle r="4" fill="{PINK_LIGHT}" filter="url(#softGlow)">'
            f'  <animateMotion dur="1.6s" begin="{i * 0.35}s" repeatCount="indefinite" path="M {x1},{y} L {x2},{y}"/>'
            f'</circle>'
        )

    # Return loop arc from Harden back to Code
    loop_path = "M 840,165 C 840,205 120,205 120,165"
    connectors.append(
        f'<path d="{loop_path}" fill="none" stroke="{PURPLE}" stroke-opacity="0.35" stroke-width="1.8" stroke-dasharray="6 6"/>'
        f'<circle r="4" fill="{CYAN}" filter="url(#softGlow)">'
        f'  <animateMotion dur="3.4s" repeatCount="indefinite" path="{loop_path}"/>'
        f'</circle>'
    )

    nodes = []
    for label, sub, cx, top_c, left_c, right_c, delay in stages:
        box = draw_iso_box(0, 0, 0, 34, 34, 24, cx, 118, top_c, left_c, right_c)
        nodes.append(
            f'<g>'
            f'  <g>'
            f'    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-6; 0,0" dur="3.2s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'    {box}'
            f'  </g>'
            f'  <text x="{cx}" y="160" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}">{label}</text>'
            f'  <text x="{cx}" y="176" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" fill="{TEXT_MUTED}">{sub}</text>'
            f'</g>'
        )

    title_svg = (
        f'<text x="480" y="34" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
        f'font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2">SECURE SOFTWARE LIFECYCLE · 3D LOOP</text>'
    )

    body = f"""
  <ellipse cx="480" cy="115" rx="380" ry="70" fill="url(#pinkGlow)"/>
  {title_svg}
  {''.join(connectors)}
  {''.join(nodes)}
</svg>
"""
    return svg_header(W, H, "Secure Software Lifecycle 3D Loop") + body


def generate_stack_orbit_3d() -> str:
    """3D isometric core cube with orbiting tech stack nodes."""
    W, H = 960, 320
    cx, cy = 480, 165

    # Orbiting items: (label, color, rx, ry, dur, phase_offset_sec)
    orbit_items = [
        ("Python", "#38BDF8", 240, 72, 14, 0),
        ("Burp Suite", PINK_MAIN, 240, 72, 14, -2.8),
        ("OWASP Top 10", PINK_LIGHT, 240, 72, 14, -5.6),
        ("C / C++", PURPLE, 240, 72, 14, -8.4),
        ("Java", "#FB923C", 240, 72, 14, -11.2),
        ("JavaScript", "#FACC15", 340, 102, 19, -1.5),
        ("C#", "#C084FC", 340, 102, 19, -5.3),
        ("Linux", "#34D399", 340, 102, 19, -9.1),
        ("MySQL", CYAN, 340, 102, 19, -12.9),
        ("Git / GitHub", "#F87171", 340, 102, 19, -16.7),
    ]

    orbit_rings = (
        f'<ellipse cx="{cx}" cy="{cy}" rx="240" ry="72" fill="none" stroke="{PINK_MAIN}" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="4 6"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="340" ry="102" fill="none" stroke="{PURPLE}" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="4 6"/>'
    )

    # Core 3D cube
    core_cube = (
        f'<g>'
        f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-7; 0,0" dur="3.6s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'  {draw_iso_box(0, 0, -24, 48, 48, 48, cx, cy, PINK_LIGHT, PINK_MAIN, PINK_DEEP)}'
        f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="800" fill="{BG_DARK}">APPSEC</text>'
        f'</g>'
    )

    # Generate elliptical motion paths
    nodes_svg = []
    for label, col, rx, ry, dur, begin in orbit_items:
        path_d = (
            f"M {cx + rx},{cy} "
            f"A {rx},{ry} 0 1,1 {cx - rx},{cy} "
            f"A {rx},{ry} 0 1,1 {cx + rx},{cy}"
        )
        pill_w = max(72, len(label) * 8 + 24)
        nodes_svg.append(
            f'<g>'
            f'  <animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
            f'  <animate attributeName="opacity" values="0.95;0.45;0.95;1;0.95" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'  <rect x="{-pill_w / 2}" y="-14" width="{pill_w}" height="28" rx="14" fill="#131824" stroke="{col}" stroke-width="1.4"/>'
            f'  <circle cx="{-pill_w / 2 + 12}" cy="0" r="3.5" fill="{col}"/>'
            f'  <text x="5" y="4" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{label}</text>'
            f'</g>'
        )

    body = f"""
  <ellipse cx="{cx}" cy="{cy}" rx="280" ry="95" fill="url(#pinkGlow)"/>
  <text x="{cx}" y="34" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2">TECH STACK &amp; SECURITY ORBIT</text>
  {orbit_rings}
  {core_cube}
  {''.join(nodes_svg)}
</svg>
"""
    return svg_header(W, H, "Tech Stack 3D Orbit") + body


def generate_footer_3d() -> str:
    """3D isometric cyber-horizon footer card with AppSec tagline."""
    W, H = 960, 170

    # Decorative 3D cubes on left & right sides
    left_cubes = (
        f'<g>'
        f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-5; 0,0" dur="3.6s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'  {draw_iso_box(0, 0, 0, 26, 26, 36, 95, 118, PINK_LIGHT, PINK_MAIN, PINK_DEEP)}'
        f'  {draw_iso_box(34, 14, 0, 18, 18, 22, 95, 118, "#D8B4FE", PURPLE, "#6B21A8")}'
        f'</g>'
    )
    right_cubes = (
        f'<g>'
        f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-5; 0,0" dur="4.0s" begin="0.8s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'  {draw_iso_box(0, 0, 0, 26, 26, 36, 865, 118, "#A5F3FC", CYAN, "#0E7490")}'
        f'  {draw_iso_box(-34, 14, 0, 18, 18, 22, 865, 118, PINK_LIGHT, PINK_MAIN, PINK_DEEP)}'
        f'</g>'
    )

    body = f"""
  <ellipse cx="480" cy="95" rx="340" ry="65" fill="url(#pinkGlow)"/>
  <path d="M 0,132 Q 240,108 480,126 T 960,118 L 960,170 L 0,170 Z" fill="{PINK_DEEP}" fill-opacity="0.16"/>
  <path d="M 0,142 Q 240,122 480,138 T 960,130" fill="none" stroke="{PINK_MAIN}" stroke-opacity="0.45" stroke-width="1.5"/>

  {left_cubes}
  {right_cubes}

  <g text-anchor="middle">
    <text x="480" y="54" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="{PINK_MAIN}" letter-spacing="2.5">APPSEC · SECURE CODING · PENTESTING</text>
    <text x="480" y="92" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="25" font-weight="800" fill="url(#pinkText)">"Break to understand. Build to protect."</text>
    <text x="480" y="122" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="13.5" fill="{TEXT_MUTED}">Nguyễn Thị Phương Nhung · @pon0212 · Always learning, always securing</text>
  </g>
</svg>
"""
    return svg_header(W, H, "pon0212 3D Footer") + body


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "hero-3d.svg": generate_hero_3d(),
        "security-loop-3d.svg": generate_security_loop_3d(),
        "stack-orbit-3d.svg": generate_stack_orbit_3d(),
        "footer-3d.svg": generate_footer_3d(),
    }
    for name, content in files.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"Generated {path}")


if __name__ == "__main__":
    main()
