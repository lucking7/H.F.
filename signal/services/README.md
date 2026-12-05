# Services

Seven policy-group icons for common service routes: Streaming, Messaging, Download, Game, Speedtest, Block and CDN. Each one takes a [Lucide](https://lucide.dev) glyph, splits its strokes into a main group and an accent group, and sets them as macOS 26 glass on the same gradient plate as the [region symbols](../../flags/regions/README.md). The 144 px PNGs have 7 px of transparent padding on each side for compact lists in Surge.

| Subscriptions | Artwork and editable source |
| --- | --- |
| [1024 px](../../Services.json) · [144 px](../../Services144px.json) | [1024 px PNG](png/) · [144 px PNG](144px/) · [Icon Composer projects](source/) · [Lucide glyphs](lucide/) |

| Icon | Lucide glyph | Main | Accent |
| --- | --- | --- | --- |
| Streaming | `tv`, with an added play triangle | Screen | Antenna and play triangle |
| Messaging | `send` | Paper plane | Fold line |
| Download | `download` | Tray | Arrow |
| Game | `gamepad-2` | Controller | D-pad and buttons |
| Speedtest | `gauge` | Dial | Needle |
| Block | `shield-ban` | Shield | Slash |
| CDN | `network` | Origin and links | Edge nodes |

![Seven service icons](preview.png)

## Rebuild

Run `python3 signal/services/scripts/build.py` from the repository root. It writes the Icon Composer projects, exports the PNGs with Xcode's Icon Composer, and rewrites both subscriptions. Then run `python3 tools/update-all-index.py` to refresh the combined indexes. Glyphs, accent splits and colours are listed at the top of the script.

## License

The glyphs come from Lucide at commit [`2f44fd7`](https://github.com/lucide-icons/lucide/tree/2f44fd7ca3943a86f73de4416ab316c8261eb232/icons) and are used under the ISC License; `tv` and `download` derive from Feather under the MIT License. The full notices are in [lucide/LICENSE](lucide/LICENSE).
