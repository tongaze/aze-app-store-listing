# Real capture and import

To build Apple apps or capture automatically, use a Mac with full Xcode and the relevant simulator runtime. For [Windows](capture.md#windows), import existing captures. For simulators inspect `xcodebuild -list` and `xcrun simctl list devices available`. Select the requested target, language, and a specific simulator UDID. Use non-sensitive demo data. The distribution repository includes a runnable Pocket Plot project and a capture script under examples/.

Build with xcodebuild for that simulator, boot it, install and launch the selected app with its language and locale, navigate to the real workflow, and use `xcrun simctl io "$DEVICE_UDID" screenshot "$OUTPUT"`. Inspect the capture for the correct language, scene and data. For Xcode installations outside the active developer directory, set DEVELOPER_DIR for the current shell.

To import, copy the original PNG/JPEG to raw/ and record its device, locale, app version and screen in evidence.md. Keep the original aspect ratio. The phone, tablet and Watch layouts preserve native dimensions. Use a capture at the desired primary-display resolution with that renderer. Compose it with `python scripts/compose.py RAW FINAL assets/screenshot-layout.json FONT`; copy the layout into the package and edit headline, line breaks, font size, frame, margins and color. Use a licensed font covering the selected language. Record its name, renderer version and command. Other editable composition tools are supported.

If a login, missing runtime, unsupported device or physical wrist gesture blocks capture, use an existing version-matched real screenshot or ask for that screen. Record the missing state and deliver the remaining files. Confirm Watch gestures on hardware when claiming observed physical behavior.

## Windows

Use an original PNG or JPEG from the matching release on an Apple device or Mac. Check the build, language, device, visible state and privacy before importing. If the capture is missing, request that specific screen and keep the other work moving. Leave unverified claims pending.

After PowerShell installation, set `$APP_REPO` to the app directory, `$Capture` to the real screenshot file and `$Package` to a new working folder, all as absolute paths. This example targets an English iPhone screenshot. Adapt the locale, platform, slot and template for other inputs. The two copy operations refuse to replace files.

```powershell
$Skill = Join-Path $APP_REPO '.agents\skills\aze-app-store-listing'
$Python = Join-Path $APP_REPO '.venv-listing\Scripts\python.exe'
$Font = Join-Path $env:WINDIR 'Fonts\arialbd.ttf'
if (-not (Test-Path -LiteralPath $Font -PathType Leaf)) { throw 'Choose an installed font file' }
$Raw = Join-Path $Package ("raw\en-US-01" + [IO.Path]::GetExtension($Capture))
$Layout = Join-Path $Package 'source\en-US-01.json'
$Final = Join-Path $Package 'screenshots\en-US\iphone\01.png'
[IO.Directory]::CreateDirectory("$Package\raw") | Out-Null
[IO.Directory]::CreateDirectory("$Package\source") | Out-Null
[IO.File]::Copy($Capture, $Raw)
[IO.File]::Copy("$Skill\assets\screenshot-layout.json", $Layout)
```

Edit the copied JSON headline and layout in UTF-8 before rendering. For Simplified Chinese try `$Font = Join-Path $env:WINDIR 'Fonts\msyh.ttc'` if installed, or supply a licensed font file covering the language. Use `font_index` for a collection. Check output for missing glyphs. Keep font files out of the package.

```powershell
& $Python -IB "$Skill\scripts\compose.py" $Raw $Final $Layout $Font
```

Write the capture details and font name in `evidence.md`. Map the raw, layout and final in [manifest.json](package-format.md#fields-and-source-mapping) with relative forward slashes, for example `raw/en-US-01.png`. After completing the package, run the checks and build to a new sibling folder.

```powershell
& $Python -IB "$Skill\scripts\validate_release.py" "$Package\manifest.json"
if ($LASTEXITCODE -in 0,2) {
    & $Python -IB "$Skill\scripts\build_review.py" "$Package\manifest.json" "$Package-review"
}
```

## macOS

1. Verify the shipping Mac scheme, version, bundle ID, icon catalog or Icon Composer document and primary category in Xcode. Use the matching Mac build with the intended language and a clean, non-sensitive test session. The simulator capture command above is for mobile targets.
2. Navigate to a real task. For menu extras and floating actions, open the relevant panel, click the actual preview/action button, then time a capture for the visible action. For a short-lived overlay prepare a delay or burst ahead of the click. Check the captured frame includes the subject, any separate overlay window and enough context to explain it. A settings panel alone seldom proves the action.
3. Prefer a scoped capture of the app's own window (for example `screencapture -x -o -l "$WINDOW_ID" "$RAW"` with a verified app window ID). For multiple windows use a clean desktop region containing just the demonstration. Never collect unrelated windows, notifications, account names, or personal files. With known app internals, a capture of the real running view is also suitable when it includes the entire intended state. Inspect at native size. Retake a contaminated or missed shot. If access is unavailable, record a blocker and use a matching clean capture if one exists.
4. Preserve each original under raw/ unchanged, including its native dimensions, scale and any alpha. Log build, locale, workflow, precise trigger and delay, window/region, pixel size and grade. Use [the Mac layout](screenshot-layout.md#mac-layout) for opaque landscape finals. Verify every visible UI state and the ASO order. Keep original, design and final in distinct files.
