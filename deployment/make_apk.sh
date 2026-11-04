#!/usr/bin/env bash
set -euo pipefail

apt-get update
apt-get install -y \
  autoconf \
  build-essential \
  cmake \
  curl \
  git \
  libffi-dev \
  libltdl-dev \
  libncurses-dev \
  libssl-dev \
  openjdk-17-jdk \
  pkg-config \
  python3 \
  python3-pip \
  unzip \
  zip \
  zlib1g-dev

export JAVA_HOME="/usr/lib/jvm/java-17-openjdk-$(dpkg --print-architecture)"
export PATH="$HOME/.local/bin:$JAVA_HOME/bin:$PATH"
export PIP_BREAK_SYSTEM_PACKAGES=1

CONSTRAINT_PATH="$(cd "$(dirname "$0")" && pwd)/android-pip-constraints.txt"

PIP_CONSTRAINT="$CONSTRAINT_PATH" python3 -m pip install --user --break-system-packages --upgrade pip
PIP_CONSTRAINT="$CONSTRAINT_PATH" python3 -m pip install --user --break-system-packages "Cython==0.29.37" buildozer

NDK_ZIP="/root/.buildozer/android/platform/android-ndk-r28c-linux.zip"
if [ -f "$NDK_ZIP" ]; then
    if ! unzip -t "$NDK_ZIP" &>/dev/null; then
        echo "Found corrupted NDK zip file, removing to force re-download..."
        rm -f "$NDK_ZIP"
    fi
fi

cd deployment
buildozer android debug
cd ..
