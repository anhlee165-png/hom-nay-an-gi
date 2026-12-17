#!/usr/bin/env bash
# Build APK (cài thử) + AAB (nộp CH Play) cho app Máy Tính Đời Sống. Chạy trên VPS: bash tools/build-android.sh
# Khoá ký upload: /root/boss/secrets/maytinh-upload.jks (+ .pass). MẤT KHOÁ = không cập nhật được app trên CH Play (trừ khi dùng Play App Signing reset).
set -euo pipefail
cd "$(dirname "$0")/.."
SEC=/root/boss/secrets; KS=$SEC/maytinh-upload.jks; PASSF=$SEC/maytinh-upload.pass
OUT=${OUT:-/root/apps/maytinh-out}; mkdir -p "$OUT" "$SEC"
if [ -z "${ANDROID_HOME:-}" ]; then for d in /root/Android/Sdk /root/android-sdk /opt/android-sdk /usr/lib/android-sdk /root/Android/sdk; do [ -d "$d" ] && export ANDROID_HOME=$d && break; done; fi
[ -n "${ANDROID_HOME:-}" ] || { echo "Không thấy Android SDK (ANDROID_HOME)"; exit 1; }
export ANDROID_SDK_ROOT=$ANDROID_HOME
if [ ! -f "$KS" ]; then
  openssl rand -hex 16 > "$PASSF"; chmod 600 "$PASSF"
  keytool -genkeypair -keystore "$KS" -alias upload -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$(cat "$PASSF")" -keypass "$(cat "$PASSF")" -dname "CN=AL Group, O=AL Group, L=Ho Chi Minh, C=VN"
  chmod 600 "$KS"; echo "Đã tạo khoá upload mới: $KS"
fi
if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi
npx expo prebuild --platform android --clean --no-install
cat >> android/app/build.gradle <<GRADLE

// Ký bản phát hành bằng khoá upload AL Group (thêm bởi tools/build-android.sh)
android {
  signingConfigs { alupload { storeFile file("$KS"); storePassword "$(cat "$PASSF")"; keyAlias "upload"; keyPassword "$(cat "$PASSF")" } }
  buildTypes { release { signingConfig signingConfigs.alupload } }
}
GRADLE
echo "sdk.dir=$ANDROID_HOME" > android/local.properties
# Chỉ build 2 kiến trúc điện thoại thật (đủ cho CH Play), giới hạn luồng cho VPS đỡ quá tải
sed -i '/^reactNativeArchitectures=/d' android/gradle.properties
printf '\nreactNativeArchitectures=arm64-v8a,armeabi-v7a\norg.gradle.workers.max=2\n' >> android/gradle.properties
VER=$(node -p "require('./app.json').expo.version"); VC=$(node -p "require('./app.json').expo.android.versionCode")
cd android && ./gradlew --no-daemon -Dorg.gradle.jvmargs=-Xmx3g assembleRelease bundleRelease
cp app/build/outputs/apk/release/app-release.apk "$OUT/may-tinh-doi-song-$VER-$VC.apk"
cp app/build/outputs/bundle/release/app-release.aab "$OUT/may-tinh-doi-song-$VER-$VC.aab"
ls -la "$OUT"; sha256sum "$OUT"/may-tinh-doi-song-$VER-$VC.*
