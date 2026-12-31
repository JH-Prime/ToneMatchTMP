#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
name=ToneMatchTMP-v0.1.27
case "${1:-}" in
  android)
    # Release AOT, disposable development key. Never use as a store build.
    flutter build apk --release --no-pub
    apk="out/$name-Android-test.apk"
    cp build/app/outputs/flutter-apk/app-release.apk "$apk"
    tools="$(find "$ANDROID_HOME/build-tools" -mindepth 1 -maxdepth 1 -type d | sort -V | tail -n1)"
    "$tools/apksigner" verify --verbose --print-certs "$apk"
    "$tools/aapt" dump badging "$apk" > build/badging.txt
    grep -F "package: name='io.github.jhprime.tonematch_tmp'" build/badging.txt
    grep -F "versionName='0.1.27'" build/badging.txt
    grep -E '^(sdkVersion|targetSdkVersion|native-code|uses-permission)' build/badging.txt
    if grep -E '^uses-permission.*(INTERNET|RECORD_AUDIO|READ_EXTERNAL_STORAGE|WRITE_EXTERNAL_STORAGE|READ_MEDIA|MANAGE_EXTERNAL_STORAGE)' build/badging.txt; then
      echo "Unexpected permission" >&2
      exit 1
    fi
    unzip -tq "$apk"
    unzip -Z1 "$apk" > build/apk-entries.txt
    grep -Fx 'lib/arm64-v8a/libapp.so' build/apk-entries.txt
    grep -Fx 'assets/flutter_assets/assets/mark.png' build/apk-entries.txt
    ;;
  ios)
    flutter build ios --release --no-codesign --no-pub
    app=build/ios/iphoneos/Runner.app
    test "$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")" = io.github.jhprime.tonematchTmp
    test "$(plutil -extract CFBundleShortVersionString raw "$app/Info.plist")" = 0.1.27
    test "$(plutil -extract DTPlatformName raw "$app/Info.plist")" = iphoneos
    plutil -extract MinimumOSVersion raw "$app/Info.plist"
    test -x "$app/Runner"
    lipo "$app/Runner" -verify_arch arm64
    lipo "$app/Frameworks/App.framework/App" -verify_arch arm64
    test -f "$app/Frameworks/App.framework/flutter_assets/assets/mark.png"
    test ! -e "$app/embedded.mobileprovision"
    ditto -c -k --keepParent "$app" "out/$name-iOS-unsigned.zip"
    unzip -tq "out/$name-iOS-unsigned.zip"
    ;;
  *) exit 2 ;;
esac
(cd out && shasum -a 256 "$name"-* > SHA256SUMS)
