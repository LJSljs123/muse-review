#!/bin/bash
# Manual APK build: aapt2 + javac + d8 + zipalign + apksigner (no Gradle).
set -euo pipefail
ROOT="$HOME/workspace/exam-review-apk"
TC="$HOME/workspace/android-toolchain"
export JAVA_HOME="$TC/jdk"
export ANDROID_HOME="$TC/sdk"
PATH="$JAVA_HOME/bin:$PATH"
BT="$ANDROID_HOME/build-tools/34.0.0"
ANDROID_JAR="$ANDROID_HOME/platforms/android-34/android.jar"
BUILD="$ROOT/build"
OUT_DIR="$HOME/workspace/your_files/exam-review-app"
mkdir -p "$BUILD" "$OUT_DIR" "$ROOT/signing"

if [ ! -s "$ROOT/assets/index.html" ]; then
  echo "ERROR: assets/index.html missing or empty" >&2; exit 1
fi

rm -rf "$BUILD/compiled" "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"
mkdir -p "$BUILD/compiled" "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"

echo "== aapt2 compile =="
"$BT/aapt2" compile --dir "$ROOT/res" -o "$BUILD/compiled/res.zip"

echo "== aapt2 link =="
"$BT/aapt2" link \
  -I "$ANDROID_JAR" \
  --manifest "$ROOT/AndroidManifest.xml" \
  -A "$ROOT/assets" \
  --java "$BUILD/gen" \
  --min-sdk-version 26 \
  --target-sdk-version 34 \
  --version-code 20 \
  --version-name 1.4.2 \
  -o "$BUILD/unsigned.apk" \
  "$BUILD/compiled/res.zip"

echo "== javac =="
find "$ROOT/src" "$BUILD/gen" -name '*.java' > "$BUILD/sources.txt"
javac --release 11 -encoding UTF-8 -cp "$ANDROID_JAR" -d "$BUILD/classes" @"$BUILD/sources.txt"

echo "== d8 =="
find "$BUILD/classes" -name '*.class' > "$BUILD/classlist.txt"
"$BT/d8" --lib "$ANDROID_JAR" --min-api 26 --output "$BUILD/dex" @"$BUILD/classlist.txt"

echo "== add dex =="
(cd "$BUILD/dex" && zip -q "$BUILD/unsigned.apk" classes.dex)

echo "== zipalign =="
"$BT/zipalign" -f -p 4 "$BUILD/unsigned.apk" "$BUILD/aligned.apk"

# Self-signed keystore for sideloading; password generated once and kept private.
KS="$ROOT/signing/exam-review.keystore"
PW_FILE="$ROOT/signing/keystore-password.txt"
if [ ! -f "$PW_FILE" ]; then
  PW=$(head -c 24 /dev/urandom | base64 | tr -d '\n'); printf '%s\n%s\n' "$PW" "$PW" > "$PW_FILE"
  chmod 600 "$PW_FILE"
fi
if [ ! -f "$KS" ]; then
  keytool -genkeypair -v \
    -keystore "$KS" \
    -storepass:file "$PW_FILE" \
    -keypass:file "$PW_FILE" \
    -alias examreview \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Muse Exam Review, O=Muse, C=CN"
fi

echo "== apksigner sign =="
"$BT/apksigner" sign \
  --ks "$KS" \
  --ks-pass "file:$PW_FILE" \
  --key-pass "file:$PW_FILE" \
  --out "$OUT_DIR/exam-review.apk" \
  "$BUILD/aligned.apk"

echo "== verify =="
"$BT/apksigner" verify --verbose --print-certs "$OUT_DIR/exam-review.apk"
"$BT/aapt" dump badging "$OUT_DIR/exam-review.apk" | head -20
ls -lh "$OUT_DIR/exam-review.apk"
sha256sum "$OUT_DIR/exam-review.apk"
echo BUILD_OK
