#!/usr/bin/env bash
# The checks of /finish. Run from anywhere: bash tools/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
# The laptop has 7.6 GB of RAM: build with 2 jobs unless told otherwise.
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-2}"
if [ -f Cargo.toml ]; then
  # cargo test runs the window tests too (B-033, src/app/window_tests.rs).
  cargo fmt --check
  cargo clippy --all-targets -- -D warnings
  cargo clippy --lib --no-default-features -- -D warnings
  cargo test
fi
shopt -s nullglob
py=(tools/*.py)
if [ ${#py[@]} -gt 0 ]; then
  # Compile to a temp dir so no __pycache__ lands in the repo.
  PYTHONPYCACHEPREFIX="$(mktemp -d)" python3 -m py_compile "${py[@]}"
fi
python3 tools/check-plan.py
python3 tools/check-docs.py
# cargo test checks assets/uses.txt (`bent library check`, B-041).
echo "check.sh: all checks pass"
