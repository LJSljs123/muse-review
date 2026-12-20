#!/bin/bash
set -euxo pipefail
TC="$HOME/workspace/android-toolchain"
mkdir -p "$TC/downloads"
cd "$TC/downloads"
if [ ! -x "$TC/jdk/bin/java" ]; then
  curl -fL --retry 3 -o jdk17.tar.gz "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse"
  mkdir -p "$TC/jdk-extract"
  tar -xzf jdk17.tar.gz -C "$TC/jdk-extract"
  mv "$TC"/jdk-extract/jdk-17* "$TC/jdk"
fi
export JAVA_HOME="$TC/jdk"
export PATH="$JAVA_HOME/bin:$PATH"
java -version
if [ ! -x "$TC/sdk/cmdline-tools/latest/bin/sdkmanager" ]; then
  curl -fL --retry 3 -o cmdline-tools.zip "https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
  mkdir -p "$TC/sdk/cmdline-tools/latest"
  unzip -q -o cmdline-tools.zip -d "$TC/cmdline-extract"
  cp -r "$TC/cmdline-extract/cmdline-tools/." "$TC/sdk/cmdline-tools/latest/"
fi
export ANDROID_HOME="$TC/sdk"
export ANDROID_SDK_ROOT="$TC/sdk"
yes | "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --sdk_root="$ANDROID_HOME" --licenses >/dev/null || true
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --sdk_root="$ANDROID_HOME" "platforms;android-34" "build-tools;34.0.0"
ls "$ANDROID_HOME/platforms/android-34/android.jar" "$ANDROID_HOME/build-tools/34.0.0/aapt2" "$ANDROID_HOME/build-tools/34.0.0/d8" "$ANDROID_HOME/build-tools/34.0.0/apksigner" "$ANDROID_HOME/build-tools/34.0.0/zipalign"
echo TOOLCHAIN_OK
