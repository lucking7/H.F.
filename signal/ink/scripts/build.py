"""Build SVG sources and indexes for the hand-drawn ink collection.

The fourteen extensions use black ink, solid shapes, and celestial details on
the paper tile shared by the ten established designs.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent.parent

INK = "#000000"
PAPER = "#FAFAFA"
LINE = 3.2


def f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path(d: str, fill: str = "none", w: float = LINE, stroke: str = INK, **extra: str) -> str:
    attrs = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in extra.items())
    if stroke == "none" or w == 0:
        return f'<path d="{d}" fill="{fill}"{attrs}/>'
    return (
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{f(w)}" '
        f'stroke-linecap="round" stroke-linejoin="round"{attrs}/>'
    )


def line(x1: float, y1: float, x2: float, y2: float, w: float = 2.6, stroke: str = INK) -> str:
    return (
        f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" '
        f'stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="round"/>'
    )


def dot(x: float, y: float, r: float = 2.1, fill: str = INK) -> str:
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"/>'


def spark(
    x: float,
    y: float,
    rx: float = 12,
    ry: float = 18,
    solid: bool = True,
    angle: float = 0,
    w: float = 2.6,
    waist: float = 0.22,
    fill: str | None = None,
    stroke: str | None = None,
) -> str:
    """Crisp celestial 4-point starburst with pinched waist like brightstar1/crystal."""
    wx = rx * waist
    wy = ry * waist
    d = (
        f"M{f(x)} {f(y - ry)} "
        f"Q{f(x + wx)} {f(y - wy)} {f(x + rx)} {f(y)} "
        f"Q{f(x + wx)} {f(y + wy)} {f(x)} {f(y + ry)} "
        f"Q{f(x - wx)} {f(y + wy)} {f(x - rx)} {f(y)} "
        f"Q{f(x - wx)} {f(y - wy)} {f(x)} {f(y - ry)} Z"
    )
    fill_val = fill if fill is not None else (INK if solid else "none")
    stroke_val = stroke if stroke is not None else (INK if not solid else "none")
    extra = {"transform": f"rotate({f(angle)} {f(x)} {f(y)})"} if angle else {}
    return path(d, fill=fill_val, w=(0 if stroke_val == "none" else w), stroke=stroke_val, **extra)


def tapered_arc(
    cx: float,
    cy: float,
    r: float,
    a0_deg: float,
    a1_deg: float,
    w_start: float,
    w_mid: float,
    w_end: float,
    steps: int = 44,
    fill: str = INK,
) -> str:
    """Crisp crescent-tapered circular arc ribbon (echoes astronomy's solid ring)."""
    outer, inner = [], []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        lin = w_start + (w_end - w_start) * t
        width = lin + (w_mid - (w_start + w_end) / 2.0) * math.sin(math.pi * t)
        hw = width / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        outer.append((cx + (r + hw) * ca, cy + (r + hw) * sa))
        inner.append((cx + (r - hw) * ca, cy + (r - hw) * sa))
    pts = outer + inner[::-1]
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + " Z"
    return path(d, fill=fill, w=0.8, stroke=fill)


def arrow_head(
    x: float,
    y: float,
    angle_deg: float,
    length: float = 34,
    width: float = 32,
    notch: float = 9,
    facet: bool = False,
) -> str:
    """Crisp editorial arrowhead with optional white crystal-style facet."""
    L = length
    hw = width / 2.0
    d = (
        f"M{f(L)} 0 "
        f"C{f(L * 0.62)} {f(-hw * 0.28)} {f(L * 0.25)} {f(-hw * 0.72)} 0 {f(-hw)} "
        f"Q{f(notch)} {f(-hw * 0.22)} {f(notch)} 0 "
        f"Q{f(notch)} {f(hw * 0.22)} 0 {f(hw)} "
        f"C{f(L * 0.25)} {f(hw * 0.72)} {f(L * 0.62)} {f(hw * 0.28)} {f(L)} 0 Z"
    )
    tf = f"translate({f(x)} {f(y)}) rotate({f(angle_deg)}) translate({f(-L)} 0)"
    out = path(d, fill=INK, w=1.2, stroke=INK, transform=tf)
    if facet:
        # Upper-half white highlight facet echoing crystal.png
        fd = (
            f"M{f(L * 0.86)} {f(-1.2)} "
            f"C{f(L * 0.54)} {f(-hw * 0.25)} {f(L * 0.28)} {f(-hw * 0.56)} {f(L * 0.14)} {f(-hw * 0.72)} "
            f"L{f(notch + 3.5)} {f(-1.4)} Z"
        )
        out += path(fd, fill=PAPER, w=0, stroke="none", transform=tf)
    return out


# Matched paper tile based on exact pixel measurement of the 10 original 872x877 PNGs:
# Originals: tile=94.5%x94.0%, rx~52.3 in 256 viewBox, paper #FEFEFE -> #F8F8F8 -> #E8E8E8.
BASE = (
    '<defs>'
    '<linearGradient id="paper" x1="0" y1="0" x2="0.1" y2="1">'
    '<stop offset="0" stop-color="#FEFEFE"/>'
    '<stop offset="0.32" stop-color="#FDFDFD"/>'
    '<stop offset="0.65" stop-color="#F4F4F4"/>'
    '<stop offset="1" stop-color="#E7E7E7"/>'
    '</linearGradient>'
    '<filter id="lift" x="-12%" y="-12%" width="124%" height="132%">'
    '<feDropShadow dx="0" dy="3.6" stdDeviation="2.8" flood-color="#000000" flood-opacity="0.30"/>'
    '</filter>'
    '</defs>'
    '<rect x="8" y="5" width="240" height="240" rx="53" fill="url(#paper)" filter="url(#lift)"/>'
)


def build_art() -> dict[str, tuple[tuple[float, float, float], str]]:
    art: dict[str, tuple[tuple[float, float, float], str]] = {}

    # 1. SMART: Celestial faceted diamond-prism (crystal.png black/white facet language)
    # framed in a crisp rotated octagram/diamond halo (distinct from brightstar2's circle!).
    smart = (
        # Fine outer rotated diamond constellation frame with open corners
        path("M98 62 L128 42 L158 62", fill="none", w=2.6)
        + path("M190 95 L210 125 L190 155", fill="none", w=2.6)
        + path("M158 188 L128 208 L98 188", fill="none", w=2.6)
        + path("M66 155 L46 125 L66 95", fill="none", w=2.6)
        # Fine diagonal corner rays
        + line(78, 75, 92, 89, 2.4)
        + line(178, 75, 164, 89, 2.4)
        + line(78, 175, 92, 161, 2.4)
        + line(178, 175, 164, 161, 2.4)
        # Faceted central 4-point compass prism (crystal.png black/white facet language)
        + path(
            "M128 58 C134 97 156 119 195 125 C156 131 134 153 128 192 "
            "C122 153 100 131 61 125 C100 119 122 97 128 58 Z",
            fill=PAPER,
            w=3.4,
        )
        # Solid black upper-left facet + lower-right facet (compass-prism counterchange)
        + path(
            "M128 58 L128 125 L61 125 C100 119 122 97 128 58 Z",
            fill=INK,
            w=1.0,
        )
        + path(
            "M195 125 L128 125 L128 192 C134 153 156 131 195 125 Z",
            fill=INK,
            w=1.0,
        )
        # Crisp paper-white center pinpoint diamond
        + spark(128, 125, 11, 11, solid=True, waist=0.35, fill=PAPER, stroke=INK, w=1.8)
        # Corner celestial accents
        + spark(188, 66, 10, 15, solid=True, waist=0.22)
        + spark(68, 184, 9, 14, solid=False, w=2.5, waist=0.24)
        + dot(188, 180, 2.2)
        + dot(68, 70, 2.1)
    )
    art["smart"] = ((1.01, 0.0, 0.0), smart)

    # 2. AUTO: Two crisp crescent-tapered orbital cycle arrows around a solid celestial star.
    auto = (
        tapered_arc(128, 125, 64, 198, 336, 2.4, 11.2, 5.4)
        + arrow_head(190, 108, 68, length=36, width=34, notch=9, facet=False)
        + tapered_arc(128, 125, 64, 18, 156, 2.4, 11.2, 5.4)
        + arrow_head(66, 142, 248, length=36, width=34, notch=9, facet=False)
        # Fine inner concentric celestial hair-arcs (subtle engraving detail)
        + path("M81 102 A52 52 0 0 1 154 80", fill="none", w=2.0)
        + path("M175 148 A52 52 0 0 1 102 170", fill="none", w=2.0)
        # Central solid star + crisp outer micro accents
        + spark(128, 125, 23, 33, solid=True, waist=0.24)
        + spark(198, 186, 9, 14, solid=False, w=2.5, waist=0.24)
        + dot(58, 66, 2.3)
        + dot(196, 62, 2.0)
    )
    art["auto"] = ((1.06, -1.0, 0.0), auto)

    # 3. DIRECT: Crisp taut diagonal celestial arrow with bold shaft, faceted arrowhead & fletching.
    direct = (
        # Main clean tapered solid shaft (bold enough for 16px, taut straight contour)
        path(
            "M52 198 L166 84 L175 93 L60 202 Z",
            fill=INK,
            w=1.2,
        )
        # Bold solid arrowhead pointing NE (-45 deg) with sleek white gleam slit
        + arrow_head(202, 52, -45, length=56, width=52, notch=14, facet=False)
        + line(164, 77, 188, 63, 2.6, stroke=PAPER)
        # Crisp arrow fletching / tail feathers at bottom-left
        + path("M62 183 L45 181 L63 163 L75 171 Z", fill=INK, w=1.0)
        + path("M73 194 L75 211 L93 193 L85 181 Z", fill=INK, w=1.0)
        # Fine parallel speed / light rays (echoes stars.png)
        + line(74, 142, 114, 102, 2.6)
        + line(116, 176, 156, 136, 2.6)
        # Celestial stars & stipple dots
        + spark(70, 82, 14, 21, solid=False, w=2.8, waist=0.24)
        + spark(184, 172, 11, 16, solid=True, waist=0.23)
        + dot(112, 62, 2.2)
        + dot(154, 196, 2.1)
    )
    art["direct"] = ((1.04, 1.0, -1.0), direct)

    # 4. PROXY: Arched celestial portal / elliptical gateway with bold crescent rim + relay arrow
    # entering from left, passing through the portal, and bursting out right. Zero Mars-symbol ambiguity!
    proxy = (
        # Back half of arrow entering left of portal
        path("M40 150 L94 134 L97 143 L43 158 Z", fill=INK, w=1.0)
        # Elliptical vertical portal ring: crisp thin outer rim + bold solid black crescent on left/bottom
        + path(
            "M128 52 C157 52 173 85 173 125 C173 165 157 198 128 198 "
            "C99 198 83 165 83 125 C83 85 99 52 128 52 Z",
            fill="none",
            w=3.5,
        )
        # Solid black crescent rim on left & bottom of portal (echoes astronomy's ring & magiccard)
        + path(
            "M128 52 C99 52 83 85 83 125 C83 165 99 198 128 198 "
            "C140 198 151 191 159 178 C149 185 139 187 130 187 "
            "C108 187 96 159 96 125 C96 91 108 63 128 52 Z",
            fill=INK,
            w=1.0,
        )
        # Tight paper knockout gap where exiting arrow crosses right rim
        + line(160, 114, 180, 108, w=11.0, stroke=PAPER)
        # Exiting bold arrow shaft + sharp bold arrowhead bursting out right
        + path("M116 123 L184 102 L188 113 L119 133 Z", fill=INK, w=1.0)
        + arrow_head(218, 97, -17, length=46, width=44, notch=12, facet=False)
        + line(185, 101, 206, 98, 2.3, stroke=PAPER)
        # Small glowing star inside portal core + celestial accents
        + spark(130, 86, 10, 15, solid=True, waist=0.22)
        + spark(58, 78, 11, 16, solid=False, w=2.6, waist=0.24)
        + dot(190, 176, 2.2)
        + dot(64, 184, 2.0)
    )
    art["proxy"] = ((1.0, 0.0, 0.0), proxy)

    # 5. FALLBACK: Clear forked detour! Primary upper route stops at a crisp X;
    # bold solid-ink fallback route sweeps cleanly down and forward to a bold arrowhead.
    fallback = (
        # Upper primary path (crisp hollow line leading to a bold X stop mark)
        path("M44 80 L140 80", fill="none", w=3.6)
        # Crisp X mark on blocked primary endpoint
        + line(152, 68, 174, 90, 4.0)
        + line(174, 68, 152, 90, 4.0)
        # Solid junction node at fork point
        + '<circle cx="86" cy="80" r="8.5" fill="#000000"/>'
        # Bold solid fallback detour ribbon curving down from junction (86,80) to (174,170)
        + path(
            "M86 80 C114 80 112 162 142 163 L178 163 L178 177 L137 177 "
            "C99 177 101 96 79 88 Z",
            fill=INK,
            w=1.0,
        )
        # Bold arrowhead on active fallback route with sleek white gleam
        + arrow_head(214, 170, 0, length=48, width=46, notch=12, facet=False)
        + line(180, 163, 202, 168, 2.4, stroke=PAPER)
        # Subtle companion flow curve under detour + celestial accents
        + path("M58 124 Q70 166 104 180", fill="none", w=2.4)
        + spark(198, 92, 11, 16, solid=False, w=2.6, waist=0.24)
        + spark(62, 174, 10, 15, solid=True, waist=0.23)
        + dot(126, 56, 2.2)
        + dot(198, 130, 2.1)
    )
    art["fallback"] = ((1.02, 0.0, 0.0), fallback)

    # 6. LOAD BALANCE: Editorial alchemical balance scales with solid crescent pans,
    # faceted star finial, sturdy cords that hold at 16px, and crescent arch base.
    balance = (
        # Center vertical pillar (tapered clean ink)
        path("M125 74 L131 74 L133 190 L123 190 Z", fill=INK, w=1.0)
        # Solid arched pedestal base with paper highlight arch
        + path("M86 198 C98 184 158 184 170 198 L170 202 L86 202 Z", fill=INK, w=1.0)
        + path("M106 198 Q128 190 150 198", fill="none", w=2.2, stroke=PAPER)
        # Crisp tapered horizontal balance beam
        + path("M54 88 Q128 80 202 88 L202 93 Q128 87 54 93 Z", fill=INK, w=1.0)
        # Fulcrum diamond
        + path("M128 76 L136 86 L128 96 L120 86 Z", fill=PAPER, w=2.8)
        # Left & right suspension cords (3.0px so they stay crisp at 24/32px)
        + line(68, 92, 49, 144, 2.9)
        + line(68, 92, 87, 144, 2.9)
        + line(188, 92, 169, 144, 2.9)
        + line(188, 92, 207, 144, 2.9)
        # Solid black crescent weighing pans with delicate white highlight curves
        + path("M42 144 Q68 176 94 144 Q68 153 42 144 Z", fill=INK, w=1.6)
        + path("M52 152 Q68 164 84 152", fill="none", w=2.0, stroke=PAPER)
        + path("M162 144 Q188 176 214 144 Q188 153 162 144 Z", fill=INK, w=1.6)
        + path("M172 152 Q188 164 204 152", fill="none", w=2.0, stroke=PAPER)
        # Top celestial star finial & pan micro-accents
        + spark(128, 55, 13, 19, solid=True, waist=0.23)
        + spark(68, 127, 8, 12, solid=False, w=2.4, waist=0.24)
        + spark(188, 127, 7, 11, solid=True, waist=0.23)
        + dot(68, 66, 2.0)
        + dot(188, 66, 2.0)
    )
    art["balance"] = ((0.98, 0.0, 3.0), balance)

    # 7. PROTECTION (shield): Balanced celestial heraldic shield (~10% ink, fixing the
    # 13.3% over-inked current version) with magiccard-style double rim and clean negative star.
    shield = (
        # Outer crisp heraldic shield contour
        path(
            "M128 48 C148 62 171 69 190 71 C193 118 184 156 164 180 "
            "C152 194 140 202 128 209 C116 202 104 194 92 180 "
            "C72 156 63 118 66 71 C85 69 108 62 128 48 Z",
            fill=PAPER,
            w=3.8,
        )
        # Inner crisp double border (right half thin line, left half solid black inset field)
        + path(
            "M128 63 C144 74 160 79 175 81 C177 117 170 148 154 168 "
            "C145 179 136 185 128 191",
            fill="none",
            w=2.4,
        )
        + path(
            "M128 63 C112 74 96 79 81 81 C79 117 86 148 102 168 "
            "C111 179 120 185 128 191 Z",
            fill=INK,
            w=1.0,
        )
        # Crisp generous negative-space 4-point star straddling the center split
        + spark(128, 126, 30, 44, solid=False, w=3.2, waist=0.25, fill=PAPER)
        # Inner delicate vertical meridian line inside right half of star
        + line(128, 92, 128, 160, 2.2)
        # Corner celestial accents
        + spark(204, 86, 9, 14, solid=True, waist=0.22)
        + spark(52, 166, 8, 13, solid=False, w=2.4, waist=0.24)
        + dot(202, 152, 2.0)
        + dot(56, 72, 2.0)
    )
    art["shield"] = ((0.96, 0.0, -1.0), shield)

    # 8. SPEED: Faceted black-and-white celestial lightning bolt (crystal.png facet language)
    # with crisp speed streaks & sparkles — zero duplication with original stars.png!
    speed = (
        # White full lightning bolt silhouette
        path(
            "M148 48 L74 134 L122 134 L106 206 L184 114 L136 114 Z",
            fill=PAPER,
            w=0,
            stroke="none",
        )
        # Single seamless solid black right/lower faceted half (crystal.png black/white split)
        + path(
            "M148 48 L136 114 L184 114 L106 206 L122 134 Z",
            fill=INK,
            w=0,
            stroke="none",
        )
        # Crisp outer perimeter outline
        + path(
            "M148 48 L74 134 L122 134 L106 206 L184 114 L136 114 Z",
            fill="none",
            w=3.5,
        )
        # Fine crisp motion streaks on the left & right
        + line(48, 92, 82, 92, 2.8)
        + line(56, 110, 74, 110, 2.4)
        + line(174, 154, 206, 154, 2.8)
        + line(166, 172, 192, 172, 2.4)
        # Celestial sparkles & dots
        + spark(188, 70, 11, 16, solid=True, waist=0.22)
        + spark(66, 174, 10, 15, solid=False, w=2.6, waist=0.24)
        + dot(94, 64, 2.1)
        + dot(158, 196, 2.0)
    )
    art["speed"] = ((0.99, 0.0, -2.0), speed)

    # 9. SEARCH: Antique celestial magnifying glass with crescent inner lens rim,
    # collared tapered solid handle with highlight slit, and radiant starburst inside lens.
    search = (
        # Outer crisp lens ring
        '<circle cx="109" cy="107" r="56" fill="#FAFAFA" stroke="#000000" stroke-width="4.2"/>'
        # Inner solid black crescent shadow on lower-left curve of lens rim
        + tapered_arc(109, 107, 51.5, 95, 235, 1.0, 8.0, 1.0, steps=36)
        # Delicate inner astrolabe hair-ring
        + path("M74 84 A43 43 0 0 1 138 78", fill="none", w=1.9)
        # Ornate handle collar + solid tapered handle pointing SE
        + path("M147 148 L156 139 L164 147 L155 156 Z", fill=INK, w=1.0)
        + path(
            "M154 156 L163 147 L207 192 C212 197 212 204 207 209 "
            "C202 214 195 214 190 209 Z",
            fill=INK,
            w=1.2,
        )
        # Crisp white specular slit along the handle
        + line(168, 159, 195, 186, 2.4, stroke=PAPER)
        # Central crisp star inside lens + subtle diagonal rays
        + spark(109, 107, 19, 28, solid=True, waist=0.23)
        + line(90, 88, 97, 95, 2.1)
        + line(121, 119, 128, 126, 2.1)
        + line(128, 88, 121, 95, 2.1)
        + line(97, 119, 90, 126, 2.1)
        # External celestial accents
        + spark(192, 72, 11, 16, solid=False, w=2.6, waist=0.24)
        + dot(64, 184, 2.2)
        + dot(184, 124, 2.0)
    )
    art["search"] = ((0.97, 0.0, -2.0), search)

    # Shared cupped celestial palm for Download & Upload:
    # Directly inspired by magic.png & magicsun.png's open palm anatomy, PLUS a clean
    # solid-black crescent shadow band under the palm so it holds crisp mass at 16/24px!
    cupped_hand = (
        # Solid black sculpted underside cradle / palm shadow (holds strong silhouette at 16px!)
        path(
            "M56 178 C66 196 92 204 128 204 C164 204 190 194 202 174 "
            "C188 184 164 190 128 190 C94 190 70 186 56 178 Z",
            fill=INK,
            w=1.2,
        )
        # Graceful cupped celestial palm & curled fingers rising on left & right (magic.png style)
        + path(
            "M52 162 C52 172 62 184 82 189 C98 193 116 194 128 194 "
            "C144 194 164 191 180 183 C194 176 204 166 206 158 "
            "C207 152 201 149 196 154 C190 160 182 166 172 171 "
            "C184 163 194 153 197 146 C199 141 193 138 188 143 "
            "C178 153 164 163 148 168",
            fill="none",
            w=3.2,
        )
        # Left cupped thumb / rim echoing magicsun.png
        + path(
            "M52 162 C50 153 56 147 62 152 C68 158 78 165 94 170",
            fill="none",
            w=3.2,
        )
    )

    # 10. DOWNLOAD: Bold faceted downward arrow dropping into the cupped celestial palm.
    download = (
        # Sturdy solid vertical arrow shaft with crisp paper specular line
        path("M122 46 L134 46 L135 126 L121 126 Z", fill=INK, w=1.0)
        + line(125.5, 56, 125.5, 114, 2.0, stroke=PAPER)
        # Bold solid downward arrowhead with sleek white gleam
        + arrow_head(128, 166, 90, length=52, width=60, notch=13, facet=False)
        + line(115, 130, 124, 152, 2.4, stroke=PAPER)
        + cupped_hand
        # Celestial sparkles & dots
        + spark(74, 86, 12, 18, solid=False, w=2.6, waist=0.24)
        + spark(184, 80, 9, 14, solid=True, waist=0.22)
        + dot(80, 128, 2.0)
        + dot(178, 118, 2.0)
    )
    art["download"] = ((0.99, 0.0, 0.0), download)

    # 11. UPLOAD: Bold faceted upward arrow launching cleanly from the cupped celestial palm.
    upload = (
        # Sturdy solid vertical arrow shaft rising from cupped palm
        path("M121 88 L135 88 L134 170 L122 170 Z", fill=INK, w=1.0)
        + line(125.5, 102, 125.5, 158, 2.0, stroke=PAPER)
        # Bold solid upward arrowhead with sleek white gleam
        + arrow_head(128, 46, -90, length=52, width=60, notch=13, facet=False)
        + line(115, 82, 124, 60, 2.4, stroke=PAPER)
        + cupped_hand
        # Celestial sparkles & dots
        + spark(74, 106, 12, 18, solid=False, w=2.6, waist=0.24)
        + spark(184, 98, 9, 14, solid=True, waist=0.22)
        + dot(82, 66, 2.0)
        + dot(176, 62, 2.0)
    )
    art["upload"] = ((0.99, 0.0, 0.0), upload)

    # 12. CLOUD: Crisp buoyant editorial ink cloud with clean solid crescent underside shadow
    # and centered celestial star + orbiting micro stars.
    cloud = (
        # Clean buoyant cloud silhouette
        path(
            "M74 174 C50 174 38 158 38 140 C38 122 52 108 70 108 "
            "C72 80 96 62 126 62 C154 62 174 78 180 102 "
            "C202 102 218 118 218 138 C218 158 202 174 180 174 Z",
            fill=PAPER,
            w=4.0,
        )
        # Purposeful solid black crescent underside shadow (clean engraving shading)
        + path(
            "M43 152 C49 167 62 174 78 174 L178 174 C194 174 206 167 212 155 "
            "C198 163 184 164 168 164 L84 164 C65 164 52 160 43 152 Z",
            fill=INK,
            w=0.8,
        )
        # Subtle inner billowing curve for hand-drawn volume
        + path("M84 106 C86 88 102 76 122 76", fill="none", w=2.4)
        + path("M174 114 C186 112 198 118 202 128", fill="none", w=2.2)
        # Crisp solid celestial star inside cloud + floating stars outside
        + spark(130, 124, 18, 27, solid=True, waist=0.23)
        + spark(62, 72, 10, 15, solid=False, w=2.6, waist=0.24)
        + spark(202, 76, 8, 12, solid=True, waist=0.22)
        + dot(178, 60, 2.0)
        + dot(82, 194, 2.1)
    )
    art["cloud"] = ((0.97, 0.0, 2.0), cloud)

    # 13. AI (Insight): Iconic mystic all-seeing celestial eye (matches magicsun, astrology,
    # magiccard) with bold sculpted upper lid, solid iris + crisp white 4-point star pupil,
    # and symmetrical fine radiating light rays.
    ai = (
        # Symmetrical fine radiating rays above & below (directly echoes magicsun.png!)
        line(128, 44, 128, 64, 2.7)
        + line(98, 52, 106, 69, 2.5)
        + line(158, 52, 150, 69, 2.5)
        + line(72, 68, 84, 80, 2.3)
        + line(184, 68, 172, 80, 2.3)
        + line(128, 188, 128, 206, 2.7)
        + line(100, 184, 108, 198, 2.4)
        + line(156, 184, 148, 198, 2.4)
        # Eye almond outline (clean paper fill)
        + path(
            "M42 125 C68 86 102 74 128 74 C154 74 188 86 214 125 "
            "C188 164 154 176 128 176 C102 176 68 164 42 125 Z",
            fill=PAPER,
            w=3.8,
        )
        # Bold sculpted upper eyelid crescent (editorial ink contrast)
        + path(
            "M42 125 C68 84 102 72 128 72 C154 72 188 84 214 125 "
            "C188 96 154 84 128 84 C102 84 68 96 42 125 Z",
            fill=INK,
            w=1.0,
        )
        # Crisp solid black iris + sharp paper-white 4-point starburst pupil
        + '<circle cx="128" cy="125" r="32" fill="#000000"/>'
        + spark(128, 125, 19, 24, solid=True, waist=0.24, fill=PAPER, stroke="none", w=0)
        # Flanking micro stars & dots
        + spark(54, 176, 9, 14, solid=True, waist=0.22)
        + spark(202, 176, 9, 14, solid=False, w=2.5, waist=0.24)
        + dot(56, 78, 2.1)
        + dot(200, 78, 2.1)
    )
    art["ai"] = ((0.98, 0.0, 0.0), ai)

    # 14. GAME: Crisp editorial ink gamepad with clean symmetric ergonomics, solid black
    # grip crescent shading, bold D-pad, and celestial star + crescent-moon buttons!
    game = (
        # Clean symmetric ergonomic controller outline
        path(
            "M78 86 C96 86 106 94 128 94 C150 94 160 86 178 86 "
            "C202 86 216 108 220 144 C223 172 214 190 198 190 "
            "C185 190 176 176 168 162 C162 152 152 148 128 148 "
            "C104 148 94 152 88 162 C80 176 71 190 58 190 "
            "C42 190 33 172 36 144 C40 108 54 86 78 86 Z",
            fill=PAPER,
            w=4.0,
        )
        # Solid black crescent shading inside left & right lower grips (magiccard/crystal contrast)
        + path(
            "M41 154 C42 174 49 186 58 186 C68 186 76 174 84 159 "
            "C72 169 64 176 57 176 C49 176 44 167 41 154 Z",
            fill=INK,
            w=0.8,
        )
        + path(
            "M215 154 C214 174 207 186 198 186 C188 186 180 174 172 159 "
            "C184 169 192 176 199 176 C207 176 212 167 215 154 Z",
            fill=INK,
            w=0.8,
        )
        # Crisp solid D-pad on left
        + path(
            "M76 106 L86 106 L86 120 L100 120 L100 130 L86 130 L86 144 "
            "L76 144 L76 130 L62 130 L62 120 L76 120 Z",
            fill=INK,
            w=1.2,
        )
        # Right celestial buttons: crisp solid 4-point star (top) + crescent moon (right) + dots
        + spark(172, 114, 11, 15, solid=True, waist=0.25)
        + path(
            "M192 125 A10 10 0 1 0 192 141 A7.5 7.5 0 1 1 192 125 Z",
            fill=INK,
            w=1.0,
        )
        + '<circle cx="154" cy="133" r="4.8" fill="none" stroke="#000000" stroke-width="2.8"/>'
        # Subtle center bridge detail + celestial crown sparkle above controller
        + line(118, 124, 138, 124, 2.8)
        + spark(128, 58, 11, 17, solid=True, waist=0.22)
        + spark(76, 62, 7, 11, solid=False, w=2.3, waist=0.24)
        + dot(178, 62, 2.1)
    )
    art["game"] = ((0.97, 0.0, 6.0), game)

    return art


TITLES = {'smart': 'Smart', 'auto': 'Auto', 'direct': 'Direct', 'proxy': 'Proxy', 'fallback': 'Fallback',
          'balance': 'Load Balance', 'shield': 'Protection', 'speed': 'Speed', 'search': 'Search',
          'download': 'Download', 'upload': 'Upload', 'cloud': 'Cloud', 'ai': 'AI', 'game': 'Game'}
MEANINGS = {'smart': '灵感', 'auto': '自动循环', 'direct': '直达', 'proxy': '穿梭', 'fallback': '备用路径',
            'balance': '平衡', 'shield': '守护', 'speed': '疾行', 'search': '探寻', 'download': '接收',
            'upload': '发送', 'cloud': '云端', 'ai': '智能洞察', 'game': '游玩'}
ORIGINALS = ['astrology', 'astronomy', 'brightstar1', 'brightstar2', 'crystal',
             'magic', 'magiccard', 'magicsun', 'star', 'stars']
RAW = 'https://raw.githubusercontent.com/lucking7/H.F./main/signal'

def main() -> None:
    source = HERE / 'source'
    source.mkdir(exist_ok=True)
    artwork = build_art()
    for slug, ((scale, dx, dy), shape) in artwork.items():
        transform = (
            f"translate({f(128 + dx)} {f(125 + dy)}) "
            f"scale({f(scale)}) translate(-128 -125)"
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 256 256" '
            f'role="img" aria-label="{TITLES[slug]}">{BASE}<g transform="{transform}">{shape}</g></svg>\n'
        )
        (source / f'{slug}.svg').write_text(svg, encoding='utf-8')

    index = {
        'name': "LUCK's 墨线手绘图标",
        'description': '10 preserved original ink drawings plus 14 new organic ink-style drawings. Original PNGs are unchanged.',
        'icons': [{'name': slug, 'url': f'{RAW}/{slug}.png'} for slug in ORIGINALS]
        + [{'name': TITLES[slug], 'url': f'{RAW}/ink/1024/{slug}.png'} for slug in artwork],
    }
    (ROOT / 'UI-Handdrawn-Ink.json').write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )

    manifest = {
        'originals': ORIGINALS,
        'extensions': [
            {'slug': slug, 'name': TITLES[slug], 'meaning': MEANINGS[slug]}
            for slug in artwork
        ],
    }
    (HERE / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    print(f'{len(artwork)} authored ink drawings; {len(ORIGINALS) + len(artwork)}-item collection')


if __name__ == '__main__':
    main()
