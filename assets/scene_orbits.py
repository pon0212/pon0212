"""The two orbit images (secure lifecycle loop and tech stack orbit)."""

from __future__ import annotations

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
