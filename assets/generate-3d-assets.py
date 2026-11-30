#!/usr/bin/env python3
"""Generate high-detail animated 3D isometric SVG assets for pon0212's GitHub Profile README.

Pure Python standard library — no external dependencies required.
Outputs:
  - assets/hero-3d.svg
  - assets/security-loop-3d.svg
  - assets/stack-orbit-3d.svg
  - assets/footer-3d.svg
"""

from __future__ import annotations

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

BG_DARK = "#0D1117"
PINK_LIGHT = "#FBCFE8"
PINK_MAIN = "#F472B6"
PINK_DEEP = "#DB2777"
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


def pts(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{px},{py}" for px, py in coords)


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
) -> tuple[str, str, str, str]:
    """Return SVG polygon point strings for (top, left, right, base_shadow) of an isometric box."""
    hw, hd = w / 2.0, d / 2.0

    t0 = iso_project(cx - hw, cy - hd, cz + h, ox, oy, scale)
    t1 = iso_project(cx + hw, cy - hd, cz + h, ox, oy, scale)
    t2 = iso_project(cx + hw, cy + hd, cz + h, ox, oy, scale)
    t3 = iso_project(cx - hw, cy + hd, cz + h, ox, oy, scale)

    b0 = iso_project(cx - hw, cy - hd, cz, ox, oy, scale)
    b1 = iso_project(cx + hw, cy - hd, cz, ox, oy, scale)
    b2 = iso_project(cx + hw, cy + hd, cz, ox, oy, scale)
    b3 = iso_project(cx - hw, cy + hd, cz, ox, oy, scale)

    top = pts([t0, t1, t2, t3])
    left = pts([t3, t2, b2, b3])
    right = pts([t2, t1, b1, b2])
    shadow = pts([b0, b1, b2, b3])
    return top, left, right, shadow


def draw_iso_box(
    cx: float,
    cy: float,
    cz: float,
    w: float,
    d: float,
    h: float,
    ox: float,
    oy: float,
    scheme: str = "pink",
    scale: float = 1.0,
    with_shadow: bool = False,
    neon_rim: bool = True,
) -> str:
    """Render a gradient-shaded 3D isometric box with optional ground shadow & specular rim."""
    top, left, right, shadow = iso_cube_paths(cx, cy, cz, w, d, h, ox, oy, scale)
    rim_colors = {
        "pink": "#FBCFE8",
        "purple": "#E9D5FF",
        "cyan": "#A5F3FC",
        "dark": "#F472B6",
        "glass": "#FFFFFF",
    }
    rim = rim_colors.get(scheme, "rgba(255,255,255,0.35)")
    stroke_attr = f'stroke="{rim}" stroke-opacity="0.45" stroke-width="0.9"' if neon_rim else 'stroke="none"'

    shadow_svg = ""
    if with_shadow:
        s_top, _, _, _ = iso_cube_paths(cx + 4, cy + 4, 0, w * 1.08, d * 1.08, 0, ox, oy, scale)
        shadow_svg = f'<polygon points="{s_top}" fill="#05070B" fill-opacity="0.55"/>'

    return (
        f"{shadow_svg}"
        f'<g stroke-linejoin="round">'
        f'  <polygon points="{left}" fill="url(#{scheme}Left)" stroke="rgba(255,255,255,0.08)" stroke-width="0.6"/>'
        f'  <polygon points="{right}" fill="url(#{scheme}Right)" stroke="rgba(255,255,255,0.06)" stroke-width="0.6"/>'
        f'  <polygon points="{top}" fill="url(#{scheme}Top)" {stroke_attr}/>'
        f"</g>"
    )


def draw_tower_bands(
    cx: float,
    cy: float,
    w: float,
    d: float,
    z_levels: list[float],
    ox: float,
    oy: float,
    color: str,
) -> str:
    """Draw glowing horizontal LED/window bands along the left and right faces of a tower."""
    hw, hd = w / 2.0, d / 2.0
    bands = []
    for z in z_levels:
        p_l0 = iso_project(cx - hw + 2, cy + hd, z, ox, oy)
        p_l1 = iso_project(cx + hw - 2, cy + hd, z, ox, oy)
        p_r0 = iso_project(cx + hw, cy + hd - 2, z, ox, oy)
        p_r1 = iso_project(cx + hw, cy - hd + 2, z, ox, oy)
        bands.append(
            f'<line x1="{p_l0[0]}" y1="{p_l0[1]}" x2="{p_l1[0]}" y2="{p_l1[1]}" stroke="{color}" stroke-width="1.6" stroke-opacity="0.8" stroke-linecap="round"/>'
            f'<line x1="{p_r0[0]}" y1="{p_r0[1]}" x2="{p_r1[0]}" y2="{p_r1[1]}" stroke="{color}" stroke-width="1.4" stroke-opacity="0.55" stroke-linecap="round"/>'
        )
    return "".join(bands)


def shared_defs() -> str:
    return f"""
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090C12"/>
      <stop offset="50%" stop-color="#110E1A"/>
      <stop offset="100%" stop-color="#1A0F24"/>
    </linearGradient>
    <radialGradient id="pinkGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{PINK_MAIN}" stop-opacity="0.32"/>
      <stop offset="55%" stop-color="{PURPLE}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{PINK_MAIN}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="cyanGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="pinkText" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FDF2F8"/>
      <stop offset="45%" stop-color="{PINK_MAIN}"/>
      <stop offset="100%" stop-color="{PURPLE}"/>
    </linearGradient>

    <!-- 3D Face Shading Gradients -->
    <linearGradient id="pinkTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FDF2F8"/>
      <stop offset="55%" stop-color="#F9A8D4"/>
      <stop offset="100%" stop-color="#F472B6"/>
    </linearGradient>
    <linearGradient id="pinkLeft" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#EC4899"/>
      <stop offset="100%" stop-color="#9D174D"/>
    </linearGradient>
    <linearGradient id="pinkRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#BE185D"/>
      <stop offset="100%" stop-color="#500724"/>
    </linearGradient>

    <linearGradient id="purpleTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F3E8FF"/>
      <stop offset="60%" stop-color="#C084FC"/>
      <stop offset="100%" stop-color="#A855F7"/>
    </linearGradient>
    <linearGradient id="purpleLeft" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#9333EA"/>
      <stop offset="100%" stop-color="#581C87"/>
    </linearGradient>
    <linearGradient id="purpleRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6B21A8"/>
      <stop offset="100%" stop-color="#3B0764"/>
    </linearGradient>

    <linearGradient id="cyanTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ECFEFF"/>
      <stop offset="60%" stop-color="#67E8F9"/>
      <stop offset="100%" stop-color="#22D3EE"/>
    </linearGradient>
    <linearGradient id="cyanLeft" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#06B6D4"/>
      <stop offset="100%" stop-color="#0E7490"/>
    </linearGradient>
    <linearGradient id="cyanRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#155E75"/>
      <stop offset="100%" stop-color="#083344"/>
    </linearGradient>

    <linearGradient id="darkTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2A2438"/>
      <stop offset="100%" stop-color="#191524"/>
    </linearGradient>
    <linearGradient id="darkLeft" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1B1626"/>
      <stop offset="100%" stop-color="#0E0B14"/>
    </linearGradient>
    <linearGradient id="darkRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#120F1A"/>
      <stop offset="100%" stop-color="#07050A"/>
    </linearGradient>

    <linearGradient id="glassTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#F472B6" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="glassLeft" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#F472B6" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#A855F7" stop-opacity="0.18"/>
    </linearGradient>
    <linearGradient id="glassRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#A855F7" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#1E1B4B" stop-opacity="0.22"/>
    </linearGradient>

    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    """


def svg_header(width: int, height: int, title: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">
  <defs>
    {shared_defs()}
  </defs>
  <rect width="{width}" height="{height}" rx="18" fill="url(#bgGrad)" stroke="#3B1D4A" stroke-width="1.2"/>
"""


def generate_hero_3d() -> str:
    """High-detail isometric cyber-fortress skyline for Nguyen Thi Phuong Nhung."""
    W, H = 960, 340
    ox, oy = 700, 232

    # Isometric base platform (two-tier dark plinth)
    base_platform = (
        draw_iso_box(0, 0, -14, 210, 210, 10, ox, oy, "dark", neon_rim=True)
        + draw_iso_box(0, 0, -4, 186, 186, 4, ox, oy, "dark", neon_rim=True)
    )

    # Fine isometric circuit grid on platform
    grid_lines = []
    for i in range(-3, 4):
        p1 = iso_project(i * 28, -88, 0.5, ox, oy)
        p2 = iso_project(i * 28, 88, 0.5, ox, oy)
        grid_lines.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{PINK_MAIN}" stroke-opacity="0.16" stroke-width="0.9"/>')
        q1 = iso_project(-88, i * 28, 0.5, ox, oy)
        q2 = iso_project(88, i * 28, 0.5, ox, oy)
        grid_lines.append(f'<line x1="{q1[0]}" y1="{q1[1]}" x2="{q2[0]}" y2="{q2[1]}" stroke="{PINK_MAIN}" stroke-opacity="0.16" stroke-width="0.9"/>')

    # Animated data packets along grid lines
    c1_a, c1_b = iso_project(-84, 28, 1, ox, oy), iso_project(84, 28, 1, ox, oy)
    c2_a, c2_b = iso_project(28, -84, 1, ox, oy), iso_project(28, 84, 1, ox, oy)
    grid_pulses = (
        f'<circle r="2.6" fill="{CYAN}" filter="url(#softGlow)"><animateMotion dur="2.8s" repeatCount="indefinite" path="M {c1_a[0]},{c1_a[1]} L {c1_b[0]},{c1_b[1]}"/></circle>'
        f'<circle r="2.6" fill="{PINK_LIGHT}" filter="url(#softGlow)"><animateMotion dur="3.4s" repeatCount="indefinite" path="M {c2_a[0]},{c2_a[1]} L {c2_b[0]},{c2_b[1]}"/></circle>'
    )

    # Towers: (x, y, w, d, h, scheme, bands, amp, dur, delay, is_hero)
    towers = [
        (-62, -62, 28, 28, 56, "purple", [18, 30, 42], 4, 4.4, 0.0, False),
        (-16, -64, 26, 26, 76, "dark", [20, 34, 48, 62], 5, 3.9, 0.5, False),
        (34, -60, 26, 26, 48, "cyan", [16, 28, 38], 4, 4.6, 1.1, False),
        (-64, -14, 28, 28, 72, "dark", [18, 32, 46, 60], 5, 4.1, 0.3, False),
        (-12, -12, 38, 38, 114, "pink", [24, 42, 60, 78, 96], 7, 3.5, 0.7, True),
        (40, -14, 28, 28, 64, "purple", [18, 32, 46], 5, 4.2, 1.3, False),
        (-58, 38, 26, 26, 44, "cyan", [16, 28], 4, 4.5, 0.6, False),
        (-14, 40, 28, 28, 68, "purple", [18, 32, 48], 5, 3.8, 1.4, False),
        (38, 38, 26, 26, 52, "dark", [16, 28, 40], 4, 4.3, 0.9, False),
    ]
    towers.sort(key=lambda t: t[0] + t[1])

    tower_svgs = []
    for x, y, w, d, h, scheme, bands, amp, dur, delay, is_hero in towers:
        band_col = CYAN if scheme in ("cyan", "dark") else PINK_LIGHT
        base_box = draw_iso_box(x, y, 0, w, d, h, ox, oy, scheme, with_shadow=True)
        led_bands = draw_tower_bands(x, y, w, d, bands, ox, oy, band_col)
        cap = ""
        if is_hero:
            # Tiered glassmorphic crown + levitating neon crystal
            crown = draw_iso_box(x, y, h, w - 10, d - 10, 12, ox, oy, "glass")
            crystal = draw_iso_box(x, y, h + 24, 16, 16, 16, ox, oy, "cyan")
            cap = (
                f"{crown}"
                f'<g><animateTransform attributeName="transform" type="translate" values="0,0; 0,-6; 0,0" dur="2.4s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>{crystal}</g>'
            )
        else:
            # Thin neon cap rim
            cap = draw_iso_box(x, y, h, w - 8, d - 8, 4, ox, oy, "glass")

        tower_svgs.append(
            f'<g>'
            f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-{amp}; 0,0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'  {base_box}{led_bands}{cap}'
            f'</g>'
        )

    # Ambient stars
    stars = [
        (470, 52, 2.0, PINK_LIGHT, 3.0),
        (535, 88, 1.7, CYAN, 3.8),
        (875, 65, 2.3, PINK_MAIN, 3.4),
        (890, 168, 1.8, PURPLE, 4.2),
        (510, 265, 1.9, PINK_MAIN, 3.7),
        (850, 285, 2.1, CYAN, 3.2),
    ]
    star_svg = "".join(
        f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{col}">'
        f'<animate attributeName="opacity" values="0.2;0.95;0.2" dur="{d}s" repeatCount="indefinite"/>'
        f'</circle>'
        for sx, sy, r, col, d in stars
    )

    body = f"""
  <ellipse cx="700" cy="185" rx="230" ry="130" fill="url(#pinkGlow)"/>
  <ellipse cx="780" cy="125" rx="120" ry="70" fill="url(#cyanGlow)"/>
  {star_svg}

  <!-- Left Typography -->
  <g transform="translate(52, 66)">
    <rect x="0" y="0" width="224" height="28" rx="14" fill="#1C1028" stroke="{PINK_MAIN}" stroke-opacity="0.6"/>
    <circle cx="16" cy="14" r="4.5" fill="{PINK_MAIN}" filter="url(#softGlow)">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="30" y="18" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="{PINK_LIGHT}" font-weight="700" letter-spacing="0.8">APPSEC &amp; CYBERSECURITY</text>

    <text x="0" y="76" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="35" font-weight="800" fill="{TEXT_PRIMARY}">Nguyễn Thị</text>
    <text x="0" y="120" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="37" font-weight="800" fill="url(#pinkText)">Phương Nhung</text>

    <text x="0" y="154" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="14.5" fill="{TEXT_MUTED}">
      IT Student · Application Security Enthusiast · @pon0212
    </text>

    <rect x="0" y="180" width="400" height="40" rx="10" fill="#090C12" stroke="#3B1D4A"/>
    <circle cx="16" cy="200" r="3.5" fill="#EF4444"/>
    <circle cx="28" cy="200" r="3.5" fill="#F59E0B"/>
    <circle cx="40" cy="200" r="3.5" fill="#10B981"/>
    <text x="58" y="204" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="{PINK_MAIN}">$ whoami</text>
    <text x="128" y="204" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="{TEXT_PRIMARY}">sec-learner &amp;&amp; future AppSec</text>
  </g>

  <!-- Right 3D Isometric Cyber Fortress -->
  <g>
    {base_platform}
    {''.join(grid_lines)}
    {grid_pulses}
    {''.join(tower_svgs)}
  </g>
</svg>
"""
    return svg_header(W, H, "Nguyễn Thị Phương Nhung — 3D Cyber Hero") + body


def generate_security_loop_3d() -> str:
    """5-stage 3D tiered isometric pedestals: Code -> Audit -> Pentest -> Patch -> Harden."""
    W, H = 960, 250
    stages = [
        ("CODE", "Build cleanly", 120, "pink", 0.0),
        ("AUDIT", "Review &amp; SAST", 300, "purple", 0.4),
        ("PENTEST", "Burp &amp; OWASP", 480, "cyan", 0.8),
        ("PATCH", "Fix root cause", 660, "pink", 1.2),
        ("HARDEN", "Ship securely", 840, "purple", 1.6),
    ]

    connectors = []
    for i in range(len(stages) - 1):
        x1 = stages[i][2] + 48
        x2 = stages[i + 1][2] - 48
        y = 122
        connectors.append(
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{PINK_MAIN}" stroke-opacity="0.35" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<circle r="4" fill="{PINK_LIGHT}" filter="url(#softGlow)">'
            f'  <animateMotion dur="1.5s" begin="{i * 0.35}s" repeatCount="indefinite" path="M {x1},{y} L {x2},{y}"/>'
            f'</circle>'
        )

    loop_path = "M 840,185 C 840,232 120,232 120,185"
    connectors.append(
        f'<path d="{loop_path}" fill="none" stroke="{CYAN}" stroke-opacity="0.32" stroke-width="1.8" stroke-dasharray="6 6"/>'
        f'<circle r="4" fill="{CYAN}" filter="url(#softGlow)">'
        f'  <animateMotion dur="3.4s" repeatCount="indefinite" path="{loop_path}"/>'
        f'</circle>'
    )

    nodes = []
    for label, sub, cx, scheme, delay in stages:
        # Tiered 3D pedestal: dark base + colored body + floating glass crystal
        pedestal = (
            draw_iso_box(0, 0, -8, 48, 48, 8, cx, 134, "dark", with_shadow=True)
            + draw_iso_box(0, 0, 0, 36, 36, 20, cx, 134, scheme)
            + draw_iso_box(0, 0, 26, 20, 20, 14, cx, 134, "glass")
        )
        nodes.append(
            f'<g>'
            f'  <g>'
            f'    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-6; 0,0" dur="3.2s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'    {pedestal}'
            f'  </g>'
            f'  <text x="{cx}" y="176" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" font-weight="700" fill="{TEXT_PRIMARY}">{label}</text>'
            f'  <text x="{cx}" y="194" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" fill="{TEXT_MUTED}">{sub}</text>'
            f'</g>'
        )

    body = f"""
  <ellipse cx="480" cy="125" rx="400" ry="75" fill="url(#pinkGlow)"/>
  <text x="480" y="34" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2.2">SECURE SOFTWARE LIFECYCLE · 3D LOOP</text>
  {''.join(connectors)}
  {''.join(nodes)}
</svg>
"""
    return svg_header(W, H, "Secure Software Lifecycle 3D Loop") + body


def generate_stack_orbit_3d() -> str:
    """Multi-block 3D isometric cyber core with orbiting tech stack nodes."""
    W, H = 960, 330
    cx, cy = 480, 172

    orbit_items = [
        ("Python", "#38BDF8", 245, 72, 14, 0),
        ("Burp Suite", PINK_MAIN, 245, 72, 14, -2.8),
        ("OWASP Top 10", PINK_LIGHT, 245, 72, 14, -5.6),
        ("C / C++", PURPLE, 245, 72, 14, -8.4),
        ("Java", "#FB923C", 245, 72, 14, -11.2),
        ("JavaScript", "#FACC15", 350, 104, 19, -1.5),
        ("C#", "#C084FC", 350, 104, 19, -5.3),
        ("Linux", "#34D399", 350, 104, 19, -9.1),
        ("MySQL", CYAN, 350, 104, 19, -12.9),
        ("Git / GitHub", "#F87171", 350, 104, 19, -16.7),
    ]

    orbit_rings = (
        f'<ellipse cx="{cx}" cy="{cy}" rx="245" ry="72" fill="none" stroke="{PINK_MAIN}" stroke-opacity="0.25" stroke-width="1.3" stroke-dasharray="4 6"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="350" ry="104" fill="none" stroke="{PURPLE}" stroke-opacity="0.24" stroke-width="1.3" stroke-dasharray="4 6"/>'
    )

    # Multi-layered 3D core: dark base + 2x2 cluster of glowing blocks + top glass holo-cube
    core_blocks = (
        draw_iso_box(0, 0, -28, 72, 72, 10, cx, cy, "dark", with_shadow=True)
        + draw_iso_box(-16, -16, -18, 26, 26, 24, cx, cy, "purple")
        + draw_iso_box(16, -16, -18, 26, 26, 24, cx, cy, "cyan")
        + draw_iso_box(-16, 16, -18, 26, 26, 24, cx, cy, "pink")
        + draw_iso_box(16, 16, -18, 26, 26, 30, cx, cy, "pink")
        + draw_iso_box(0, 0, 16, 34, 34, 18, cx, cy, "glass")
    )
    core_cube = (
        f'<g>'
        f'  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-7; 0,0" dur="3.5s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'  {core_blocks}'
        f'  <text x="{cx}" y="{cy + 46}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="800" fill="{PINK_LIGHT}" letter-spacing="1.5">APPSEC CORE</text>'
        f'</g>'
    )

    nodes_svg = []
    for label, col, rx, ry, dur, begin in orbit_items:
        path_d = (
            f"M {cx + rx},{cy} "
            f"A {rx},{ry} 0 1,1 {cx - rx},{cy} "
            f"A {rx},{ry} 0 1,1 {cx + rx},{cy}"
        )
        pill_w = max(76, len(label) * 8 + 26)
        nodes_svg.append(
            f'<g>'
            f'  <animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
            f'  <animate attributeName="opacity" values="0.98;0.45;0.98;1;0.98" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'  <rect x="{-pill_w / 2}" y="-15" width="{pill_w}" height="30" rx="15" fill="#111622" stroke="{col}" stroke-width="1.4"/>'
            f'  <circle cx="{-pill_w / 2 + 13}" cy="0" r="3.8" fill="{col}" filter="url(#softGlow)"/>'
            f'  <text x="6" y="4" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{label}</text>'
            f'</g>'
        )

    body = f"""
  <ellipse cx="{cx}" cy="{cy}" rx="290" ry="98" fill="url(#pinkGlow)"/>
  <text x="{cx}" y="34" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2.2">TECH STACK &amp; SECURITY ORBIT</text>
  {orbit_rings}
  {core_cube}
  {''.join(nodes_svg)}
</svg>
"""
    return svg_header(W, H, "Tech Stack 3D Orbit") + body


def generate_footer_3d() -> str:
    """3D isometric cyber-horizon footer card with AppSec tagline & aurora waves."""
    W, H = 960, 195

    # Subtle isometric horizon grid lines on bottom floor
    horizon_lines = []
    for x in range(-40, 1020, 60):
        horizon_lines.append(
            f'<line x1="{x}" y1="195" x2="{480 + (x - 480) * 0.55:.1f}" y2="128" stroke="{PINK_MAIN}" stroke-opacity="0.12" stroke-width="0.9"/>'
        )
    for y in (136, 150, 168):
        horizon_lines.append(
            f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{PURPLE}" stroke-opacity="0.12" stroke-width="0.8"/>'
        )

    left_cluster = (
        f'<g>'
        f'  {draw_iso_box(0, 0, -8, 68, 68, 8, 108, 146, "dark", with_shadow=True)}'
        f'  <g>'
        f'    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-5; 0,0" dur="3.6s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'    {draw_iso_box(-12, -10, 0, 26, 26, 44, 108, 146, "pink")}'
        f'    {draw_iso_box(-12, -10, 44, 16, 16, 10, 108, 146, "glass")}'
        f'    {draw_iso_box(18, 14, 0, 20, 20, 26, 108, 146, "purple")}'
        f'  </g>'
        f'</g>'
    )
    right_cluster = (
        f'<g>'
        f'  {draw_iso_box(0, 0, -8, 68, 68, 8, 852, 146, "dark", with_shadow=True)}'
        f'  <g>'
        f'    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-5; 0,0" dur="4.0s" begin="0.8s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
        f'    {draw_iso_box(12, -10, 0, 26, 26, 44, 852, 146, "cyan")}'
        f'    {draw_iso_box(12, -10, 44, 16, 16, 10, 852, 146, "glass")}'
        f'    {draw_iso_box(-18, 14, 0, 20, 20, 26, 852, 146, "pink")}'
        f'  </g>'
        f'</g>'
    )

    body = f"""
  <ellipse cx="480" cy="95" rx="380" ry="78" fill="url(#pinkGlow)"/>
  <ellipse cx="820" cy="115" rx="130" ry="60" fill="url(#cyanGlow)"/>
  {''.join(horizon_lines)}

  <!-- Aurora double wave -->
  <path d="M 0,148 Q 240,118 480,142 T 960,130 L 960,195 L 0,195 Z" fill="{PINK_DEEP}" fill-opacity="0.14"/>
  <path d="M 0,156 Q 240,130 480,150 T 960,138" fill="none" stroke="{PINK_MAIN}" stroke-opacity="0.55" stroke-width="1.5"/>
  <path d="M 0,164 Q 260,142 500,160 T 960,148" fill="none" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="1.2"/>

  {left_cluster}
  {right_cluster}

  <!-- Top status pill -->
  <rect x="315" y="24" width="330" height="24" rx="12" fill="#1C1028" stroke="{PINK_MAIN}" stroke-opacity="0.5"/>
  <circle cx="332" cy="36" r="4" fill="{PINK_MAIN}" filter="url(#softGlow)">
    <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="486" y="40" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="1.2">APPSEC · SECURE CODING · PENTESTING</text>

  <g text-anchor="middle">
    <text x="480" y="92" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="25" font-weight="800" fill="url(#pinkText)">"Break to understand. Build to protect."</text>
    <text x="480" y="122" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="13.5" fill="{TEXT_PRIMARY}" fill-opacity="0.88">Nguyễn Thị Phương Nhung · @pon0212</text>
    <text x="480" y="176" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="{TEXT_MUTED}">Thanks for stopping by! · Always learning, always securing</text>
  </g>
</svg>
"""
    return svg_header(W, H, "pon0212 3D Footer") + body


def generate_projects_3d() -> str:
    """3D isometric holographic project showcase wall for pon0212's repositories."""
    W, H = 960, 310
    projects = [
        ("KoreaGameWeek2026", "C#", "pink", 145, 132, 0.0),
        ("HUIT-DRL", "TypeScript", "purple", 368, 132, 0.7),
        ("V-Travel", "C#", "cyan", 592, 132, 1.4),
        ("QLTour", "Python", "pink", 815, 132, 2.1),
        ("DO_AN_CTDL-GT", "C++", "purple", 256, 250, 2.8),
        ("LTM", "C#", "cyan", 480, 250, 3.5),
        ("IOT", "C / Makefile", "pink", 704, 250, 4.2),
    ]

    cards = []
    for idx, (name, lang, scheme, cx, cy, delay) in enumerate(projects):
        accent = PINK_MAIN if scheme == "pink" else (PURPLE if scheme == "purple" else CYAN)
        # 3D isometric pedestal cleanly below the card
        pedestal = (
            draw_iso_box(0, 0, 0, 42, 26, 8, cx, cy + 16, "dark", with_shadow=True)
            + draw_iso_box(0, 0, 8, 30, 18, 6, cx, cy + 16, scheme)
        )
        # Hologram projection beam between pedestal and floating card
        beam = (
            f'<polygon points="{cx - 14},{cy + 4} {cx + 14},{cy + 4} {cx + 68},{cy - 18} {cx - 68},{cy - 18}" '
            f'fill="{accent}" fill-opacity="0.10"/>'
        )
        # Floating glassmorphic card cleanly above the pedestal (no overlap)
        card_y = cy - 72
        cards.append(
            f'<g>'
            f'  {pedestal}'
            f'  <g>'
            f'    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="3.6s" begin="{delay * 0.4:.1f}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1; 0.45 0 0.55 1"/>'
            f'    {beam}'
            f'    <rect x="{cx - 90}" y="{card_y}" width="180" height="54" rx="11" fill="#0F1420" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.2"/>'
            f'    <rect x="{cx - 90}" y="{card_y}" width="180" height="3.5" rx="2" fill="{accent}"/>'
            f'    <circle cx="{cx - 75}" cy="{card_y + 19}" r="3.5" fill="{accent}" filter="url(#softGlow)">'
            f'      <animate attributeName="opacity" values="1;0.3;1" dur="2.1s" begin="{delay * 0.4:.1f}s" repeatCount="indefinite"/>'
            f'    </circle>'
            f'    <text x="{cx - 64}" y="{card_y + 23}" font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}">{name}</text>'
            f'    <rect x="{cx - 64}" y="{card_y + 31}" width="{max(38, len(lang) * 7 + 14)}" height="16" rx="8" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.4" stroke-width="0.7"/>'
            f'    <text x="{cx - 57}" y="{card_y + 42}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" font-weight="600" fill="{accent}">{lang}</text>'
            f'  </g>'
            f'</g>'
        )

    body = f"""
  <ellipse cx="480" cy="165" rx="400" ry="110" fill="url(#pinkGlow)"/>
  <text x="480" y="32" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2.2">FEATURED PROJECTS · 3D HOLOGRAPHIC SHOWCASE</text>
  {''.join(cards)}
</svg>
"""
    return svg_header(W, H, "Featured Projects 3D Showcase") + body


def generate_builder_3d() -> str:
    """Animated 3D isometric milestone builder with a sweeping neon slider & labels."""
    W, H = 960, 275
    dur = 8.4

    # 7 milestones arranged left-to-right representing pon0212's journey
    milestones = [
        (132, 148, 30, 30, 42, "purple", 0.08, "C / C++", "DSA Core"),
        (248, 148, 32, 32, 54, "cyan", 0.21, "Python", "Scripting"),
        (364, 148, 32, 32, 66, "pink", 0.34, "C# / .NET", "Desktop &amp; Web"),
        (480, 148, 34, 34, 72, "purple", 0.47, "TypeScript", "Full-Stack"),
        (596, 148, 32, 32, 60, "cyan", 0.60, "Linux / Git", "Infra &amp; Ops"),
        (712, 148, 34, 34, 78, "pink", 0.73, "OWASP Top 10", "Web Security"),
        (828, 148, 38, 38, 92, "pink", 0.86, "AppSec", "Target Goal"),
    ]

    plots_svg = []
    buildings_svg = []
    labels_svg = []
    for cx, cy, w, d, h, scheme, trigger, title, sub in milestones:
        accent = PINK_MAIN if scheme == "pink" else (PURPLE if scheme == "purple" else CYAN)
        plots_svg.append(draw_iso_box(0, 0, -6, w + 14, d + 14, 6, cx, cy, "dark", with_shadow=True))

        t0 = max(0.01, trigger - 0.06)
        t1 = min(0.94, trigger + 0.06)
        key_times = f"0; {t0:.2f}; {t1:.2f}; 0.94; 1"

        house = (
            draw_iso_box(0, 0, 0, w, d, h, cx, cy, scheme)
            + draw_tower_bands(0, 0, w, d, [z for z in range(16, h, 16)], cx, cy, PINK_LIGHT if scheme != "cyan" else CYAN)
            + draw_iso_box(0, 0, h, w - 10, d - 10, 10, cx, cy, "glass")
        )
        buildings_svg.append(
            f'<g>'
            f'  <animate attributeName="opacity" values="0.14; 0.14; 1; 1; 0.14" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  <animateTransform attributeName="transform" type="translate" values="0,24; 0,24; 0,0; 0,0; 0,24" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  {house}'
            f'</g>'
        )

        # Milestone label under each plot lights up as slider passes
        labels_svg.append(
            f'<g>'
            f'  <animate attributeName="opacity" values="0.35; 0.35; 1; 1; 0.35" keyTimes="{key_times}" dur="{dur}s" repeatCount="indefinite"/>'
            f'  <text x="{cx}" y="192" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="{accent}">{title}</text>'
            f'  <text x="{cx}" y="206" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10" fill="{TEXT_MUTED}">{sub}</text>'
            f'</g>'
        )

    slider_svg = f"""
  <g>
    <animateTransform attributeName="transform" type="translate" values="88,0; 872,0; 88,0" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
    <line x1="0" y1="50" x2="0" y2="176" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.85" filter="url(#softGlow)"/>
    <rect x="-8" y="44" width="16" height="8" rx="4" fill="{PINK_LIGHT}" filter="url(#softGlow)"/>
  </g>

  <!-- Bottom Progress Slider Track -->
  <rect x="88" y="228" width="784" height="8" rx="4" fill="#181D2B" stroke="#3B1D4A" stroke-width="1"/>
  <rect x="88" y="228" width="0" height="8" rx="4" fill="url(#pinkText)">
    <animate attributeName="width" values="0; 784; 0" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
  </rect>
  <circle cx="88" cy="232" r="7" fill="{PINK_LIGHT}" stroke="{PINK_DEEP}" stroke-width="2" filter="url(#softGlow)">
    <animate attributeName="cx" values="88; 872; 88" keyTimes="0; 0.92; 1" dur="{dur}s" repeatCount="indefinite"/>
  </circle>
"""

    body = f"""
  <ellipse cx="480" cy="145" rx="410" ry="85" fill="url(#pinkGlow)"/>
  <text x="480" y="32" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="{PINK_LIGHT}" letter-spacing="2.2">3D JOURNEY BUILDER · STEP BY STEP</text>
  {''.join(plots_svg)}
  {''.join(buildings_svg)}
  {''.join(labels_svg)}
  {slider_svg}
</svg>
"""
    return svg_header(W, H, "3D Journey Builder — Step by Step") + body


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "hero-3d.svg": generate_hero_3d(),
        "security-loop-3d.svg": generate_security_loop_3d(),
        "stack-orbit-3d.svg": generate_stack_orbit_3d(),
        "projects-3d.svg": generate_projects_3d(),
        "builder-3d.svg": generate_builder_3d(),
        "footer-3d.svg": generate_footer_3d(),
    }
    for name, content in files.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"Generated {path}")


if __name__ == "__main__":
    main()
