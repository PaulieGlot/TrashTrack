#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
BUILDOZER_IMAGE="${BUILDOZER_IMAGE:-kivy/buildozer@sha256:92860ae3822fd533b90ab11f7c2272859980d34b791b1454a09a90e9849a5c7a}"

mkdir -p "$REPO_ROOT/.buildozer_global_cache"

docker run --rm \
    -v "$REPO_ROOT/.buildozer_global_cache:/home/user/.buildozer" \
    -v "$REPO_ROOT:/home/user/hostcwd" \
    -w /home/user/hostcwd/deployment \
    "$BUILDOZER_IMAGE" android debug

APK_PATH="$(find "$SCRIPT_DIR/bin" -maxdepth 1 -type f -name '*.apk' -print -quit)"
if [[ -z "$APK_PATH" ]]; then
    echo "Buildozer completed without producing an APK in $SCRIPT_DIR/bin" >&2
    exit 1
fi

printf 'Built APK: %s\n' "$APK_PATH"