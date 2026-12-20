#!/bin/bash
# Builds "Kalkulator Pizzy.app" (release) into ./build.
set -euo pipefail
cd "$(dirname "$0")/.."

APP="build/Kalkulator Pizzy.app"
swift build -c release --product PizzaCalculator
BIN="$(swift build -c release --show-bin-path)/PizzaCalculator"

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$BIN" "$APP/Contents/MacOS/PizzaCalculator"
cp Resources/Info.plist "$APP/Contents/Info.plist"

# Icon: SVG -> iconset -> .icns
ICONSET="$(mktemp -d)/AppIcon.iconset"
mkdir -p "$ICONSET"
for s in 16 32 128 256 512; do
    swift scripts/render_icon.swift ../pizza-icon.svg "$ICONSET/icon_${s}x${s}.png" "$s"
    swift scripts/render_icon.swift ../pizza-icon.svg "$ICONSET/icon_${s}x${s}@2x.png" "$((s * 2))"
done
iconutil -c icns "$ICONSET" -o "$APP/Contents/Resources/AppIcon.icns"

cp ../pizza-icon.svg "$APP/Contents/Resources/"
codesign --force --sign - "$APP"
echo "Built: $APP"
