#!/usr/bin/env python3
"""Generate the routing-policy group icons: tapered ink on pale tinted glass.

Every mark is built from one brush model (a centreline plus a width profile),
so all five icons share the same stroke weight, taper and optical size.
Output in signal/routing-policy: source/*.svg (256 viewBox, 1024 px nominal), 1024/*.png, 144/*.png.
Run from anywhere: python3 signal/routing-policy/scripts/build.py
"""
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # signal/routing-policy

W = 12.5          # full brush width in viewBox units (about 1.6 px at 32 px)
THIN = 0.62       # secondary strokes (connections, railings) relative to W


# ---------------------------------------------------------------- geometry
def cubic(p0, p1, p2, p3, n=None):
    """Sample a cubic Bezier; n defaults to roughly one point per unit length."""
    if n is None:
        est = sum(math.dist(a, b) for a, b in ((p0, p1), (p1, p2), (p2, p3)))
        n = max(8, int(est * 1.2))
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return out


def chain(*segs):
    """Join cubic segments given as (p0, p1, p2, p3) tuples into one polyline."""
    pts = []
    for s in segs:
        part = cubic(*s)
        pts.extend(part if not pts else part[1:])
    return pts


def lengths(pts):
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    return acc


def cut(pts, t0, t1):
    """Sub-polyline between arc-length fractions t0 and t1."""
    acc = lengths(pts)
    total = acc[-1]
    a, b = t0 * total, t1 * total
    out = []
    for i, p in enumerate(pts):
        if a <= acc[i] <= b:
            out.append(p)
    return out


def normals(pts, closed=False):
    ns = []
    n = len(pts)
    for i in range(n):
        if closed:
            a, b = pts[i - 1], pts[(i + 1) % n]
        else:
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        ns.append((-dy / L, dx / L))
    return ns


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return math.sin(x * math.pi / 2)


def profile(start=0.2, end=0.2, rin=0.25, rout=0.3):
    """Width multiplier along a stroke: tapered entry, full belly, tapered exit."""
    def f(t):
        v = 1.0
        if t < rin:
            v = min(v, start + (1 - start) * ease(t / rin))
        if t > 1 - rout:
            v = min(v, end + (1 - end) * ease((1 - t) / rout))
        return v
    return f


def fmt(pts):
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"


def brush(pts, w=W, prof=None, cap=True):
    """Filled outline of a tapered brush stroke along an open polyline."""
    prof = prof or profile()
    acc = lengths(pts)
    total = acc[-1]
    ns = normals(pts)
    ws = [w * prof(s / total) / 2 for s in acc]
    left = [(p[0] + n[0] * r, p[1] + n[1] * r) for p, n, r in zip(pts, ns, ws)]
    right = [(p[0] - n[0] * r, p[1] - n[1] * r) for p, n, r in zip(pts, ns, ws)]
    out = left[:]
    if cap:
        out += arc(pts[-1], ns[-1], ws[-1], forward=True)
    out += right[::-1]
    if cap:
        out += arc(pts[0], ns[0], ws[0], forward=False)
    return fmt(out)


def arc(c, n, r, forward):
    """Round cap points; forward caps the end (left to right), else the start (right to left)."""
    if r < 0.05:
        return []
    a0 = math.atan2(n[1], n[0]) + (0 if forward else math.pi)
    steps = 8
    return [(c[0] + r * math.cos(a0 - math.pi * k / steps), c[1] + r * math.sin(a0 - math.pi * k / steps))
            for k in range(1, steps)]


def disc(cx, cy, r, n=60):
    return fmt([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


def ring(cx, cy, r, w=W, heavy=-2.4, var=0.32, rx=None, ry=None, rot=0.0):
    """Closed brush loop (evenodd): width swells toward angle `heavy` like a loaded brush."""
    rx = rx or r
    ry = ry or r
    n = 180
    outer, inner = [], []
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        nx, ny = math.cos(a) * ry, math.sin(a) * rx
        L = math.hypot(nx, ny)
        nx, ny = nx / L, ny / L
        half = w * (1 - var + var * (0.5 + 0.5 * math.cos(a - heavy))) / 2
        for lst, s in ((outer, 1), (inner, -1)):
            px, py = x + s * nx * half, y + s * ny * half
            lst.append((cx + px * cr - py * sr, cy + px * sr + py * cr))
    return fmt(outer) + fmt(inner[::-1])


def ellipse_arc(cx, cy, rx, ry, rot, a0, a1, n=None):
    n = n or max(16, int(abs(a1 - a0) * max(rx, ry) * 1.2))
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def arrowhead(tip, direction, length=30, half=15, notch=0.28, bend=0.12):
    """Brush barb: concave flanks swept back from the tip, with a shallow notch."""
    dx, dy = direction
    L = math.hypot(dx, dy)
    dx, dy = dx / L, dy / L
    nx, ny = -dy, dx
    tx, ty = tip
    bx, by = tx - dx * length, ty - dy * length
    l = (bx + nx * half, by + ny * half)
    r = (bx - nx * half, by - ny * half)
    k = (tx - dx * length * (1 - notch), ty - dy * length * (1 - notch))
    # Control points pull each flank toward the shaft so the edges read as brushed.
    cl = (tx - dx * length * 0.55 + nx * half * (0.5 - bend), ty - dy * length * 0.55 + ny * half * (0.5 - bend))
    cr_ = (tx - dx * length * 0.55 - nx * half * (0.5 - bend), ty - dy * length * 0.55 - ny * half * (0.5 - bend))
    return (f"M{tx:.2f} {ty:.2f}Q{cl[0]:.2f} {cl[1]:.2f} {l[0]:.2f} {l[1]:.2f}"
            f"Q{k[0]:.2f} {k[1]:.2f} {k[0]:.2f} {k[1]:.2f}"
            f"L{r[0]:.2f} {r[1]:.2f}Q{cr_[0]:.2f} {cr_[1]:.2f} {tx:.2f} {ty:.2f}Z")


def star_shape(cx, cy, R, p, sy=1.0, rot=0.0, n=240):
    """Four-point star as a generalised astroid; larger p gives thinner arms."""
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        x = R * math.copysign(abs(c) ** p, c)
        y = R * sy * math.copysign(abs(s) ** p, s)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def end_dir(pts):
    a, b = pts[-4], pts[-1]
    return (b[0] - a[0], b[1] - a[1])


def P(d, extra=""):
    return f'<path d="{d}"{extra}/>'


# ------------------------------------------------------------------ icons
def line(a, b, n=None):
    n = n or max(8, int(math.dist(a, b) * 1.2))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def star():
    """One hollow four-point star and one filled satellite."""
    rot = math.radians(-5)
    outer = star_shape(120, 136, 67, 3.0, 1.12, rot)
    inner = star_shape(120.5, 136.5, 52, 4.1, 1.12, rot)
    sat = star_shape(188, 70, 24, 2.7, 1.15, math.radians(6))
    return [P(fmt(outer) + fmt(inner[::-1]), ' fill-rule="evenodd"'), P(fmt(sat))]


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return dx / L, dy / L


def toward(c, r, ang):
    return (c[0] + r * math.cos(ang), c[1] + r * math.sin(ang))


def proxy_a():
    """Traffic enters a relay station from the left and leaves at a new angle with an arrow."""
    node, r = (112, 152), 26
    marks = [P(ring(*node, r - 5.5, w=11), ' fill-rule="evenodd"'), P(disc(*node, 7.5))]
    # Incoming leg stops short of the ring, so the break reads as a hand-off.
    inc = chain(((36, 166), (52, 163), (64, 160), (node[0] - r - 9, node[1] + 2)))
    marks.append(P(brush(inc, prof=profile(0.3, 1.0, 0.5, 0.01))))
    ang = math.radians(-36)
    start = toward(node, r + 9, ang)
    tip = (214, 78)
    end = (tip[0] - 24 * math.cos(ang), tip[1] - 24 * math.sin(ang))
    marks.append(P(brush(line(start, end), prof=profile(1.0, 1.0, 0.01, 0.01))))
    marks.append(P(arrowhead(tip, (math.cos(ang), math.sin(ang)), 38, 20)))
    return marks


def ponte_a():
    """Humpback bridge: a dominant arch, a deck that follows it, two short posts tying them, water below."""
    arch = ellipse_arc(128, 190, 58, 70, 0, math.pi, 2 * math.pi)
    deck = chain(((30, 178), (66, 140), (92, 100), (128, 98)),
                 ((128, 98), (164, 100), (190, 140), (226, 178)))

    def y_at(pts, x):
        return min(pts, key=lambda q: abs(q[0] - x))[1]

    marks = [
        P(brush(arch, w=W * 1.15, prof=profile(0.95, 0.95, 0.15, 0.15))),
        P(brush(deck, w=W * 0.85, prof=profile(0.3, 0.3, 0.25, 0.25))),
    ]
    for x in (88, 168):
        marks.append(P(brush(line((x, y_at(deck, x) + 5), (x, y_at(arch, x) - 5)), w=W * THIN,
                             prof=profile(0.9, 0.8, 0.1, 0.2))))
    marks.append(P(brush(chain(((62, 206), (92, 200), (124, 208), (156, 202))), w=W * 0.7,
                         prof=profile(0.2, 0.3, 0.35, 0.35))))
    marks.append(P(brush(chain(((112, 219), (138, 214), (164, 220), (192, 214))), w=W * 0.6,
                         prof=profile(0.25, 0.2, 0.35, 0.35))))
    return marks


def smart_a():
    """One input fans into three routes: the chosen one is heavy with an arrow, the others thin and fading."""
    split = (96, 146)
    marks = [P(brush(chain(((36, 150), (58, 149), (78, 148), split)), prof=profile(0.35, 1.0, 0.5, 0.01)))]
    chosen = chain((split, (128, 124), (154, 90), (186, 74)))
    marks.append(P(brush(chosen, prof=profile(1.0, 1.0, 0.01, 0.01), cap=False)))
    marks.append(P(arrowhead((210, 64), end_dir(chosen), 36, 19)))
    for end, c1, c2 in (((212, 160), (130, 146), (172, 152)), ((176, 216), (124, 166), (150, 200))):
        marks.append(P(brush(chain((split, c1, c2, end)), w=W * 0.6, prof=profile(1.0, 0.12, 0.01, 0.8))))
    return marks


def ai():
    """Feed-forward network: two input rings, three hidden nodes, one output ring."""
    inputs = [(62, 98), (62, 158)]
    hidden = [(128, 64), (128, 128), (128, 192)]
    out = (196, 128)
    r_in, r_hid, r_out = 14, 11.5, 18
    marks = []

    def link(a, ra, b, rb):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        s = (a[0] + ux * (ra + 2.5), a[1] + uy * (ra + 2.5))
        e = (b[0] - ux * (rb + 2.5), b[1] - uy * (rb + 2.5))
        return P(brush(line(s, e), w=W * 0.6, prof=profile(0.5, 0.5, 0.3, 0.3)))

    for a in inputs:
        for b in hidden:
            marks.append(link(a, r_in, b, r_hid))
    for a in hidden:
        marks.append(link(a, r_hid, out, r_out))
    for c in inputs:
        marks.append(P(ring(*c, r_in - 4.2, w=8.4), ' fill-rule="evenodd"'))
    for c in hidden:
        marks.append(P(disc(*c, r_hid)))
    marks.append(P(ring(*out, r_out - 5, w=10), ' fill-rule="evenodd"'))
    return marks


# ------------------------------------------------------------------- tile
TILE = dict(x=16, y=16, s=224)
RADIUS = 0.26 * TILE["s"]   # fitted to the macOS 26 icon outline used by flags/macos (Icon Composer export)


def squircle(x, y, w, h, r):
    """Continuous-curvature rounded rectangle (the iOS / macOS icon corner)."""
    R, B = x + w, y + h
    k = [1.52866483, 1.08849299, 0.86840701, 0.66993427, 0.06549600, 0.02221952,
         0.63149399, 0.07491100, 0.37282392, 0.16905899]
    a, b, c, d, e, f, g, h_, i, j = [v * r for v in k]
    s = []
    s.append(f"M{x + a:.3f} {y:.3f}H{R - a:.3f}")
    s.append(f"C{R - b:.3f} {y:.3f} {R - c:.3f} {y + f:.3f} {R - d:.3f} {y + e:.3f}")
    s.append(f"L{R - g:.3f} {y + h_:.3f}")
    s.append(f"C{R - i:.3f} {y + j:.3f} {R - j:.3f} {y + i:.3f} {R - h_:.3f} {y + g:.3f}")
    s.append(f"L{R - e:.3f} {y + d:.3f}")
    s.append(f"C{R - f:.3f} {y + c:.3f} {R:.3f} {y + b:.3f} {R:.3f} {y + a:.3f}")
    s.append(f"V{B - a:.3f}")
    s.append(f"C{R:.3f} {B - b:.3f} {R - f:.3f} {B - c:.3f} {R - e:.3f} {B - d:.3f}")
    s.append(f"L{R - h_:.3f} {B - g:.3f}")
    s.append(f"C{R - j:.3f} {B - i:.3f} {R - i:.3f} {B - j:.3f} {R - g:.3f} {B - h_:.3f}")
    s.append(f"L{R - d:.3f} {B - e:.3f}")
    s.append(f"C{R - c:.3f} {B - f:.3f} {R - b:.3f} {B:.3f} {R - a:.3f} {B:.3f}")
    s.append(f"H{x + a:.3f}")
    s.append(f"C{x + b:.3f} {B:.3f} {x + c:.3f} {B - f:.3f} {x + d:.3f} {B - e:.3f}")
    s.append(f"L{x + g:.3f} {B - h_:.3f}")
    s.append(f"C{x + i:.3f} {B - j:.3f} {x + j:.3f} {B - i:.3f} {x + h_:.3f} {B - g:.3f}")
    s.append(f"L{x + e:.3f} {B - d:.3f}")
    s.append(f"C{x + f:.3f} {B - c:.3f} {x:.3f} {B - b:.3f} {x:.3f} {B - a:.3f}")
    s.append(f"V{y + a:.3f}")
    s.append(f"C{x:.3f} {y + b:.3f} {x + f:.3f} {y + c:.3f} {x + e:.3f} {y + d:.3f}")
    s.append(f"L{x + h_:.3f} {y + g:.3f}")
    s.append(f"C{x + j:.3f} {y + i:.3f} {x + i:.3f} {y + j:.3f} {x + g:.3f} {y + h_:.3f}")
    s.append(f"L{x + d:.3f} {y + e:.3f}")
    s.append(f"C{x + c:.3f} {y + f:.3f} {x + b:.3f} {y:.3f} {x + a:.3f} {y:.3f}Z")
    return "".join(s)


# One tint per group: (top of glass, bottom of glass, rim, ink).
TINTS = {
    "ai":    ("#fbf9ff", "#e3daf3", "#9d8fbc", "#21192d"),
    "ponte": ("#fffaf7", "#f0ddd5", "#b89590", "#271d25"),
    "proxy": ("#f9fcfd", "#d6e8ee", "#87abb6", "#141c24"),
    "smart": ("#fafdf8", "#d8eadf", "#8aa89d", "#17211f"),
    "star":  ("#fffcf7", "#f4e3cb", "#b89a7c", "#261d20"),
}
TITLES = {"ai": "AI", "ponte": "Ponte", "proxy": "Proxy", "smart": "Smart", "star": "Star"}
# Output name -> (description, drawing). The name picks the tint and title.
ICONS = {
    "proxy": ("Brush-ink traffic entering a relay station and leaving at a new angle with an arrow.", proxy_a),
    "star": ("One hollow brush-ink four-point star with a filled satellite.", star),
    "smart": ("One brush-ink input fanning into three routes; the chosen one carries an arrow.", smart_a),
    "ponte": ("A humpback bridge in brush ink: a dominant arch, a deck following it, two posts, water below.", ponte_a),
    "ai": ("A feed-forward neural network in brush ink: two input rings, three hidden nodes and one output ring.", ai),
}


def svg(slug):
    group = slug
    desc, draw = ICONS[slug]
    top, bottom, rim, ink = TINTS[group]
    t = TILE
    pane = squircle(t["x"], t["y"], t["s"], t["s"], RADIUS)
    marks = "\n  ".join(draw())
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1024" height="1024" viewBox="0 0 256 256" role="img" aria-labelledby="title description">
<title id="title">{TITLES[group]}</title>
<desc id="description">{desc}</desc>
<!-- Generated by build.py. Edit the generator, not this file. -->
<defs>
<path id="pane" d="{pane}"/>
<clipPath id="cut"><use xlink:href="#pane"/></clipPath>
<linearGradient id="glass" x1="0" y1="0" x2="0.22" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="0.45" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<radialGradient id="sheen" cx="0.5" cy="0" r="0.62" gradientTransform="translate(0.5 0) scale(1.45 1) translate(-0.5 0)"><stop offset="0" stop-color="#fff" stop-opacity="0.85"/><stop offset="0.55" stop-color="#fff" stop-opacity="0.25"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="lip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.95"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.35"/><stop offset="1" stop-color="#fff" stop-opacity="0.6"/></linearGradient>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="2.6"/></filter>
</defs>
<g id="contact-shadow" transform="translate(0 2.2)" filter="url(#shadow)" opacity=".2"><use xlink:href="#pane" fill="#263544"/></g>
<g id="glass-pane">
<use xlink:href="#pane" fill="url(#glass)"/>
<g clip-path="url(#cut)">
<use xlink:href="#pane" fill="url(#sheen)"/>
<!-- Thin even rim: a tinted edge with a white inner lip. Strokes are clipped to the pane, so half the width shows. -->
<use xlink:href="#pane" fill="none" stroke="{rim}" stroke-opacity=".55" stroke-width="2.2"/>
<path d="{squircle(t["x"] + 1.6, t["y"] + 1.6, t["s"] - 3.2, t["s"] - 3.2, RADIUS - 1.6)}" fill="none" stroke="url(#lip)" stroke-width="1"/>
</g>
</g>
<g id="ink" fill="{ink}">
  {marks}
</g>
</svg>
'''


def main():
    for d in ("source", "1024", "144"):
        (HERE / d).mkdir(exist_ok=True)
    for slug in ICONS:
        src = HERE / "source" / f"{slug}.svg"
        src.write_text(svg(slug))
        for size in (1024, 144):
            subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o",
                            str(HERE / str(size) / f"{slug}.png"), str(src)], check=True)
        print(slug)


if __name__ == "__main__":
    main()
