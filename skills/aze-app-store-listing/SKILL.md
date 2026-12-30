---
name: aze-app-store-listing
license: MIT
metadata:
  version: "0.3.1"
description: Prepare a portable offline App Store review and Computer Use package for iPhone, iPad, Apple Watch and macOS including ASO research, copy, ranked benefits, real UI screenshot selection, editable layouts, icons, mandatory product page header and search results artwork, and optional social posters.
---

# Aze App Store Listing

Use when the user invokes `$aze-app-store-listing` or asks for App Store release materials. Default to the current app repository and Simplified Chinese plus US English. The user can also request individual fields or assets.

## Choose the requested scope

Use `copy` for localized metadata and `screenshots` for real captures and editable compositions. Every first release and update requires `full` before sign-off, including both of those scopes, the icon and the two placement images below. Partial tasks can stay focused on the requested fields or assets. A passing partial check never qualifies a release as complete. Include social posters when requested. For a saved package follow the [manifest contract](references/package-format.md). Respect the requested languages, including a single locale. Use Simplified Chinese plus US English as the preset when the user has not chosen.

## Required before every release and update

Under App Store Connect → Product Page Information → Header and Search Results (标题和搜索结果), prepare two independently composed exports. This is an internal release requirement even where Apple makes artwork optional. Recheck [Apple's placement specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications) before production. The 2026-12-29 profile uses these checks, with coordinates measured from the top left.

- [ ] Product page header (标题图) — 3840 × 1646 PNG. Keep the key artwork in the 1646 × 661 rectangle starting at (1097, 493).
- [ ] Search results (搜索结果图) — 3:2 PNG or JPEG, 1920 × 1280 through 3840 × 2560. At maximum size the safe area is 2168 × 1030 starting at (836, 765). Scale it proportionally for smaller exports.

Use the approved visual direction and adapt the composition to each placement. Check the two crops separately at storefront scale including system overlays. Provide both originals and their previews for owner review. Label simulations. Record actual dimensions, format, source, locale coverage and preview checks in evidence.md. If a slot is unavailable, deliver the images and record the placement blocker separately. Screenshots, social posters and a single universal image cannot fulfill the pair. Keep the release incomplete if either export is missing or fails review. Obtain approval before uploading.

## Confirm the App Store names first

Before generating release copy or assets, make sure the user has confirmed the exact App Store display name for each requested locale. For the default package, confirm the Simplified Chinese and US English names. Preserve the approved spelling, casing, punctuation, and spacing. The user may confirm the same name across the requested locales.

Treat names explicitly supplied for this release, already approved in the conversation, or covered by an explicit request to reuse the existing listing as confirmed. When a name is missing, show any credible existing name as a candidate and ask for the missing confirmation in one message. An Xcode target, bundle display name, or repository name can help identify a candidate. A placeholder such as `[中文名]` is missing input. Resolve any overlong name with the user. While confirmation is pending, gather app facts and check specifications. Start release copy and asset production once all requested names are confirmed.

## Work from the actual app

1. Inspect the repository, build targets, branch and uncommitted changes, accepted brand/icon assets, supported devices, release version, URLs, and implemented features. Check the app and backend before claiming accounts, AI, purchases, privacy, or cross-device sync. Mockups and plans are not proof of shipped functionality.
2. Recheck Apple's live specifications before choosing dimensions or text limits. [Apple specifications and links](references/apple-specs.md) are a dated starting point. Inspect the App Store Connect record when useful. Include only device families the submitted app supports.
3. For visual assets, build and run the app when possible. Capture the **real app UI** in each requested language, with representative, non-sensitive sample data and the matching device type. Reuse a prior capture only when it matches the release build. Never invent screens, task counts, reviews, awards, or App Store availability.

On Windows use the [real screenshot import steps](references/capture.md#windows) and a local font covering the requested language. Use the project's listing virtual environment if present. Apple app builds and automated captures require a Mac. Record any unverified build details in evidence.md.

For macOS, verify the Mac target and use the [Mac capture procedure](references/capture.md#macos). For a menu bar, floating or transient UI, trigger the real function first, wait for the intended visible state and capture while it is happening. Record the trigger, timing and outcome. Inspect the entire raw image for desktop or account data before saving it to the package. Avoid showing only preferences when the action itself is the benefit.

## Plan the store listing for each locale

Before drafting store copy or choosing creative, use the [ASO brief](references/aso-brief.md) to establish the release goal, intended audience, main search intent, and strongest verified reason to choose the app in each locale. Use any positioning, voice, or examples the user has approved. When a detail is unspecified, make a grounded assumption and record it in `evidence.md`. Ask only when plausible interpretations would substantially change the deliverable and existing evidence cannot resolve the choice.

Use the brief to coordinate the subtitle, promotional text, description, keywords, first screenshot, and poster. For a targeted revision, start from existing copy and user feedback, and update the requested fields or assets.

## Choose the opening screenshot before rendering

For screenshots and full packages, follow the [selection worksheet](references/screenshot-selection.md). Record the ranked benefits, capture grades and retake instructions for each locale and device. Show the proposed order with one headline and one source capture per slot, explain the lead choice at thumbnail size and flag any gaps. Respect storyboard approval requests before final rendering. Keep original captures unchanged. Use the local [editable layouts](references/screenshot-layout.md) and a font that covers the target language.

## Default deliverables

For a saved kit, create a reviewable local package under `<repo>/release/app-store/<version-or-date>/` unless the user chooses another location. Keep editable composition sources and raw UI captures alongside final exports. Do not change bundle IDs, production data, or live store settings while preparing assets.

- `manifest.json` schema v2 with app information, platforms, chosen sizes, localized copy and URLs, one-based screenshot order, final → raw and editable mappings and relative file paths using [the package format](references/package-format.md).
- Full scope artwork for every locale in `creative_assets.header` and `creative_assets.search_results`, plus `creative_assets.header_preview` and `creative_assets.search_results_preview`. Generate local review images with [placement_previews.py](scripts/placement_previews.py). Missing originals or previews block full validation. Language-neutral artwork may share paths across locales. Include both editable compositions in `editable`.
- One `copy/<locale>.md` per requested language contains ready-to-paste App Information and Version Information, plus poster copy. Read the [listing copy instructions](references/listing-copy.md) before drafting. Include verified support, marketing, and privacy URLs and flag unavailable details for review.
- Full scope icon: reuse an accepted product icon when one exists; otherwise create a reviewable design consistent with the app. Export only the sources for the selected targets. Verify the asset catalog and a build. Do not replace an existing approved icon with an AI approximation.
- App Store screenshots for the selected device families and locales. Use the [capture and import workflow](references/capture.md). Follow the [ASO screenshot sequence and headline-and-device layout](references/screenshot-layout.md), usually 3–5 per locale. If capture is blocked, complete the remaining package and identify the exact missing screenshot.
- Optional standalone poster per requested locale, each **1080 × 1920 px** by default. Adapt the localized ASO message to a single social-sharing asset using the [poster content rules](references/poster-content.md). Save the final poster and editable source. Change the size only for a named channel or an actual App Store creative placement after checking its specifications.
- `evidence.md`: localized ASO briefs, sources and reasons for key copy and creative choices, build and screen evidence for claims, dimensions, validation results, and unresolved store fields such as privacy declarations, age rating, China compliance, and review-account access. Record unknowns; never invent legal or account details.

The user does **not** need to supply screenshots before invoking this skill. First try to build and capture the app, then inspect usable release-matching captures already in the project. Ask for screenshots only if the app cannot be run or accessed and no trustworthy captures exist. Ask for other decisions only when a missing input prevents progress. Use the project for the remaining evidence.

## Build the offline delivery

For every saved scope keep the working package intact, then generate a fresh portable folder using the [v2 contract and commands](references/package-format.md). Include the localized ASO rationale in `locales[locale].aso`, all known paste-ready text in the manifest and verbatim localized Markdown, and unresolved decisions in `pending`. Keep passwords, review logins, personal contact data, private desktop captures, absolute host paths and unrelated project files out of every deliverable including evidence and source files.

Set SKILL to this skill directory, PACKAGE to the working folder and DELIVERY to a new sibling directory. Use Python with requirements.txt installed.

```sh
python -IB "$SKILL/scripts/validate_release.py" "$PACKAGE/manifest.json"
python -IB "$SKILL/scripts/build_review.py" "$PACKAGE/manifest.json" "$DELIVERY"
```

Exit 2 keeps a reviewable draft with pending items. Exit 1 blocks delivery generation. Fix errors or report the exact incomplete items and preserve the working draft. Never downgrade a requested full package to obtain a pass. Rebuild after any change. Open `index.html` via file:// in a moved copy, check text and both languages side by side, inspect originals, finals, simulated placements, icons and the checklist. Check a single download, ordered screenshot ZIP and full ZIP. The HTML is a snapshot. Give Computer Use the portable folder and `manifest.json` for field values and ordered final paths, never the rendered page as its sole source.

## Finish and verify

Review store copy against the [writing and review checks](references/listing-copy.md). For each saved scope, run the adjacent `scripts/validate_release.py` against `<package>/manifest.json` with Python 3.9+ and the image dependencies in `requirements.txt` for visual scopes. Report ERROR, REVIEW, and PENDING separately. When creating images, inspect **every** final image visually at full size and thumbnail size, and compare localizations when multiple were requested. Check clipping, frame alignment, status bars, brand consistency, legibility, and factual accuracy. Preview the first screenshot on its own and the opening sequence at storefront size. Check that each poster communicates its main benefit at a glance on a phone. A passing file check alone is insufficient.

Return clickable paths to the portable index.html, manifest.json, downloads/release.zip and supporting files and a short list of missing items. Package preparation does not authorize uploading to App Store Connect, submitting for review, publishing, or changing live store information. Require separate explicit authorization for store edits and uploads. Leave Submit for Review and Publish to the owner.
