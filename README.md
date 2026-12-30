# Aze App Store Listing

[简体中文](README.zh-Hans.md)

## Overview

This [Codex skill](skills/aze-app-store-listing/SKILL.md) uses your app’s implemented features and real UI to prepare an App Store launch or update. Request copy, screenshots or a complete package. It defaults to Simplified Chinese and US English, or you can choose your own languages.

- **Localized listing copy.** The skill preserves the exact app name (store title) you approve for each language. It writes the subtitle, keywords, promotional text and description, plus What’s New for updates.
- **App Store optimization (ASO).** For each market, it identifies likely searches and ranks the benefits that matter to your audience. It explains the keyword choices and recommends what to highlight in the subtitle and first screenshot.
- **Screenshot sets.** It selects real UI captures by language and device, typically producing 3–5 screenshots per language. Each gets a benefit-focused headline and a recommended position in the set. Supported platforms include iPhone, iPad, Apple Watch and macOS.
- **Icons and artwork.** It prepares the app icon and separate designs for the product page header and search results, with safe-area previews for both. Social posters are optional.
- **Offline review and delivery.** It checks field lengths, image dimensions and missing files, then builds an offline review page and ZIP. The package keeps localized text, original captures, editable sources and final exports, with `manifest.json` linking each screenshot to its sources.

## How to use it

Install Python 3.9+ and set `APP_REPO` to your app’s absolute path. Run one block from this repository’s root. Add `.venv-listing/` to your app’s Git ignore list.

**macOS / Linux**

```sh
mkdir -p "${APP_REPO:?Set APP_REPO first}/.agents/skills"
cp -R skills/aze-app-store-listing "$APP_REPO/.agents/skills/"
python3 -m venv "$APP_REPO/.venv-listing"
"$APP_REPO/.venv-listing/bin/python" -m pip install -r skills/aze-app-store-listing/requirements.txt
```

**Windows PowerShell**

```powershell
if (-not $APP_REPO) { throw 'Set $APP_REPO first' }
$Skills = Join-Path $APP_REPO '.agents\skills'
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
Copy-Item -Recurse -Force .\skills\aze-app-store-listing $Skills
python -m venv "$APP_REPO\.venv-listing"
& "$APP_REPO\.venv-listing\Scripts\python.exe" -m pip install -r .\skills\aze-app-store-listing\requirements.txt
```

Building Apple apps and capturing UI automatically require a Mac. On Windows, [import real screenshots and select a font](skills/aze-app-store-listing/references/capture.md#windows) to prepare copy, compose images, validate and package offline.

Open your app project in Codex and try this prompt with your app names and version.

> Use `$aze-app-store-listing` to prepare a bilingual macOS 1.0 launch package. The Simplified Chinese name is 口袋花圃 and the English name is Pocket Plot. Keep the original captures and editable sources. Include an offline review page and a ZIP.

## Results

Double-click `index.html` to compare Chinese and English copy offline, check field lengths and copy individual values.

![Pocket Plot’s bilingual listing with field counters and copy buttons](docs/review.png)

Review screenshots in upload order, switch between originals and final exports, zoom in and download a single image, a set or the entire package.

![Pocket Plot’s Mac screenshots in upload order with preview and download controls](docs/screenshots.png)

[MIT License](LICENSE)
