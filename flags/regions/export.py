#!/usr/bin/env python3
"""Export the region symbols and coloured letters with Icon Composer's ictool.

Same ictool call as flags/macos/export.py (macOS, Default rendition, design
generation 26). 1024 px goes to <set>/png. For <set>/144px the icon is
exported at 144 px, resampled to 130 px and centred on a transparent
144 px canvas, which leaves 7 px of padding on each side.

Run from anywhere: python3 flags/regions/export.py [CODE ...] [--set symbols|letters]
"""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SETS = ("symbols", "letters")
INNER, OUTER = 130, 144


def ictool_path():
    developer = Path(subprocess.check_output(["xcode-select", "-p"], text=True).strip())
    tool = developer.parent / "Applications/Icon Composer.app/Contents/Executables/ictool"
    if not tool.is_file():
        raise SystemExit(f"Icon Composer's export tool was not found at {tool}")
    return tool


def render(ictool, project, size, output):
    subprocess.run([
        ictool, project, "--export-image", "--output-file", output,
        "--platform", "macOS", "--rendition", "Default", "--width", str(size),
        "--height", str(size), "--scale", "1", "--design-generation", "26",
    ], check=True, stdout=subprocess.DEVNULL)


def export(ictool, project, base):
    png, small = base / "png", base / "144px"
    png.mkdir(exist_ok=True)
    small.mkdir(exist_ok=True)
    render(ictool, project, 1024, png / f"{project.stem}.png")
    with TemporaryDirectory() as temp:
        raw = Path(temp) / "144.png"
        render(ictool, project, OUTER, raw)
        subprocess.run(["sips", "-z", str(INNER), str(INNER), raw], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["sips", "-p", str(OUTER), str(OUTER), raw, "--out", small / f"{project.stem}.png"],
                       check=True, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codes", nargs="*", help="Codes to export (default: all)")
    parser.add_argument("--set", choices=SETS, action="append", help="Limit to one set")
    args = parser.parse_args()
    ictool = ictool_path()
    for name in args.set or SETS:
        base = ROOT / name
        for project in sorted((base / "source").glob("*.icon")):
            if args.codes and project.stem not in args.codes:
                continue
            export(ictool, project, base)
            print(name, project.stem, flush=True)


if __name__ == "__main__":
    main()
