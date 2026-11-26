#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1

IMAGE_NAME="kivy-buildozer-pinned:1.0"
DOCKERFILE_PATH="${DOCKERFILE_PATH:-Dockerfile.buildozer}"
GLOBAL_BUILDOZER_DIR="$HOME/.buildozer"
BUILD_TARGET=("${@:-android debug}")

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

mkdir -p "$GLOBAL_BUILDOZER_DIR"

DOCKER_TTY_FLAGS=()
if [ -t 0 ] && [ -t 1 ]; then
  DOCKER_TTY_FLAGS+=(--interactive --tty)
fi

DOCKER_USER_FLAGS=()
if [[ "$(uname -s)" != MINGW* && "$(uname -s)" != MSYS* ]]; then
  DOCKER_USER_FLAGS+=(--user "$(id -u):$(id -g)" --env HOME=/home/user)
fi

docker build -f "$DOCKERFILE_PATH" -t "$IMAGE_NAME" .

run_buildozer() {
  docker run "${DOCKER_TTY_FLAGS[@]}" --rm \
    "${DOCKER_USER_FLAGS[@]}" \
    --volume "$GLOBAL_BUILDOZER_DIR:/home/user/.buildozer" \
    --volume "$PWD:/home/user/hostcwd" \
    --workdir /home/user/hostcwd \
    "$IMAGE_NAME" "$@"
}

if [ ! -f buildozer.spec ]; then
  run_buildozer init
fi

run_buildozer "${BUILD_TARGET[@]}"
