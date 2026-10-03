#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y \
  autoconf \
  build-essential \
  cmake \
  git \
  libffi-dev \
  libltdl-dev \
  libncurses-dev \
  libssl-dev \
  openjdk-17-jdk \
  pkg-config \
  python3.12 \
  python3-pip \
  unzip \
  zip \
  zlib1g-dev

export JAVA_HOME="/usr/lib/jvm/java-17-openjdk-$(dpkg --print-architecture)"
export PATH="$HOME/.local/bin:$JAVA_HOME/bin:$PATH"
export PIP_BREAK_SYSTEM_PACKAGES=1
export PIP_CONSTRAINT="$(cd "$(dirname "$0")" && pwd)/android-pip-constraints.txt"

python3.12 -m pip install --user --break-system-packages --upgrade pip
python3.12 -m pip install --user --break-system-packages "Cython==0.29.37" buildozer
buildozer android debug