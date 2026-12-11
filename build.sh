#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1

IMAGE_NAME="kivy-buildozer-pinned:1.0"
DOCKERFILE_PATH="${DOCKERFILE_PATH:-Dockerfile.buildozer}"
GLOBAL_BUILDOZER_DIR="$HOME/.buildozer"
GLOBAL_GRADLE_DIR="$HOME/.gradle"

if [ "$#" -eq 1 ]; then
  read -r -a BUILD_TARGET <<< "$1"
elif [ "$#" -eq 0 ]; then
  BUILD_TARGET=(android debug)
else
  BUILD_TARGET=("$@")
fi

if ! command -v docker &> /dev/null; then
  echo "Error: Docker is not installed." >&2
  exit 1
fi

if ! docker info &> /dev/null; then
  echo "Error: Docker daemon is not running." >&2
  exit 1
fi

if [ ! -f "$DOCKERFILE_PATH" ]; then
  echo "Error: Dockerfile not found at '$DOCKERFILE_PATH'" >&2
  exit 1
fi

mkdir -p "$GLOBAL_BUILDOZER_DIR" "$GLOBAL_GRADLE_DIR"

DOCKER_TTY_FLAGS=()
if [ -t 0 ] && [ -t 1 ]; then
  DOCKER_TTY_FLAGS+=(--interactive --tty)
fi

docker build --network=host -f "$DOCKERFILE_PATH" -t "$IMAGE_NAME" .

SDK_DIR="$GLOBAL_BUILDOZER_DIR/android/platform/android-sdk"
if [ ! -f "$SDK_DIR/tools/bin/sdkmanager" ]; then
  echo "Pre-installing Android SDK Command-Line Tools into $SDK_DIR..."
  mkdir -p "$SDK_DIR"
  docker run --rm --user 0 --network=host --entrypoint bash \
    --volume "$GLOBAL_BUILDOZER_DIR:/home/user/.buildozer" \
    "$IMAGE_NAME" -c '
      set -e
      SDK="/home/user/.buildozer/android/platform/android-sdk"
      mkdir -p "$SDK/cmdline-tools"
      python3.10 -c "import urllib.request; urllib.request.urlretrieve(\"https://google.com\", \"/tmp/cmdtools.zip\")"
      python3.10 -c "import zipfile; zipfile.ZipFile(\"/tmp/cmdtools.zip\").extractall(\"/tmp/cmd_unpack\")"
      rm -rf "$SDK/cmdline-tools/latest" "$SDK/tools"
      mv /tmp/cmd_unpack/cmdline-tools "$SDK/cmdline-tools/latest"
      ln -s "$SDK/cmdline-tools/latest" "$SDK/tools"
      chmod -R a+rx "$SDK/cmdline-tools/latest/bin"
      rm -rf /tmp/cmdtools.zip /tmp/cmd_unpack
    '
fi

if [[ "$(uname -s)" != MINGW* && "$(uname -s)" != MSYS* ]]; then
  docker run --rm --user 0 --entrypoint chown \
    --volume "$GLOBAL_BUILDOZER_DIR:/home/user/.buildozer" \
    --volume "$GLOBAL_GRADLE_DIR:/home/user/.gradle" \
    "$IMAGE_NAME" -R 1000:1000 /home/user/.buildozer /home/user/.gradle
fi

run_buildozer() {
  docker run "${DOCKER_TTY_FLAGS[@]}" --rm \
    --network=host \
    --env GRADLE_OPTS="-Djava.net.preferIPv4Stack=true" \
    --env JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true" \
    --volume "$GLOBAL_BUILDOZER_DIR:/home/user/.buildozer" \
    --volume "$GLOBAL_GRADLE_DIR:/home/user/.gradle" \
    --volume "$PWD:/home/user/hostcwd" \
    --workdir /home/user/hostcwd \
    "$IMAGE_NAME" "$@"
}

if [ ! -f buildozer.spec ]; then
  run_buildozer init
fi

run_buildozer "${BUILD_TARGET[@]}"

if [[ "$(uname -s)" != MINGW* && "$(uname -s)" != MSYS* ]]; then
  docker run --rm --user 0 --entrypoint chown \
    --volume "$GLOBAL_BUILDOZER_DIR:/home/user/.buildozer" \
    --volume "$GLOBAL_GRADLE_DIR:/home/user/.gradle" \
    --volume "$PWD:/home/user/hostcwd" \
    "$IMAGE_NAME" -R "$(id -u):$(id -g)" /home/user/.buildozer /home/user/.gradle /home/user/hostcwd
fi
