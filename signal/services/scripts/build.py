#!/usr/bin/env python3
"""Build the Services collection from Lucide glyphs in the macOS 26 style.

Each icon takes one Lucide glyph from ../lucide/, splits its strokes into a
main group and an accent group, and writes an Icon Composer project to
../source/. The plate and glass settings match flags/regions. Exports use the
same ictool call as flags/regions/export.py: 1024 px to ../png/, and 144 px
resampled to 130 px on a transparent 144 px canvas to ../144px/. Finally the
Services.json and Services144px.json indexes are rewritten.

Run from anywhere: python3 signal/services/scripts/build.py [--no-export]
Then run python3 tools/update-all-index.py to refresh the combined indexes.
"""

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]
RAW = 'https://raw.githubusercontent.com/lucking7/H.F./main/'
SVG_NS = '{http://www.w3.org/2000/svg}'
INNER, OUTER = 130, 144
SCALE = 30            # 24-unit Lucide grid -> 720 px, close to the region symbols
STROKE = 2.6          # Lucide draws at 2; heavier strokes hold up at 144 px
SLATE = '#33404F'

# slug, display name, Lucide glyph, indexes of accent elements, extra accent
# elements (in the 24-unit grid), main colour, accent colour
ICONS = [
    ('streaming', 'Streaming', 'tv', [0],
     ['<path d="M10 11.6v5.8l4.9-2.9z" fill="currentColor" stroke="currentColor" stroke-width="1.2"/>'],
     SLATE, '#E2483D'),
    ('messaging', 'Messaging', 'send', [1], [], '#2E9BDA', '#1B5F94'),
    ('download', 'Download', 'download', [0, 2], [], SLATE, '#2E9E5B'),
    ('game', 'Game', 'gamepad-2', [0, 1, 2, 3], [], '#6D55CF', '#F0A030'),
    ('speedtest', 'Speedtest', 'gauge', [0], [], SLATE, '#F05A28'),
    ('block', 'Block', 'shield-ban', [1], [], SLATE, '#D93A2F'),
    ('cdn', 'CDN', 'network', [0, 1], [], SLATE, '#0E9AA7'),
]

PLATE = [
    {'value': {'linear-gradient': [
        'srgb:0.99215686,0.99607843,0.99215686,1.00000000',
        'srgb:0.81568627,0.83137255,0.81176471,1.00000000']}},
    {'appearance': 'dark', 'value': {'linear-gradient': [
        'srgb:0.25490196,0.26274510,0.25490196,1.00000000',
        'srgb:0.12156863,0.12941176,0.12549020,1.00000000']}},
]


def shade(hex_colour, factor):
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    if factor >= 1:
        r, g, b = (round(c + (255 - c) * (factor - 1)) for c in (r, g, b))
    else:
        r, g, b = (round(c * factor) for c in (r, g, b))
    return f'#{r:02X}{g:02X}{b:02X}'


def lucide_elements(glyph):
    root = ET.parse(HERE / 'lucide' / f'{glyph}.svg').getroot()
    elements = []
    for child in root:
        tag = child.tag.replace(SVG_NS, '')
        attrs = ''.join(f' {k}="{v}"' for k, v in child.attrib.items())
        elements.append(f'<{tag}{attrs}/>')
    return elements


def layer_svg(slug, part, colour, elements):
    gradient = f'{slug}-{part}'
    offset = 512 - 12 * SCALE
    body = ''.join(elements).replace('currentColor', f'url(#{gradient})')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">'
        f'<defs><linearGradient id="{gradient}" gradientUnits="userSpaceOnUse" x1="0" y1="1" x2="0" y2="23">'
        f'<stop offset="0" stop-color="{shade(colour, 1.12)}"/><stop offset=".55" stop-color="{colour}"/>'
        f'<stop offset="1" stop-color="{shade(colour, 0.76)}"/></linearGradient></defs>'
        f'<g transform="translate({offset} {offset}) scale({SCALE})" fill="none" stroke="url(#{gradient})" '
        f'stroke-width="{STROKE}" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n'
    )


def group(name, image):
    return {
        'name': name,
        'layers': [{'name': image.removesuffix('.svg'), 'image-name': image, 'glass': True}],
        'lighting': 'individual',
        'specular': True,
        'shadow': {'kind': 'neutral', 'opacity': 0.8},
        'translucency': {'enabled': False, 'value': 0.5},
    }


def write_project(slug, glyph, accent_indexes, extra, main_colour, accent_colour):
    elements = lucide_elements(glyph)
    accent = [e for i, e in enumerate(elements) if i in accent_indexes] + extra
    main = [e for i, e in enumerate(elements) if i not in accent_indexes]
    project = HERE / 'source' / f'{slug}.icon'
    assets = project / 'Assets'
    assets.mkdir(parents=True, exist_ok=True)
    (assets / 'main.svg').write_text(layer_svg(slug, 'main', main_colour, main), encoding='utf-8')
    (assets / 'accent.svg').write_text(layer_svg(slug, 'accent', accent_colour, accent), encoding='utf-8')
    manifest = {
        'fill-specializations': PLATE,
        # Icon Composer lists groups front to back.
        'groups': [group('Accent', 'accent.svg'), group('Main', 'main.svg')],
        'supported-platforms': {'squares': ['macOS']},
    }
    (project / 'icon.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return project


def ictool_path():
    developer = Path(subprocess.check_output(['xcode-select', '-p'], text=True).strip())
    tool = developer.parent / 'Applications/Icon Composer.app/Contents/Executables/ictool'
    if not tool.is_file():
        raise SystemExit(f"Icon Composer's export tool was not found at {tool}")
    return tool


def render(ictool, project, size, output):
    subprocess.run([
        ictool, project, '--export-image', '--output-file', output,
        '--platform', 'macOS', '--rendition', 'Default', '--width', str(size),
        '--height', str(size), '--scale', '1', '--design-generation', '26',
    ], check=True, stdout=subprocess.DEVNULL)


def export(ictool, project):
    png, small = HERE / 'png', HERE / '144px'
    png.mkdir(exist_ok=True)
    small.mkdir(exist_ok=True)
    render(ictool, project, 1024, png / f'{project.stem}.png')
    with TemporaryDirectory() as temp:
        raw = Path(temp) / '144.png'
        render(ictool, project, OUTER, raw)
        subprocess.run(['sips', '-z', str(INNER), str(INNER), raw], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['sips', '-p', str(OUTER), str(OUTER), raw, '--out', small / f'{project.stem}.png'],
                       check=True, stdout=subprocess.DEVNULL)


def write_index(filename, title, folder):
    icons = [{'name': name, 'url': f'{RAW}signal/services/{folder}/{slug}.png'} for slug, name, *_ in ICONS]
    catalog = {
        'name': title,
        'description': 'Service icons for policy groups, drawn from Lucide glyphs (ISC) in the macOS 26 style.',
        'icons': icons,
    }
    (REPO / filename).write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-export', action='store_true', help='Write the projects and indexes only')
    args = parser.parse_args()
    ictool = None if args.no_export else ictool_path()
    for slug, _, glyph, accent, extra, main_colour, accent_colour in ICONS:
        project = write_project(slug, glyph, accent, extra, main_colour, accent_colour)
        if ictool:
            export(ictool, project)
        print(slug, flush=True)
    write_index('Services.json', "LUCK's 服务图标 · 1024px", 'png')
    write_index('Services144px.json', "LUCK's 服务图标 · 144px", '144px')


if __name__ == '__main__':
    main()
