# Portable release package v2

Place manifest.json and evidence.md at the package root. Use UTF-8, paths relative to that root, and one locale object per requested language. The copy file includes the verbatim values from the manifest, with headings outside paste-ready text.

```json
{
  "schema_version": 2,
  "scope": "copy",
  "release_type": "first",
  "locales": {
    "en-US": {
      "copy_file": "copy/en-US.md",
      "name": "Pocket Plot",
      "subtitle": "Track which herbs you watered",
      "promotional_text": "Check your list before watering the basil.",
      "description": "Tap a herb to mark it as watered during this session.",
      "keywords": "basil,mint,rosemary"
    }
  }
}
```

## Fields and source mapping

- Use explicit `scope` and `release_type`. For a full release include top-level `app` with text values `version`, `bundle_id`, `primary_category` and `copyright`. Missing values appear as pending. Include verified `build`, `sku`, `primary_language`, `secondary_category`, `price`, `availability`, `apple_id` and non-sensitive `review_notes` (4000 UTF-8 bytes) when applicable. Record unresolved store decisions in `pending`. Never include credentials or private contacts.
- Each locale has paste-ready fields, plus a concise plain-text `aso` rationale for the collapsible review section. Keep detailed evidence separately. For copy/full add `copy_file` exactly `copy/<locale>.md`, `privacy_url`, `support_url` and optional `marketing_url`. Include each supplied URL verbatim in that Markdown file. Missing support and privacy URLs are pending in v2. Check destinations manually.
- For screenshots/full use only `iphone`, `ipad`, `watch`, `macos` platform keys. Inside each locale keep `screenshots` as ordered arrays of upload paths and add matching `screenshot_sources` arrays. Order starts at 1. Every raw and editable mapping must refer to a listed source. Include extra supporting files in editable. A locale fragment for one Mac slot follows.

```json
{
  "screenshots": {"macos": ["screenshots/en-US/macos/01.png"]},
  "raw": ["raw/en-US-01.png"],
  "editable": ["source/en-US-01.json", "source/artwork.py"],
  "screenshot_sources": {
    "macos": [
      {"order": 1, "raw": "raw/en-US-01.png", "editable": "source/en-US-01.json", "final": "screenshots/en-US/macos/01.png"}
    ]
  }
}
```

- All scopes require evidence.md. List outstanding checks in the optional top-level `pending` array as human-readable strings. List exactly which requested items are missing.
- Copy and full require copy/<locale>.md. For release_type update also provide whats_new. Include verified store URLs in the localized file and record missing URLs and claim sources in evidence.
- Screenshots and full add top-level platforms and sizes, e.g. `["iphone"]` and `{"iphone":[1206,2622]}`. For each locale add screenshots, e.g. `{"iphone":["screenshots/en-US/01.png"]}`, plus nonempty raw and editable lists of source paths. Keep the original capture and layout inputs together so another developer can reproduce the export.
- Full adds icons for each selected target, e.g. `{"ios":{"file":"icons/ios.png","size":[1024,1024]}}`. iPhone and iPad share the ios target. Watch uses watch. Mac uses macos, e.g. `{"macos":{"file":"icons/macos.png","size":[1024,1024]}}`. Optional posters add sizes.poster, each locale's poster path and poster_copy object with headline, subheadline, 1–3 highlights and optional cta. Preserve poster composition sources in editable.
- Every full package, first release or update, requires a `creative_assets` object inside each locale. For example, `{"header":"art/header.png","search_results":"art/search-results.png","header_preview":"preview/header.png","search_results_preview":"preview/search-results.png"}`. Reuse these paths across locales when the pair is language-neutral. Include both design sources in `editable`, deliver separate crop previews and log the checks in evidence.md. See the [placement requirements](../SKILL.md#required-before-every-release-and-update). Social posters remain optional. A screenshot-only or copy-only pass covers only that partial task.
- The validator also accepts legacy unversioned and v1 manifests. Upgrade a working copy to v2 for portable delivery. Inspect the actual originals before mapping them. Never infer their correspondence from unrelated filename order.
- Exit 0 means automated checks passed. Exit 1 reports invalid or missing items. Exit 2 reports outstanding checks when automated checks passed. REVIEW items always require human judgment. Keep usable draft files when a required artifact is missing. Scope denotes what was requested.

## Delivery and Computer Use

Choose a new output folder outside your working tree of assets. With SKILL set to this skill directory, run from the package directory.

```sh
python -IB "$SKILL/scripts/validate_release.py" manifest.json
python -IB "$SKILL/scripts/build_review.py" manifest.json ../review-01
```

The second command validates again, copies only checked inputs, builds the offline page and group ZIPs for each locale, platform and original/final set, checks archive integrity and revalidates the extracted full archive. Exit 1 blocks generation. Exit 2 retains the marked draft. Preserve all subfolders. The generated downloads directory contains ZIPs and lazy local byte data for browsers that ignore file:// download attributes. The full ZIP includes the page, assets, inputs and group downloads. Its page marks the package as already extracted to avoid recursive ZIPs. Open only trusted deliveries. Allow extra disk space for generated copies.

Keep paths relative and canonical, using slash separators and regular files. No symlinks, hidden components, parent traversal, URLs as filenames or reserved top-level index.html, downloads or manifest.json as assets. Restrict the manifest, evidence and sources themselves to intended, non-sensitive content. Rebuild into a fresh folder after changes. Never edit the snapshot in place.

For authorized form filling read manifest.json in the delivery folder, verify app, version, requested store locale and platform. Use localized values as written and the Markdown as a cross-check. Resolve each ordered final path from that manifest's directory. Use only `screenshots[platform]` for screenshot upload, `creative_assets.header` and `creative_assets.search_results` for their respective slots if available. Never upload simulations, raw captures, source files, ZIPs or posters as screenshots. Flag any missing or inconsistent slot. Keep form entry, upload, owner submission and owner publication separate.

## Review sheets

Run from the package directory with SKILL set to the installed skill's absolute directory.

```sh
python "$SKILL/scripts/placement_previews.py" art/header.png art/search-results.png preview
python "$SKILL/scripts/validate_release.py" manifest.json
```

The local helper writes preview/header.png and preview/search-results.png. Use a separate preview directory per localized pair if the artwork changes. Each sheet marks the safe rectangle on a reduced image and shows a small detail crop. These simulations omit system overlays. Check the current placement templates and actual UI separately. The validator checks the four files for decodability, opaque still format and exact duplicates within a locale. It checks placement dimensions on the originals. Preview content, currentness, safe areas, optional poster design and screenshot-to-benefit matches need human review. Rebuild the previews after artwork changes.
