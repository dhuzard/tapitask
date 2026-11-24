#!/usr/bin/env bash
# Build the Tapitask webapp (app/build/web) including the drift web assets.
#   bash scripts/build_web.sh
# Needs flutter + dart on PATH. Downloads sqlite3.wasm (pinned + sha256-checked)
# and compiles the drift worker from the pinned drift package.
set -euo pipefail
cd "$(dirname "$0")/../app"

# Must match the sqlite3 package version resolved in pubspec.lock.
SQLITE3_VERSION="3.9.1"
SQLITE3_WASM_SHA256="e7451780e78c56ff864fe9317a0fbcd6aeb2e8de3beba7f5efd963202f7ec3d9"

locked=$(awk '/^  sqlite3:$/{f=1} f&&/version:/{gsub(/"/,"",$2);print $2;exit}' pubspec.lock)
[ "$locked" = "$SQLITE3_VERSION" ] || { echo "pubspec.lock has sqlite3 $locked, script pins $SQLITE3_VERSION: update both" >&2; exit 1; }

flutter pub get
dart run build_runner build --delete-conflicting-outputs

curl -fsSL -o web/sqlite3.wasm \
  "https://github.com/simolus3/sqlite3.dart/releases/download/sqlite3-${SQLITE3_VERSION}/sqlite3.wasm"
echo "${SQLITE3_WASM_SHA256}  web/sqlite3.wasm" | sha256sum -c -

dart compile js -O4 web/drift_worker.dart -o web/drift_worker.js
rm -f web/drift_worker.js.deps web/drift_worker.js.map

flutter build web --release "$@"
echo "Webapp built in app/build/web"
