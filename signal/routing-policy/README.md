# Network policy group icons

Five network groups drawn in tapered brush ink on pale tinted glass. The glass is a macOS-style rounded square with a soft white sheen along the top and a thin, even rim; each group has its own tint. Use the [1024px index](../../Routing-Policy.json) or the [144px index](../../Routing-Policy144px.json).

![Proxy, Star, Smart, Ponte, and AI icons](preview.png)

[Previous and current icons at large size and at 32px](comparison.png).

| Icon | Motif | PNG | Editable source |
| --- | --- | --- | --- |
| Proxy | Traffic entering a relay ring and leaving it at a new angle with an arrow | [1024px](1024/proxy.png) · [144px](144/proxy.png) | [SVG](source/proxy.svg) |
| Star | One hollow four-point star with a filled satellite | [1024px](1024/star.png) · [144px](144/star.png) | [SVG](source/star.svg) |
| Smart | One input fanning into three routes; the heavy chosen route ends in an arrow, the other two taper away | [1024px](1024/smart.png) · [144px](144/smart.png) | [SVG](source/smart.svg) |
| Ponte | A humpback bridge: a heavy arch, a deck following it, two short posts and water below | [1024px](1024/ponte.png) · [144px](144/ponte.png) | [SVG](source/ponte.svg) |
| AI | A feed-forward neural network on lavender glass. Nine tapered ink connections link two input rings, three hidden nodes, and one output ring. | [1024px](1024/ai.png) · [144px](144/ai.png) | [SVG](source/ai.svg) |

All five marks come from one brush model in `scripts/build.py`: a centre line with a width profile that tapers at both ends, so the icons share stroke weight and optical size. Run `python3 signal/routing-policy/scripts/build.py` to rewrite `source/` and export `1024/` and `144/` with `rsvg-convert`. In the 144px files the tile fills pixels 6 to 137 across and 7 to 138 down; the rest is transparent margin.
