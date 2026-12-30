# Pocket Plot sample

The en-US example targets US herb growers checking their watering during a single session. The list in PocketPlot.swift shows Basil, Mint and Rosemary. Tapping a row toggles its state. Reopening after termination resets it. The screenshot was captured from this app on an iPhone 16 Pro simulator with iOS 18.6.

The draft “A smarter garden companion” could describe many apps. “Track which herbs you watered” names the task and matches the visible list. The promotional text adds a kitchen scenario. The description explains how to change or undo a mark. Keyword candidates describe the plants and task. Their popularity is unmeasured.

Review the subtitle and screenshot together. Check the real list at thumbnail size and the support and privacy destinations before using a listing. The example is a local demonstration. The source icon uses four original geometric marks. No public store URLs have been assigned.

The editable source is source/layout.json. Rendered with compose.py from Release Kit 0.1.0, Pillow 11.3 and the local Arial Bold font. Run from the distribution root:

```sh
.venv/bin/python skills/aze-app-store-listing/scripts/compose.py examples/package/raw/garden.png examples/package/screenshots/en-US/01.png examples/package/source/layout.json "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
```

## Screenshot decisions for en-US, iPhone

| Rank | Outcome | Proof and limits | Why |
| --- | --- | --- | --- |
| 1 | See which herbs you watered | The in-memory set marks Mint and leaves Basil and Rosemary unmarked in the initial state | Resolves the main question before the next pour |
| 2 | Undo an accidental mark | The row button removes an existing entry | Useful recovery action, secondary to checking the list |

| Capture | Grade | What it demonstrates | Decision |
| --- | --- | --- | --- |
| raw/garden.png, iPhone 16 Pro, en-US, 1206 × 2622 | A | Mixed states on a single list | Slot 1, “See which herbs you watered” |
| Undo after tapping Mint | C, missing | The existing image alone cannot show the transition | Omit the second slot. For a future comparison, launch the same demo in en-US on iPhone 16 Pro, tap Mint once and capture after the row returns to “Mark watered”. |

The mixed state shows the core task without the context of a prior tap. An all-unmarked list would lose that contrast at a small size. Keep just the first slot. No Watch build or Watch capture is claimed.

## Placement artwork

Run from the repository root with the local Python environment.

```sh
.venv/bin/python examples/package/source/artwork.py
.venv/bin/python skills/aze-app-store-listing/scripts/placement_previews.py examples/package/art/header.png examples/package/art/search-results.png examples/package/preview
```

Both language-neutral designs use original shapes. The 3840 × 1646 PNG header repeats the sprig across the wide canvas, with the central group inside the safe area. The 1920 × 1280 PNG search image centers one large sprig and a sun. Each labeled simulation shows the respective central crop. Verify the current overlays separately before adapting this demonstration to a live product.
