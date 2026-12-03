# Ink hand-drawn collection

[UI-Handdrawn-Ink.json](../../UI-Handdrawn-Ink.json) contains ten original decorative black-ink images and fourteen new drawings.

## Preserved originals

The original `astrology`, `astronomy`, `brightstar1`, `brightstar2`, `crystal`, `magic`, `magiccard`, `magicsun`, `star` and `stars` PNGs remain byte-identical at `signal/`. They are existing repository assets; no new authorship or vector source is claimed for them.

[本轮复核与前后对照](REVIEW.md)

## Extensions

The fourteen drawings use pure black ink on the same paper tile and drop shadow as the originals. Solid masses come from tapered brush strokes (thick in the middle, pointed at both ends), solid arrowheads and filled starbursts, so their ink weight sits close to the originals with solid areas, such as crystal and magiccard. Each drawing is scaled and shifted so the centre of its outline falls where the originals' does. Download and Upload show a heavy arrow falling into or rising from an open hand, drawn the way magic and magicsun draw hands. Proxy is an arrow passing through a hollow ring around a solid star, and Game is a hand-inked gamepad. Each drawing keeps one or two small decorative stars. The drawings are original SVG artwork, not traced copies of the supplied photographs or regular geometric line icons.

Subjects: Smart, Auto, Direct, Proxy, Fallback, Load Balance, Protection, Speed, Search, Download, Upload, Cloud, AI and Game. New exports are 1024px and 128px with transparent outer corners. The ten old files retain their original sizes and URLs.

![24 ink-style icons](preview.png)

Run `python3 signal/ink/scripts/build.py` to write the fourteen SVGs in `source/`, `manifest.json` and the index. Then run `node signal/ink/scripts/render.cjs` to export the 1024px and 128px PNGs; it uses `sharp` when installed and `rsvg-convert` otherwise. Both render through librsvg and agree within one colour level. `node signal/ink/scripts/preview.cjs` rebuilds `preview.png` and `preview-small.png` and needs `sharp`. Only the fourteen new drawings are regenerated; the original ten raster files are never overwritten by these scripts.
