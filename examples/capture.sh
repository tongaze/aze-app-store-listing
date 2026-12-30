#!/bin/bash
# Usage: capture.sh DEVICE_UDID NEW_OUTPUT_DIRECTORY
set -euo pipefail
device=${1:?Pass an iPhone simulator UDID}
output=${2:?Pass a new output directory}
here=$(cd "$(dirname "$0")" && pwd)
mkdir "$output"
output=$(cd "$output" && pwd)
xcrun simctl bootstatus "$device" -b
xcodebuild -quiet -project "$here/PocketPlot/PocketPlot.xcodeproj" -scheme PocketPlot \
  -destination "id=$device" -derivedDataPath "$output/build" CODE_SIGNING_ALLOWED=NO build
xcrun simctl install "$device" "$output/build/Build/Products/Debug-iphonesimulator/PocketPlot.app"
xcrun simctl launch --terminate-running-process "$device" org.example.releasekit.pocketplot -AppleLanguages '(en)' -AppleLocale en_US
sleep 3
xcrun simctl io "$device" screenshot "$output/garden.png"
