# App Store screenshots

## Screenshot sequence for ASO

[Apple’s product page guidance](https://developer.apple.com/app-store/product-page/) explains that search can show the first one to three screenshots depending on orientation when no app preview is available. Compose the first screenshot to work on its own. Preview the opening group at search-result size as well as on the product page.

1. Show the core outcome immediately. Pair one short, concrete benefit headline with the real screen that demonstrates it.
2. Show the action that produces that outcome or the interaction that makes the app distinctive.
3. Show the next reason to download, such as a second verified use case or a capability that matters to the intended audience.
4. Add later screenshots when they answer a distinct question or show another meaningful use case.

Adapt the sequence to the product and device. Match each headline to the screen it describes. For each locale, use the audience’s own terms where they read naturally, and choose examples, units, and date formats that fit. Capture the real localized UI. If that UI is unavailable, record the limitation and identify the capture needed.

For a requested A/B test, define one variable, such as the first screenshot headline or the order of the opening screenshots. Where Apple supports it, use [Product Page Optimization](https://developer.apple.com/help/app-store-connect/create-product-page-optimization-tests/overview-of-product-page-optimization) to evaluate download conversion. Check eligibility for the submitted platform and listing, including Apple’s exclusion of Apple Watch product pages.

## Default art direction

The default editable layout uses **large branded background + large headline + centered device showing the real app**. Treat these proportions as a starting point and refine around the app's content and device:

- Full-bleed background: use the app's established palette and one restrained graphic accent. Give localized exports the same visual identity.
- Top 25–30%: product mark or short label, one clear benefit headline (usually one or two lines), optional short supporting line. Set each language separately so line breaks are intentional. Avoid tiny copy and text near the crop edge.
- Middle/lower 65–75%: large, centered phone frame, with a real simulator or device capture inside it. Use an Apple Watch frame for Watch screenshots and an iPad frame for iPad screenshots. The frame may approach the bottom edge, but the UI's key action or result should stay visible.
- Show the app in use in a majority of each device’s screenshots. Use distinct real states and keep each screenshot understandable when viewed on its own.
- Check at thumbnail size. If the app UI is unreadable, enlarge the device or simplify the surrounding copy. If a frame hides controls or makes the device look like a different platform, correct it.
- Keep presentation honest: status bar, language, data, and version should match the shipped build. Use seeded demo data and remove personal information from every capture. Do not add Apple logos, fake ratings, fake App Store badges, or unimplemented UI.

Keep an editable source for each design family (for example HTML/CSS, SVG, Figma, or another source the current tools can edit), raw app captures, and final opaque PNG/JPEG exports. Verify the final export dimensions from the manifest.

## Rebuild locally

Run from the installed skill directory. Copy the preset into your package, set real file paths, and replace all example text with approved claims. The Watch preset is a layout demonstration. It implies no Watch support in the iPhone demo.

```sh
cp assets/watch-layout.json "$PACKAGE/watch.json"
# Edit watch.json before rendering.
python scripts/compose.py "$RAW_WATCH" "$PACKAGE/watch-final.png" "$PACKAGE/watch.json" "$FONT"
```

The Watch layout preserves native output dimensions and scales the entire raw image uniformly. It draws a rounded case and crown outside the UI. Adjust headline, optional subheadline, font_index for font collections, screen_top, screen_width, type sizes and colors in JSON. Inspect the outer corners and smallest controls. For the phone layout use assets/screenshot-layout.json. Keep each layout, command, font name, raw input and script version with the delivery. Rebuild from a copy and compare before finalizing.

## Mac layout

For `macos`, use the [editable landscape template](../assets/macos-layout.json). Set `canvas` to the selected supported width and height, normally 2880 × 1800. Set each locale's headline, font index, margins and palette individually. Compose with the same command as above using the Mac JSON. Preserve the actual Mac UI and its aspect ratio. The renderer composites transparent window edges on the selected background and fits the full view without cropping. Retake at higher resolution or simplify the composition when a window becomes illegible. Avoid phone or Watch frames. Review the real action at full size and as a thumbnail.
