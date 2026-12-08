#!/usr/bin/env bash
# Starts the Bent Fables app (B-016). The desktop menu entry runs it.
# It builds `bent` first when the sources changed (2 jobs, for the RAM).
# Run it from anywhere: bash tools/bent-app.sh [scene.scene.json]
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.cargo/bin:$PATH"
log="${XDG_CACHE_HOME:-$HOME/.cache}/bentfables/app-build.log"
mkdir -p "$(dirname "$log")"
if [ ! -x target/release/bent ]; then
  notify-send "Bent Fables" "Building the app the first time: a few minutes." 2>/dev/null || true
fi
if ! CARGO_BUILD_JOBS=2 cargo build --release >"$log" 2>&1; then
  notify-send "Bent Fables" "The build failed, so the app is the last build. See $log" 2>/dev/null || true
fi
exec ./target/release/bent app "$@"
