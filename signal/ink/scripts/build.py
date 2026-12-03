"""The 14 ink-style extension drawings for signal/ink.

Writes signal/ink/source/*.svg, signal/ink/manifest.json and UI-Handdrawn-Ink.json at the repository root. Every drawing is authored in a 256 viewBox
on the same paper tile and drop shadow as the repository version. Solid masses are
built with brush(), which turns a centre-line curve into a filled, tapered outline.
"""
from pathlib import Path
import json
import math

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent.parent
INK = '#000000'
PAPER = '#FBFBFB'
LINE = 3.2  # default hollow outline width


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def p(d, fill='none', w=LINE, stroke=INK, **extra):
    attrs = ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in extra.items())
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{attrs}/>')


def dot(x, y, r=2.4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>'


def spark(x, y, a=19, b=30, solid=False, angle=0, w=3.0, fill=None, k=None, stroke=INK):
    """Four-point starburst with pinched waist; a = half width, b = half height, k = waist fullness."""
    # Solid stars get a fuller waist so they read as a mass; small ones stay pointed.
    k = k or (min(max(b / 16, 0.8), 2.4) if solid else 1.0)
    d = (f'M{x} {y-b} C{f(x+1*k)} {f(y-7*k)} {f(x+5*k)} {f(y-1*k)} {x+a} {y} '
         f'C{f(x+5*k)} {f(y+1*k)} {f(x+1*k)} {f(y+7*k)} {x} {y+b} '
         f'C{f(x-1*k)} {f(y+7*k)} {f(x-6*k)} {f(y+1*k)} {x-a} {y} '
         f'C{f(x-6*k)} {f(y-1*k)} {f(x-1*k)} {f(y-8*k)} {x} {y-b} Z')
    fill = fill or (INK if solid else 'none')
    return p(d, fill, w, stroke=stroke, transform=f'rotate({angle} {x} {y})')


def _cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])


def arc(cx, cy, r, a0, a1):
    """Cubic chain approximating a circular arc from angle a0 to a1 (degrees, SVG orientation)."""
    steps = max(1, math.ceil(abs(a1 - a0) / 90))
    da = math.radians(a1 - a0) / steps
    h = 4 / 3 * math.tan(da / 4)
    pts = []
    for i in range(steps):
        t0 = math.radians(a0) + i * da
        t1 = t0 + da
        p0 = (cx + r*math.cos(t0), cy + r*math.sin(t0))
        p3 = (cx + r*math.cos(t1), cy + r*math.sin(t1))
        p1 = (p0[0] - h*r*math.sin(t0), p0[1] + h*r*math.cos(t0))
        p2 = (p3[0] + h*r*math.sin(t1), p3[1] - h*r*math.cos(t1))
        pts += ([p0] if i == 0 else []) + [p1, p2, p3]
    return pts


def brush(pts, widths, n=56, fill=INK, ring_scale=None):
    """Filled tapered stroke along a cubic Bezier (4 points) or a chain (3k+1 points).

    widths: (start, middle, end) full widths; the profile swells as a sine.
    """
    if ring_scale:  # squash a circular arc into a tilted ellipse: (sx, sy, degrees) about its centre
        sx, sy, deg = ring_scale
        cx, cy = 124, 132
        c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        pts = [(cx + ((x-cx)*sx)*c - ((y-cy)*sy)*sn, cy + ((x-cx)*sx)*sn + ((y-cy)*sy)*c) for x, y in pts]
    segs = [pts[i:i+4] for i in range(0, len(pts) - 1, 3)]
    samples = []
    for si, s in enumerate(segs):
        for k in range(n + 1):
            if si and k == 0:
                continue
            samples.append(_cubic(*s, k / n))
    m = len(samples) - 1
    w0, wm, w1 = widths
    left, right = [], []
    for i, (x, y) in enumerate(samples):
        t = i / m
        a, b = samples[max(i-1, 0)], samples[min(i+1, m)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy/ln, dx/ln
        base = w0 + (w1 - w0) * t
        hw = (base + (wm - (w0 + w1) / 2) * math.sin(math.pi * t)) / 2
        left.append((x + nx*hw, y + ny*hw))
        right.append((x - nx*hw, y - ny*hw))
    ring = left + right[::-1]
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in ring) + ' Z'
    caps = ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(w/2)}" fill="{fill}"/>'
                   for (x, y), w in ((samples[0], w0), (samples[-1], w1)) if w >= 2)
    return p(d, fill, 1.0, stroke=fill) + caps


def head(x, y, angle, length=40, width=40, notch=10):
    """Solid arrowhead with its tip at (x, y), pointing towards angle (degrees, 0 = right)."""
    L, W = length, width / 2
    d = (f'M{L} 0 C{L*.62} {-W*.25} {L*.25} {-W*.7} 0 {-W} '
         f'C{notch*.6} {-W*.45} {notch} {-W*.15} {notch} 0 '
         f'C{notch} {W*.15} {notch*.6} {W*.45} 0 {W} '
         f'C{L*.25} {W*.7} {L*.62} {W*.25} {L} 0 Z')
    return p(d, INK, 1.2, transform=f'translate({x} {y}) rotate({angle}) translate({-L} 0)')


def tick(x, y, dx, dy, w=(1.5, 4.6, 1.5)):
    """Short tapered ray."""
    return brush([(x, y), (x+dx/3, y+dy/3), (x+2*dx/3, y+2*dy/3), (x+dx, y+dy)], w, n=12)


art = {}


def add(slug, fit, shape):
    """fit = (scale, dx, dy) applied around the tile centre for optical size and centring."""
    art[slug] = (fit, shape)


# Smart: one large solid starburst carries the mass; hollow and small solid stars alternate.
add('smart', (1.037, -4.4, 0.1),
    spark(112, 136, 52, 76, True, -10, w=2, k=2.2)
    + spark(181, 78, 22, 34, False, 8, w=3.4, k=1.3)
    + spark(186, 178, 11, 17, True, 6, w=2, k=1.2))

# Auto: two swelling brush arcs chase each other around a solid star.
add('auto', (1.065, -3.8, -5.2),
    brush([(62, 112), (70, 70), (128, 46), (176, 72)], (2, 11, 4))
    + head(198, 98, 55, 36, 36, 9)
    + brush([(194, 140), (186, 182), (128, 206), (80, 180)], (2, 11, 4))
    + head(58, 152, 235, 36, 36, 9)
    + spark(128, 126, 22, 34, True, 10, w=2)
    + spark(196, 194, 8, 13, False, 0, w=2.6))

# Direct: one bold rising arrow; the shaft swells so it survives at small sizes.
add('direct', (1.069, 0.3, -11.4),
    brush([(52, 190), (90, 160), (130, 128), (168, 98)], (2.5, 12, 8))
    + head(204, 66, -40, 58, 56, 14)
    + brush([(70, 210), (90, 198), (106, 186), (118, 176)], (1.5, 4.5, 1.5), n=16)
    + spark(76, 92, 16, 26, False, -12, w=3.2)
    + spark(176, 176, 8, 13, True, 8, w=2))

# Proxy: the path enters a hollow gateway ring and leaves it on the other side.
add('proxy', (1.022, -4.9, 9.9),
    p('M128 82C155 81 172 100 172 124C172 150 153 168 128 168C101 168 84 149 84 124C84 99 102 82 128 82Z', w=5)
    + brush([(44, 182), (62, 168), (78, 158), (92, 150)], (2, 9, 7))
    + brush([(164, 100), (178, 90), (190, 82), (198, 77)], (7, 9, 6))
    + head(222, 62, -32, 40, 40, 10)
    + spark(128, 125, 16, 25, True, 0, w=2)
    + spark(66, 72, 11, 18, False, -8, w=3))

# Fallback: the main route stops short; a heavy detour swings down and round to the target.
add('fallback', (1.154, -8.1, -25.2),
    brush([(56, 92), (176, 86), (178, 136), (122, 138), (66, 140), (72, 190), (176, 186)], (3, 12, 7))
    + head(214, 182, -6, 44, 44, 11)
    + spark(190, 112, 13, 21, False, 10, w=3.2))

# Balance: solid pans and a tapered beam give the scale real weight.
add('balance', (0.881, -1.8, 7.0),
    brush([(128, 66), (127, 110), (129, 160), (128, 196)], (4, 7, 5))
    + brush([(52, 88), (100, 92), (156, 92), (204, 86)], (3, 7.5, 3))
    + p('M63 92L46 144M63 92L86 144M194 88L170 140M194 88L214 140', w=2.4)
    + p('M38 144Q63 172 94 144Q66 152 38 144Z', INK, 2.4)
    + p('M162 140Q192 168 222 140Q192 148 162 140Z', INK, 2.4)
    + brush([(92, 206), (110, 199), (148, 199), (164, 206)], (3, 10, 3))
    + spark(128, 52, 12, 20, True, -6, w=2)
    + spark(210, 194, 7, 11, False, 0, w=2.6))

# Shield: a split heraldic shield, half solid, with a paper-coloured star across the split.
add('shield', (0.96, -10.4, -2.6),
    p('M128 48C146 62 170 68 192 70C195 118 186 158 166 182C154 196 140 205 128 212'
      'C116 205 102 196 90 182C70 158 61 118 64 70C86 68 110 62 128 48Z', w=4.4)
    + p('M128 48C110 62 86 68 64 70C61 118 70 158 90 182C102 196 116 205 128 212Z', INK, 2,
        transform='translate(128 130) scale(.84) translate(-128 -130)')
    + spark(128, 128, 32, 48, False, 0, w=3.4, fill=PAPER)
    + spark(206, 92, 9, 15, True, 8, w=2))

# Speed: a solid star at the head of tapered motion trails.
add('speed', (1.02, -1.3, -4.2),
    brush([(48, 182), (90, 158), (126, 134), (154, 114)], (1.5, 9, 7))
    + brush([(62, 206), (100, 180), (130, 160), (160, 136)], (1.5, 7, 5))
    + brush([(44, 156), (78, 136), (106, 118), (134, 102)], (1.5, 5, 3.5))
    + spark(174, 92, 30, 46, True, 40, w=2, k=2.0)
    + spark(204, 160, 10, 16, False, 10, w=3))

# Search: a heavy lens ring and solid handle; a star sits in the lens.
add('search', (0.95, -2.5, -4.5),
    p('M108 50C140 50 166 74 166 108C166 141 141 166 108 166C75 166 50 141 50 108C50 75 76 50 108 50Z', w=7)
    + brush(arc(108, 108, 54.5, 205, 75), (0.5, 7, 0.5), n=30)
    + brush([(150, 156), (164, 172), (184, 194), (204, 212)], (10, 16, 13))
    + spark(108, 112, 18, 28, True, -8, w=2)
    + spark(192, 70, 10, 16, False, 6, w=3))

# Palm-up hand in the outline-plus-solid-shading manner of the original magic and magicsun hands:
# long forearm lines, a raised thumb, three stacked fingers, tapered ink along the back of the hand.
hand = (p('M40 196C64 190 86 188 104 188C116 188 126 186 134 180'
          'C140 172 146 158 152 150C156 145 162 147 160 154C157 164 152 176 150 186'
          'C166 180 184 170 200 158C206 153 213 156 209 163C200 176 186 184 170 191'
          'C188 184 204 176 212 172C219 169 222 176 216 180C206 188 190 194 172 198'
          'C188 196 200 194 208 192C214 191 215 198 209 200C196 204 180 206 164 206'
          'C140 210 120 210 104 208C84 208 64 210 40 214', PAPER, 3.2)
        + brush([(52, 208), (90, 203), (130, 203), (162, 203)], (1, 8, 1.5), n=30)
        + brush([(136, 184), (140, 176), (144, 166), (149, 156)], (0.5, 3.5, 0.5), n=10))

# Receive: a heavy arrow drops into the open hand.
add('download', (0.877, -1.3, 0.1),
    brush([(118, 40), (117, 74), (119, 104), (118, 124)], (3, 11, 10))
    + head(118, 172, 90, 50, 60, 12)
    + hand
    + spark(76, 84, 13, 21, False, -8, w=3.2)
    + spark(184, 76, 8, 13, True, 6, w=2))

# Send: the same hand releases a heavy arrow upwards.
add('upload', (0.885, -1.4, -1.0),
    brush([(118, 182), (119, 146), (117, 112), (118, 92)], (3, 11, 10))
    + head(118, 42, -90, 50, 60, 12)
    + hand
    + spark(78, 104, 13, 21, False, -8, w=3.2)
    + spark(182, 112, 8, 13, True, 6, w=2))

# Cloud: two overlapping tapered strokes and a thin base instead of one even outline;
# heavier ink shading on the left lobe, the star sits off centre.
add('cloud', (0.952, -1.9, 8.6),
    brush([(74, 177), (46, 176), (34, 158), (38, 142), (42, 126), (56, 118), (70, 120),
           (68, 98), (84, 82), (104, 84), (112, 62), (140, 54), (162, 67)], (2, 8, 3), n=24)
    + brush([(156, 63), (172, 72), (178, 82), (180, 94), (200, 92), (216, 106), (216, 126),
             (226, 134), (226, 160), (214, 170), (208, 175), (200, 177), (188, 177)], (2.5, 6, 2), n=24)
    + brush([(66, 178), (110, 180), (156, 177), (202, 178)], (1.5, 4, 2), n=24)
    + p('M44 160C52 174 84 178 130 175C96 170 64 168 44 160Z', INK, 1.5)
    + brush([(80, 112), (82, 102), (90, 94), (100, 93)], (0.5, 4, 0.5), n=12)
    + spark(140, 130, 20, 30, True, 6, w=2)
    + spark(64, 72, 9, 15, False, -6, w=2.8))

# AI (insight): a heavy upper lid that ends in a flick, an open lower lid that stops short
# of the inner corner, an off-centre iris with a paper star, uneven lashes.
add('ai', (0.93, -5.6, 8.4),
    brush([(36, 132), (76, 84), (176, 78), (214, 126)], (2, 13, 5))
    + brush([(212, 127), (218, 122), (224, 114), (232, 106)], (5, 3.5, 1), n=12)
    + brush([(58, 146), (96, 176), (172, 174), (214, 130)], (1, 5, 2))
    + p('M134 98C149 98 162 111 162 126C162 142 149 154 134 154C118 154 106 142 106 126C106 111 118 98 134 98Z', INK, 2)
    + p('M134 108C135 120 138 124 147 126C138 128 135 132 134 144C133 132 130 128 121 126C130 124 133 120 134 108Z', PAPER, 1, stroke=PAPER)
    + tick(124, 64, -2, -20) + tick(92, 72, -10, -13) + tick(160, 68, 8, -11, (1.5, 4, 1.5))
    + spark(52, 188, 7, 12, True, 0, w=2))

# Game: a hand-inked gamepad; two overlapping strokes make an uneven outline,
# the left grip carries ink shading, a tapered cross and alternating stars are the buttons.
add('game', (0.944, -0.5, 10.8),
    brush([(72, 93), (96, 86), (114, 94), (128, 94), (142, 94), (160, 86), (182, 92),
           (204, 98), (214, 128), (220, 158), (224, 180), (212, 192), (198, 186)], (2, 7.5, 3), n=24)
    + brush([(200, 187), (186, 180), (176, 164), (164, 158), (150, 152), (106, 152), (92, 158),
             (80, 164), (70, 180), (58, 186), (44, 192), (32, 180), (36, 158), (42, 128),
             (52, 98), (76, 92)], (3, 6, 2), n=24)
    + brush([(44, 172), (42, 150), (48, 126), (58, 108)], (1, 6, 0.5), n=20)
    + brush([(81, 112), (80, 124), (81, 138), (80, 152)], (6, 9, 5), n=16)
    + brush([(64, 134), (76, 132), (88, 133), (98, 131)], (5, 8, 6), n=16)
    + spark(174, 118, 9, 14, True, 0, w=2)
    + spark(194, 140, 9, 14, False, 0, w=2.8)
    + spark(146, 60, 11, 18, True, 8, w=2))

BASE = ('<defs><linearGradient id="paper" x1="0" y1="0" x2=".15" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
        '<stop offset=".5" stop-color="#FCFCFC"/><stop offset="1" stop-color="#E4E4E4"/></linearGradient>'
        '<filter id="lift" x="-15%" y="-15%" width="130%" height="145%"><feDropShadow dx="0" dy="3.8" '
        'stdDeviation="2.5" flood-color="#000000" flood-opacity=".30"/></filter></defs>'
        '<rect x="10" y="7" width="236" height="236" rx="58" fill="url(#paper)" filter="url(#lift)"/>')

TITLES = {'smart': 'Smart', 'auto': 'Auto', 'direct': 'Direct', 'proxy': 'Proxy', 'fallback': 'Fallback',
          'balance': 'Load Balance', 'shield': 'Protection', 'speed': 'Speed', 'search': 'Search',
          'download': 'Download', 'upload': 'Upload', 'cloud': 'Cloud', 'ai': 'AI', 'game': 'Game'}
MEANINGS = {'smart': '灵感', 'auto': '自动循环', 'direct': '直达', 'proxy': '穿梭', 'fallback': '备用路径',
            'balance': '平衡', 'shield': '守护', 'speed': '疾行', 'search': '探寻', 'download': '接收',
            'upload': '发送', 'cloud': '云端', 'ai': '智能洞察', 'game': '游玩'}
ORIGINALS = ['astrology', 'astronomy', 'brightstar1', 'brightstar2', 'crystal',
             'magic', 'magiccard', 'magicsun', 'star', 'stars']
RAW = 'https://raw.githubusercontent.com/lucking7/H.F./main/signal'

if __name__ == '__main__':
    (HERE / 'source').mkdir(exist_ok=True)
    for slug, ((s, dx, dy), shape) in art.items():
        g = f'translate({128+dx} {127+dy}) scale({s}) translate(-128 -127)'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 256 256" '
               f'role="img" aria-label="{TITLES[slug]}">{BASE}<g transform="{g}">{shape}</g></svg>\n')
        (HERE / 'source' / f'{slug}.svg').write_text(svg)
    index = {'name': "LUCK's 墨线手绘图标",
             'description': '10 preserved original ink drawings plus 14 new organic ink-style drawings. Original PNGs are unchanged.',
             'icons': [{'name': s, 'url': f'{RAW}/{s}.png'} for s in ORIGINALS]
             + [{'name': TITLES[s], 'url': f'{RAW}/ink/1024/{s}.png'} for s in art]}
    (ROOT / 'UI-Handdrawn-Ink.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    manifest = {'originals': ORIGINALS,
                'extensions': [{'slug': s, 'name': TITLES[s], 'meaning': MEANINGS[s]} for s in art]}
    (HERE / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(art)} authored ink drawings; {len(ORIGINALS) + len(art)}-item collection')
