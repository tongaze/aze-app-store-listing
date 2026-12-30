# Apple specifications to recheck at each release

Screenshot profiles, placements, icon layout and listing fields checked 2026-12-29. Apple can change accepted sizes, required devices, and App Store Connect fields. Reopen these sources when using the skill.

## Screenshots

- [Apple screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications): 1–10 PNG/JPEG screenshots per device size; no alpha/transparency. Currently required: at least one iPhone Dynamic Island **medium** screenshot; 13-inch iPad screenshot if the app supports iPadOS; an Apple Watch screenshot for Watch apps. App Store Connect can scale a supplied high-resolution screenshot for smaller sizes.
- **Mac apps require Mac screenshots.** Use landscape **1280 × 800**, **1440 × 900**, **2560 × 1600** or **2880 × 1800 px**. The kit defaults to the largest size. A window's native dimensions may differ. Keep those raw pixels separate from the opaque upload canvas. See the Mac section of [Apple screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/).
- Accepted iPhone Dynamic Island medium portrait examples: **1206 × 2622** or **1179 × 2556 px**. Pick one accepted size and use the same size across the requested locales. Recheck new-device requirements, including iPhone Duo.
- Accepted 13-inch iPad portrait examples: **2064 × 2752** or **2048 × 2732 px**. Produce these only if the submitted app supports iPadOS.
- Current Apple Watch examples: **422 × 514** (Ultra 4/3), **410 × 502** (Ultra 2/Ultra), **416 × 496** (Series 12/11/10), **396 × 484** (Series 9/8/7), **368 × 448** (Series 6/5/4/SE), **312 × 390** (Series 3/2/1). Use one accepted Watch size consistently across localizations.
- [Screenshot review guidance](https://developer.apple.com/help/app-review/guideline-reference/2-3-3-screenshots/): more than half the screenshots for each device type must show the app in use. Headlines, backgrounds, and device frames are allowed when they accurately present the shipped UI.
- [Upload and localization guidance](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/): localize each set. App previews are separate, optional video assets.

## Icons and text

- [Xcode app icon setup](https://developer.apple.com/documentation/xcode/configuring-your-app-icon): iOS/iPadOS/watchOS asset catalogs can derive variants from a **1024 × 1024 px** source. Verify each target's image well and build. Apple's current [icon guidance](https://developer.apple.com/design/human-interface-guidelines/app-icons) also describes a **1088 × 1088 px** layout for layered watchOS icons; this does not universally replace an existing single-size Watch asset.
- For Mac, use a 1024 × 1024 review PNG matching the app's accepted icon ([Apple icon layout](https://developer.apple.com/design/human-interface-guidelines/app-icons)). Keep Mac alpha where appropriate. Verify the actual catalog or Icon Composer file and build separately. This local reference image does not replace the app's compiled icon.
- [App information](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information): localized name **2–30 characters**, subtitle max **30 characters**. For macOS match the primary category to Xcode. Supply a privacy policy URL for iOS and macOS.
- [Platform version information](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information): promotional text max **170 characters**, plain-text description max **4000 characters**, keywords max **100 UTF-8 bytes**, and “What’s New” max **4000 characters** for updates. Supply a support URL with contact information. Review notes allow **4000 bytes**. Arrange any required login separately. Never save secrets in this package.

## Placement graphics

[Apple creative asset specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications/) list 3840 × 1646 PNG for the product page header and 3:2 PNG/JPEG at 1920 × 1280 through 3840 × 2560 for search results. Apple also documents a universal option. This kit requires separate designs and previews for every full package, including Mac. Confirm which slots the specific listing actually exposes. Simulations make no availability claims.

## Posters

The default **1080 × 1920 px** localized posters are a social-sharing preset, **not** a required App Store product-page size. For an actual App Store creative placement, inspect its current [asset guidance](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-your-app-store-assets) and use that placement's specifications. Do not label a social poster as an App Store screenshot.
