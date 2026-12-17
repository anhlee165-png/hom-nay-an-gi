# Build AAB (nộp CH Play) + APK (cài thử) cho Máy Tính Đời Sống trên máy Windows (máy AnhLee).
# Chạy: powershell -ExecutionPolicy Bypass -File tools\build-android.ps1   (trong thư mục ngắn, vd E:\mt, tránh lỗi 260 ký tự)
# Cần: Node (E:\tools), JDK 17, Android SDK (E:\Android\sdk). Khoá upload tự tạo ở E:\Claude-QC\may-tinh-build\keys (MẤT KHOÁ = không cập nhật được app).
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not $env:ANDROID_HOME) { $env:ANDROID_HOME = 'E:\Android\sdk' }; $env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
$KEYS = 'E:\Claude-QC\may-tinh-build\keys'; $OUT = 'E:\Claude-QC\may-tinh-build\out'
New-Item -ItemType Directory -Force $KEYS, $OUT | Out-Null
$KS = "$KEYS\maytinh-upload.p12"; $PF = "$KEYS\MAT-KHAU-KEY.txt"
if (-not (Test-Path $KS)) {
  if (Test-Path $PF) { throw "Có $PF nhưng không có khoá – kiểm tra lại thư mục keys" }
  $pw = -join ((48..57 + 97..122) | Get-Random -Count 24 | ForEach-Object { [char]$_ }); [IO.File]::WriteAllText($PF, $pw)
  if (-not (Test-Path $PF)) { throw "Không ghi được $PF" }
  keytool -genkeypair -storetype PKCS12 -keystore $KS -alias maytinh-upload -keyalg RSA -keysize 2048 -validity 10000 -storepass $pw -keypass $pw -dname "CN=AL Group, O=AL Group, L=Ho Chi Minh, C=VN"
}
$pw = (Get-Content -Raw $PF).Trim()
npm install --no-audit --no-fund
npx expo prebuild --platform android --clean --no-install
$ksPath = $KS -replace '\\', '/'
Add-Content android\app\build.gradle @"

android {
  signingConfigs { alupload { storeFile file("$ksPath"); storeType "pkcs12"; storePassword "$pw"; keyAlias "maytinh-upload"; keyPassword "$pw" } }
  buildTypes { release { signingConfig signingConfigs.alupload } }
  defaultConfig { externalNativeBuild { cmake { arguments "-DCMAKE_OBJECT_PATH_MAX=240" } } }
}
"@
[IO.File]::WriteAllText("$PWD\android\local.properties", "sdk.dir=" + ($env:ANDROID_HOME -replace '\\', '/'))
$gp = (Get-Content android\gradle.properties) -notmatch '^reactNativeArchitectures='; [IO.File]::WriteAllLines("$PWD\android\gradle.properties", $gp)
Add-Content android\gradle.properties "`nreactNativeArchitectures=arm64-v8a,armeabi-v7a"
$app = Get-Content app.json -Raw | ConvertFrom-Json; $v = $app.expo.version; $vc = $app.expo.android.versionCode
Push-Location android; .\gradlew.bat --no-daemon bundleRelease assembleRelease; Pop-Location
Copy-Item android\app\build\outputs\bundle\release\app-release.aab "$OUT\may-tinh-doi-song-$v-vc$vc.aab" -Force
Copy-Item android\app\build\outputs\apk\release\app-release.apk "$OUT\may-tinh-doi-song-$v-vc$vc.apk" -Force
Get-ChildItem $OUT; keytool -list -v -keystore $KS -storepass $pw | Select-String 'SHA1|SHA-1'
