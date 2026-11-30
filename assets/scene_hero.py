"""Hero image: a night-shift security room."""

from iso import AMBER, C, CREAM, INK, MINT, PINK, RED, Iso, anim, move, shade, svg

W, H = 960, 432
_iso = Iso(705, 272)
P, poly, box = _iso.P, _iso.poly, _iso.box
on_wall_x, on_wall_y, on_floor = _iso.wall_x, _iso.wall_y, _iso.floor


def room():
    s = box(-138, -138, -16, 268, 268, 16, "#4a3560")
    # floor boards
    s += on_floor(0.2, "".join(
        f'<line x1="-130" y1="{y}" x2="130" y2="{y}" stroke="#2c1f3d" stroke-width="1"/>' for y in range(-104, 130, 26)))
    s += box(-138, -138, 0, 268, 8, 120, "#33274a")
    s += box(-138, -130, 0, 8, 260, 120, "#3d2f56")
    # rug
    s += on_floor(0.5, f'<ellipse cx="25" cy="-35" rx="78" ry="55" fill="#8c3f6e"/>'
                       f'<ellipse cx="25" cy="-35" rx="62" ry="42" fill="none" stroke="{PINK}" stroke-width="3" stroke-dasharray="9 7">'
                       f'{anim("stroke-dashoffset", "0;-64", 9)}</ellipse>')
    return s


def window():
    stars = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CREAM}">{anim("opacity", "1;0.15;1", d)}</circle>'
        for x, y, r, d in [(-104, -88, 1.4, 2.1), (-88, -66, 1, 3.3), (-70, -92, 1.7, 2.7), (-58, -58, 1.1, 1.9), (-96, -52, 1, 4.1)])
    shooting = (f'<line x1="0" y1="0" x2="14" y2="-6" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round" opacity="0">'
                f'{move("-40,-104; -40,-104; -130,-62", 7, "keyTimes=\'0;0.82;1\'")}'
                f'{anim("opacity", "0;0;1;0", 7, "keyTimes=\'0;0.82;0.9;1\'")}</line>')
    body = (f'<clipPath id="sky"><rect x="-114" y="-104" width="68" height="62" rx="3"/></clipPath>'
            f'<rect x="-118" y="-108" width="76" height="70" rx="5" fill="#8d7aa8" stroke="{INK}"/>'
            f'<rect x="-114" y="-104" width="68" height="62" rx="3" fill="#171d45"/>'
            f'<g clip-path="url(#sky)">{stars}{shooting}'
            f'<circle cx="-64" cy="-86" r="9" fill="#ffe9a8"/><circle cx="-60" cy="-89" r="8" fill="#171d45"/>'
            f'<path d="M-114,-42 v-16 h12 v-9 h10 v14 h9 v-20 h13 v17 h11 v-8 h13 v22 z" fill="#0c0f28"/>'
            + "".join(f'<rect x="{x}" y="{y}" width="3" height="3" fill="{AMBER}">{anim("opacity", "1;1;0;1", d)}</rect>'
                      for x, y, d in [(-109, -52, 5), (-97, -60, 8), (-79, -65, 6.5), (-59, -55, 4.5)])
            + '</g><path d="M-80,-104 v62 M-114,-73 h68" stroke="#8d7aa8" stroke-width="3"/>')
    return on_wall_y(-130, body)


def left_wall():
    # checklist that ticks itself, a clock, a shelf
    rows = ""
    for i in range(4):
        start = 0.12 + i * 0.18
        y = -86 + i * 12
        rows += (f'<rect x="54" y="{y}" width="7" height="7" rx="1" fill="none" stroke="{INK}" stroke-width="1.2"/>'
                 f'<path d="M55,{y + 3} l3,3 l6,-8" fill="none" stroke="#0f9f6e" stroke-width="2.4" stroke-linecap="round" opacity="0">'
                 f'{anim("opacity", "0;0;1;1;0", 9, f"keyTimes=\'0;{start:.2f};{start + 0.04:.2f};0.95;1\'")}</path>'
                 f'<rect x="68" y="{y + 2}" width="{30 - (i % 2) * 8}" height="3" rx="1.5" fill="#9b8ba8"/>')
    poster = (f'<rect x="46" y="-108" width="62" height="72" rx="3" fill="{CREAM}" stroke="{INK}"/>'
              f'<text x="77" y="-94" text-anchor="middle" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700" fill="{INK}">OWASP</text>'
              f'{rows}')
    hand = lambda length, width, dur: (
        f'<line x1="-6" y1="-88" x2="-6" y2="{-88 - length}" stroke="{INK}" stroke-width="{width}" stroke-linecap="round">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 -6 -88" to="360 -6 -88" dur="{dur}s" repeatCount="indefinite"/></line>')
    clock = f'<circle cx="-6" cy="-88" r="15" fill="{CREAM}" stroke="{PINK}" stroke-width="3"/>{hand(11, 1.5, 6)}{hand(7, 2.5, 72)}'
    return on_wall_x(-130, poster + clock)


def plant():
    s = box(96, -122, 0, 22, 22, 24, "#c9755b")
    cx, cy = P(107, -111, 26)
    for angle, length, dur in [(-52, 30, 3.4), (-22, 40, 4.1), (8, 46, 3.1), (36, 34, 4.6), (60, 26, 3.8)]:
        s += (f'<g transform="translate({cx} {cy})"><g>'
              f'<animateTransform attributeName="transform" type="rotate" values="{angle - 5};{angle + 5};{angle - 5}" dur="{dur}s" repeatCount="indefinite"/>'
              f'<path d="M0,0 Q-10,{-length * 0.6} 0,{-length} Q10,{-length * 0.6} 0,0" fill="#3fae85" stroke="{INK}"/>'
              f'<path d="M0,0 L0,{-length * 0.8}" stroke="#1d6b52" stroke-width="1"/></g></g>')
    return s


def code_lines(x, z, widths, dur):
    """Lines of code that type themselves, on a screen plane."""
    colors = [MINT, PINK, CREAM, AMBER]
    out = ""
    n = len(widths)
    for i, (indent, width) in enumerate(widths):
        a, b = 0.05 + i * 0.8 / n, 0.05 + (i + 1) * 0.8 / n
        out += (f'<rect x="{x + indent}" y="{z + i * 5}" width="0" height="2.4" rx="1.2" fill="{colors[i % 4]}">'
                f'{anim("width", f"0;0;{width};{width};0", dur, f"keyTimes=\'0;{a:.3f};{b:.3f};0.95;1\'")}</rect>')
    return out


def desk():
    s = ""
    for lx, ly in [(-24, -122), (-24, -86), (86, -122), (86, -86)]:
        s += box(lx, ly, 0, 5, 5, 36, "#6b4a52")
    s += box(-28, -126, 36, 124, 50, 6, "#b97a68")
    # main monitor
    s += box(24, -114, 42, 14, 8, 8, "#2a2438")
    s += box(2, -116, 50, 60, 5, 40, "#2a2438")
    s += on_wall_y(-111, '<rect x="5" y="-87" width="54" height="34" fill="#120f1f"/>'
                   + code_lines(9, -83, [(0, 28), (5, 36), (10, 22), (10, 30), (5, 18), (0, 12)], 6))
    # side monitor: live signal
    s += box(74, -104, 42, 8, 6, 8, "#2a2438")
    s += box(66, -108, 49, 28, 4, 30, "#2a2438")
    s += on_wall_y(-104, '<rect x="68" y="-77" width="24" height="26" fill="#120f1f"/>' + "".join(
        f'<rect x="{70 + i * 4.4}" y="-60" width="3" height="7" fill="{MINT}">'
        f'{anim("height", v, d)}{anim("y", ";".join(str(-53 - int(h)) for h in v.split(";")), d)}</rect>'
        for i, (v, d) in enumerate([("6;18;9;6", 1.7), ("14;5;20;14", 2.3), ("9;22;7;9", 1.9), ("18;8;13;18", 2.9), ("5;15;19;5", 2.1)])))
    # keyboard
    s += box(12, -94, 42, 40, 13, 2.5, "#e9dce8")
    # lamp
    s += box(-16, -112, 42, 14, 14, 3, "#3b3150")
    a, b, c = P(-9, -105, 45), P(-18, -112, 72), P(-2, -100, 82)
    s += f'<path d="M{a[0]},{a[1]} L{b[0]},{b[1]} L{c[0]},{c[1]}" fill="none" stroke="#3b3150" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    s += (f'<path d="M{c[0] - 3},{c[1] - 7} l20,9 l-5,10 l-20,-9 z" fill="{AMBER}" stroke="{INK}"/>'
          f'<polygon points="{c[0] - 8},{c[1] + 3} {c[0] + 12},{c[1] + 12} {P(26, -90, 43)[0]},{P(26, -90, 43)[1]} {P(-18, -82, 43)[0]},{P(-18, -82, 43)[1]}" fill="{AMBER}" opacity="0.14">'
          f'{anim("opacity", "0.14;0.2;0.14;0.12;0.14", 3.7)}</polygon>')
    # mug with steam
    s += box(66, -90, 42, 11, 11, 13, CREAM)
    mx, my = P(71.5, -84.5, 58)
    for i, dx in enumerate([-4, 2, 6]):
        s += (f'<path d="M{mx + dx},{my} q-6,-7 0,-14 q6,-7 0,-14" fill="none" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" opacity="0">'
              f'{move("0,6; 0,-14", 2.4, f"begin=\'-{i * 0.8}s\'")}{anim("opacity", "0;0.75;0", 2.4, f"begin=\'-{i * 0.8}s\'")}</path>')
    return s


def person():
    s = box(20, -58, 0, 30, 6, 4, "#2a2438") + box(32, -52, 0, 6, 6, 18, "#2a2438")
    s += box(18, -66, 18, 34, 30, 6, "#5b4a7d")
    hx, hy = P(33, -56, 24)
    kl, kr = P(20, -86, 46), P(44, -86, 46)
    arms = ""
    for sx, target, dur in [(-14, kl, 0.42), (14, kr, 0.51)]:
        path = f"M{hx + sx},{hy - 28} Q{hx + sx * 1.9},{hy - 8} {target[0]},{target[1]}"
        arms += (f'<g>{move("0,0; 0,-2.5; 0,0", dur)}'
                 f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
                 f'<path d="{path}" fill="none" stroke="#d9559b" stroke-width="9" stroke-linecap="round"/></g>')
    torso = (f'<path d="M{hx - 17},{hy} Q{hx - 20},{hy - 36} {hx},{hy - 38} Q{hx + 20},{hy - 36} {hx + 17},{hy} Z" fill="{PINK}" stroke="{INK}"/>'
             f'<path d="M{hx - 10},{hy - 35} Q{hx},{hy - 18} {hx + 10},{hy - 35}" fill="#d9559b" stroke="{INK}"/>')
    y = hy - 50
    head = (f'<g>{move("0,0; 0,2.2; 0,0", 0.9)}'
            f'<circle cx="{hx}" cy="{y}" r="16" fill="#2b1a24" stroke="{INK}"/>'
            f'<circle cx="{hx + 5}" cy="{y - 17}" r="8" fill="#2b1a24" stroke="{INK}"/>'
            f'<path d="M{hx - 9},{y - 8} q8,-7 17,-1" fill="none" stroke="#5c3a4c" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{hx - 17},{y} C{hx - 19},{y - 25} {hx + 19},{y - 25} {hx + 17},{y}" fill="none" stroke="{MINT}" stroke-width="4"/>'
            f'<rect x="{hx - 22}" y="{y - 5}" width="8" height="14" rx="4" fill="{MINT}" stroke="{INK}"/>'
            f'<rect x="{hx + 14}" y="{y - 5}" width="8" height="14" rx="4" fill="{MINT}" stroke="{INK}"/></g>')
    notes = "".join(
        f'<g opacity="0">{move(f"{hx + 22},{y - 4}; {hx + 36},{y - 22}; {hx + 28},{y - 40}", 3.2, f"begin=\'-{i * 1.6}s\'")}'
        f'{anim("opacity", "0;1;0", 3.2, f"begin=\'-{i * 1.6}s\'")}'
        f'<text font-size="14" fill="{MINT}">&#9834;</text></g>' for i in range(2))
    chair_back = box(22, -38, 22, 24, 4, 20, "#5b4a7d")
    return s + arms + torso + head + chair_back + notes


def cat(x, y):
    zzz = "".join(
        f'<g opacity="0">{move(f"{x - 16},{y - 22}; {x - 30},{y - 56}", 3, f"begin=\'-{i}s\'")}{anim("opacity", "0;1;0", 3, f"begin=\'-{i}s\'")}'
        f'<text font-family="system-ui,sans-serif" font-size="{10 + i * 2}" font-weight="700" fill="{CREAM}">z</text></g>' for i in range(3))
    tail = (f'<path fill="none" stroke="#f0a25c" stroke-width="6" stroke-linecap="round">'
            f'{anim("d", f"M{x + 17},{y - 4} q18,4 16,-12;M{x + 17},{y - 4} q22,10 28,-3;M{x + 17},{y - 4} q18,4 16,-12", 2.2)}</path>')
    body = (f'<g transform="translate({x} {y})"><g>'
            f'<animateTransform attributeName="transform" type="scale" values="1 1;1.03 1.09;1 1" dur="2.6s" repeatCount="indefinite"/>'
            f'<ellipse cx="3" cy="-8" rx="21" ry="12" fill="#f0a25c" stroke="{INK}"/>'
            f'<path d="M4,-19 q4,6 2,10 M12,-17 q3,5 1,9" fill="none" stroke="#c4713a" stroke-width="2.4" stroke-linecap="round"/></g>'
            f'<path d="M-25,-12 l2,-13 l8,8 z M-12,-18 l8,-8 l1,13 z" fill="#f0a25c" stroke="{INK}"/>'
            f'<circle cx="-14" cy="-8" r="11" fill="#f0a25c" stroke="{INK}"/>'
            f'<path d="M-21,-9 q3,3 6,0 M-12,-9 q3,3 6,0" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/></g>')
    return tail + body + zzz


def pipeline():
    """Requests ride a conveyor into the server; the scanner knocks bad ones off."""
    s = box(-80, 60, 0, 206, 30, 5, "#241b36")
    s += on_floor(5.4, f'<line x1="-76" y1="75" x2="122" y2="75" stroke="#6d5a8f" stroke-width="4" stroke-dasharray="6 10">'
                       f'{anim("stroke-dashoffset", "0;32", 1)}</line>')
    gate_x, start, end, T = 24, 116, -78, 6.0
    hit = (start - (gate_x + 12)) / (start - end)
    s += box(gate_x - 4, 52, 0, 8, 7, 52, "#8d7aa8")

    def offset(x_to, lift=0, side=0):
        dx = x_to - start
        return f"{(dx - side) * C:.1f},{(dx + side) * 0.5 - lift:.1f}"

    for begin, bad in [(0.0, False), (1.5, True), (3.0, False), (4.5, False)]:
        cube = box(start - 7, 68, 5, 14, 14, 14, RED if bad else MINT)
        if bad:
            values = f"{offset(start)}; {offset(gate_x + 12)}; {offset(gate_x + 36, 46, 34)}; {offset(gate_x + 52, -6, 66)}; {offset(gate_x + 52, -6, 66)}"
            times = f"0;{hit:.3f};{hit + 0.11:.3f};{hit + 0.22:.3f};1"
            fade = anim("opacity", "0;1;1;0;0", T, f"keyTimes='0;0.05;{hit + 0.16:.3f};{hit + 0.24:.3f};1' begin='{begin - T}s'")
        else:
            values = f"{offset(start)}; {offset(end)}"
            times = "0;1"
            fade = anim("opacity", "0;1;1;0", T, f"keyTimes='0;0.05;0.93;1' begin='{begin - T}s'")
        s += f'<g opacity="0">{move(values, T, f"keyTimes=\'{times}\' begin=\'{begin - T}s\'")}{fade}{cube}</g>'

    flash_at = ((1.5 + hit * T) % T) / T
    flash = f"keyTimes='0;{flash_at - 0.01:.3f};{flash_at:.3f};{flash_at + 0.13:.3f};1'"
    s += box(gate_x - 4, 91, 0, 8, 7, 52, "#8d7aa8")
    s += box(gate_x - 5, 52, 52, 10, 46, 9, "#8d7aa8")
    s += on_wall_x(gate_x, f'<rect x="-91" y="-50" width="32" height="3" fill="{MINT}" opacity="0.9">'
                           f'{anim("y", "-50;-8;-50", 1.1)}{anim("fill", f"{MINT};{MINT};{RED};{MINT};{MINT}", T, flash)}</rect>'
                           f'<rect x="-91" y="-52" width="32" height="46" fill="{RED}" opacity="0">{anim("opacity", "0;0;0.4;0;0", T, flash)}</rect>')
    lx, ly = P(gate_x, 75, 68)
    s += f'<circle cx="{lx}" cy="{ly}" r="4.5" fill="{MINT}" stroke="{INK}">{anim("fill", f"{MINT};{MINT};{RED};{MINT};{MINT}", T, flash)}</circle>'
    bx, by = P(gate_x + 10, 75, 82)
    s += (f'<text x="{bx}" y="{by}" text-anchor="middle" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="700" fill="{RED}" opacity="0">BLOCKED'
          f'{anim("opacity", "0;0;1;0;0", T, flash)}</text>')
    return s


def server():
    s = box(-122, 48, 0, 40, 54, 96, "#2d2545")
    face = ""
    for row in range(6):
        v = -88 + row * 14
        face += f'<rect x="-98" y="{v}" width="46" height="9" rx="1.5" fill="#171127"/>'
        for i in range(3):
            dur = 0.6 + ((row * 7 + i * 3) % 9) * 0.23
            color = [MINT, AMBER, PINK][(row + i) % 3]
            face += f'<circle cx="{-92 + i * 7}" cy="{v + 4.5}" r="2" fill="{color}">{anim("opacity", "1;0.15;1", round(dur, 2))}</circle>'
        face += f'<path d="M-68,{v + 3} h12 M-68,{v + 6} h12" stroke="#4b3d6e" stroke-width="1"/>'
    return s + on_wall_x(-82, face)


def drone():
    x, y = 508, 70
    rotor = lambda dx: (f'<line x1="{dx}" y1="0" x2="{dx}" y2="-6" stroke="{CREAM}" stroke-width="2"/>'
                        f'<ellipse cx="{dx}" cy="-7" rx="13" ry="2.6" fill="{CREAM}" opacity="0.85">{anim("rx", "13;3;13", 0.16)}</ellipse>')
    packet = (f'<line x1="0" y1="9" x2="0" y2="22" stroke="#8d7aa8" stroke-width="1.5"/>'
              f'<rect x="-10" y="22" width="20" height="13" rx="2" fill="{CREAM}" stroke="{INK}"/>'
              f'<path d="M-10,23 L0,30 L10,23" fill="none" stroke="{INK}"/>')
    return (f'<g>{move("0,0; 46,-14; 14,26; -22,8; 0,0", 12)}<g>{move("0,0; 0,-9; 0,0", 3)}<g transform="translate({x} {y})">'
            f'<g><animateTransform attributeName="transform" type="rotate" values="-7 0 8;7 0 8;-7 0 8" dur="2.2s" repeatCount="indefinite"/>{packet}</g>'
            f'<path d="M-24,0 H24" stroke="#8d7aa8" stroke-width="3"/>{rotor(-24)}{rotor(24)}'
            f'<rect x="-13" y="-6" width="26" height="15" rx="7" fill="{PINK}" stroke="{INK}"/>'
            f'<circle cy="2" r="4" fill="#120f1f"/><circle cy="2" r="1.6" fill="{MINT}">{anim("opacity", "1;1;0;1", 2)}</circle></g></g></g>')


def title():
    mono = 'font-family="ui-monospace,SFMono-Regular,Consolas,monospace"'
    sans = 'font-family="system-ui,-apple-system,Segoe UI,sans-serif"'
    phrases = ["learning application security", "testing apps with Burp Suite", "writing safer code"]
    T = len(phrases) * 4
    typed = ""
    for i, text in enumerate(phrases):
        a = i / len(phrases)
        width = len(text) * 9.7 + 4
        times = [0, a, a + 0.14, a + 0.29, a + 0.32, 1]
        values = [0, 0, width, width, 0, 0]
        if i == 0:
            times, values = times[1:], values[1:]
        keys = ";".join(f"{t:.4f}" for t in times)
        vals = ";".join(f"{v:.0f}" for v in values)
        typed += (f'<clipPath id="type{i}"><rect x="76" y="262" height="26" width="0">{anim("width", vals, T, f"keyTimes=\'{keys}\'")}</rect></clipPath>'
                  f'<text x="76" y="280" {mono} font-size="16" fill="{CREAM}" textLength="{width - 4:.0f}" clip-path="url(#type{i})">{text}</text>')
    return (f'<text x="56" y="128" {sans} font-size="17" fill="#b8a9c9">hi, I\'m</text>'
            f'<text x="54" y="178" {sans} font-size="42" font-weight="800" fill="{CREAM}">Nguyễn Thị</text>'
            f'<text x="54" y="226" {sans} font-size="42" font-weight="800" fill="{PINK}">Phương Nhung</text>'
            f'<text x="56" y="280" {mono} font-size="16" fill="{MINT}">&gt;</text>{typed}'
            f'<text x="56" y="322" {mono} font-size="13" fill="#8a7a9e">@pon0212 · IT student</text>')


def build() -> str:
    scene = (room() + window() + left_wall() + plant() + desk() + person() + cat(*P(-62, -30, 0))
             + pipeline() + server() + drone())
    return svg(W, H, "Nguyễn Thị Phương Nhung, IT student learning application security", title() + scene)
