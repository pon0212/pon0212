"""Shared drawing helpers for the profile images: flat isometric shapes plus SVG animation."""

from __future__ import annotations

import html

C = 0.8660254  # cos 30°
INK = "#0d0a14"
BG = "#16111f"
PANEL = "#251c38"
PINK = "#f472b6"
MINT = "#5eead4"
RED = "#fb7185"
AMBER = "#fbbf24"
CREAM = "#f6eee3"
LILAC = "#8d7aa8"
PURPLE = "#a78bfa"
SKY = "#7dd3fc"
MUTED = "#b8a9c9"
DIM = "#8a7a9e"
MONO = "ui-monospace,SFMono-Regular,Consolas,monospace"
SANS = "system-ui,-apple-system,Segoe UI,sans-serif"


def shade(color: str, k: float) -> str:
    """Lighten (k > 0) or darken (k < 0) a #rrggbb colour."""
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    rgb = [v + (255 - v) * k if k > 0 else v * (1 + k) for v in rgb]
    return "#" + "".join(f"{int(v):02x}" for v in rgb)


def anim(attr: str, values: str, dur: float, extra: str = "") -> str:
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" repeatCount="indefinite" {extra}/>'


def transform(kind: str, values: str, dur: float, extra: str = "") -> str:
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
            f'dur="{dur}s" repeatCount="indefinite" {extra}/>')


def move(values: str, dur: float, extra: str = "") -> str:
    return transform("translate", values, dur, extra)


def keys(*times: float) -> str:
    return 'keyTimes="' + ";".join(f"{t:.4g}" for t in times) + '"'


def text(x: float, y: float, value, size: float, fill: str, font: str = SANS,
         weight: int = 400, anchor: str = "start", extra: str = "") -> str:
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" {extra}>{html.escape(str(value))}</text>')


def svg(width: int, height: int, label: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{html.escape(label)}">'
            f'<rect width="{width}" height="{height}" rx="16" fill="{BG}"/>{body}</svg>\n')


def stars(points: list[tuple[float, float]]) -> str:
    """Twinkling dots, each on its own rhythm."""
    return "".join(
        f'<circle cx="{x}" cy="{y}" r="{1 + (i % 3) * 0.5}" fill="{CREAM}">'
        f'{anim("opacity", "0.9;0.1;0.9", round(1.7 + (i * 7 % 11) * 0.29, 2))}</circle>'
        for i, (x, y) in enumerate(points))


class Iso:
    """An isometric grid whose origin sits at screen point (ox, oy)."""

    def __init__(self, ox: float, oy: float):
        self.ox, self.oy = ox, oy

    def P(self, x: float, y: float, z: float = 0) -> tuple[float, float]:
        return round(self.ox + (x - y) * C, 2), round(self.oy + (x + y) * 0.5 - z, 2)

    def poly(self, points, fill: str, extra: str = "") -> str:
        pts = " ".join(f"{a},{b}" for a, b in (self.P(*p) for p in points))
        return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="1" stroke-linejoin="round" {extra}/>'

    def box(self, x, y, z, dx, dy, dz, color: str) -> str:
        a, b, t = x + dx, y + dy, z + dz
        return (
            self.poly([(x, b, z), (a, b, z), (a, b, t), (x, b, t)], color)
            + self.poly([(a, y, z), (a, b, z), (a, b, t), (a, y, t)], shade(color, -0.28))
            + self.poly([(x, y, t), (a, y, t), (a, b, t), (x, b, t)], shade(color, 0.16))
        )

    def island(self, half: float, color: str = "#5a4578", thick: float = 12) -> str:
        return self.box(-half, -half, -thick, half * 2, half * 2, thick, color)

    def wall_y(self, y0: float, body: str) -> str:
        """Flat drawing on the plane y = y0. Local coords: (x, -z)."""
        return (f'<g transform="matrix({C} 0.5 0 1 {self.ox - y0 * C:.2f} {self.oy + y0 * 0.5:.2f})">{body}</g>')

    def wall_x(self, x0: float, body: str) -> str:
        """Flat drawing on the plane x = x0. Local coords: (-y, -z)."""
        return (f'<g transform="matrix({C} -0.5 0 1 {self.ox + x0 * C:.2f} {self.oy + x0 * 0.5:.2f})">{body}</g>')

    def floor(self, z: float, body: str) -> str:
        """Flat drawing on the plane at height z. Local coords: (x, y)."""
        return f'<g transform="matrix({C} 0.5 {-C} 0.5 {self.ox} {self.oy - z})">{body}</g>'
