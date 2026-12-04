# Ink hand-drawn collection

The Ink subscription contains ten decorative PNGs and fourteen original vector drawings. [Subscribe to Ink](../../UI-Handdrawn-Ink.json)

## Artwork

The original PNGs are kept at their existing `signal/` paths. Their Git history records when they entered the repository. The original artists and source pages are still unknown. [Provenance and redesign review](REVIEW.md)

The fourteen drawings share a paper tile and use solid black shapes alongside fine pen strokes. The redraws include a relay arrow through a crescent gate for Proxy, a faceted lightning bolt for Speed, and paired stars and arrows for Download and Upload. The SVGs live in `source/`, with transparent-corner PNGs in `128/` and `1024/`.

![24 ink-style icons](preview.png)

## Rebuild

Run these commands from the repository root. The first writes the SVGs, manifest and dedicated subscription. The second exports the PNGs using `sharp` or `rsvg-convert`. The preview command requires `sharp`.

```sh
python3 signal/ink/scripts/build.py
node signal/ink/scripts/render.cjs
node signal/ink/scripts/preview.cjs
python3 tools/update-ui-index.py
python3 tools/update-all-index.py
```
