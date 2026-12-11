#!/usr/bin/env bash
set -euo pipefail

# Default Gradle version used by python-for-android if none is detected yet
DEFAULT_GRADLE_URL="https://gradle.org"
GRADLE_DISTS_DIR="$HOME/.gradle/wrapper/dists"

echo "Searching for Gradle distributionUrl in project..."

# Single-line pipeline (no backslashes) to avoid syntax errors
DETECTED_URL=$(grep -rn "distributionUrl=" .buildozer/ . 2>/dev/null | head -n 1 | sed -E 's/.*distributionUrl=//; s/\\//g; s/[[:space:]]//g' || true)

GRADLE_URL="${1:-${DETECTED_URL:-$DEFAULT_GRADLE_URL}}"
ZIP_NAME=$(basename "$GRADLE_URL")
DIST_BASE_NAME="${ZIP_NAME%.zip}"

echo "Target Gradle URL : $GRADLE_URL"
echo "Target Zip File   : $ZIP_NAME"

# Look for an existing hash directory created by Gradle Wrapper
TARGET_DIR=$(find "$GRADLE_DISTS_DIR/$DIST_BASE_NAME" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | head -n 1 || true)

if [ -z "$TARGET_DIR" ]; then
  echo "No existing hash directory found in $GRADLE_DISTS_DIR/$DIST_BASE_NAME."
  echo "Calculating Gradle wrapper directory hash..."

  # Gradle calculates the directory name using base36 of the MD5 hash of the distributionUrl
  HASH_DIR=$(python3 -c '
import hashlib, sys
url = sys.argv[1].encode("utf-8")
md5_int = int(hashlib.md5(url).hexdigest(), 16)
chars = "0123456789abcdefghijklmnopqrstuvwxyz"
res = ""
while md5_int > 0:
    md5_int, rem = divmod(md5_int, 36)
    res = chars[rem] + res
print(res)
' "$GRADLE_URL")

  TARGET_DIR="$GRADLE_DISTS_DIR/$DIST_BASE_NAME/$HASH_DIR"
  mkdir -p "$TARGET_DIR"
  echo "Created hash directory: $TARGET_DIR"
else
  echo "Found existing hash directory: $TARGET_DIR"
fi

# Clean up any stalled lock or partial files left by Gradle
rm -f "$TARGET_DIR"/*.lck "$TARGET_DIR"/*.part

DEST_ZIP="$TARGET_DIR/$ZIP_NAME"

echo "Downloading $ZIP_NAME via IPv4 with auto-resume..."
curl -4 -L -C - --retry 10 --retry-delay 3 -o "$DEST_ZIP" "$GRADLE_URL"

# Verify the downloaded zip is valid
echo "Verifying zip integrity..."
if python3 -m zipfile -t "$DEST_ZIP" >/dev/null 2>&1; then
  echo "Success! Valid Gradle distribution cached at:"
  echo "  $DEST_ZIP"
  echo "You can now run your Docker Buildozer build script."
else
  echo "Error: Downloaded zip file is corrupted. Removing $DEST_ZIP so you can re-run." >&2
  rm -f "$DEST_ZIP"
  exit 1
fi
