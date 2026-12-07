#!/usr/bin/env bash
# The checks of /finish. Run from anywhere: bash tools/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f Cargo.toml ]; then
  cargo fmt --check
  cargo clippy --all-targets -- -D warnings
  cargo test
fi
shopt -s nullglob
py=(tools/*.py)
if [ ${#py[@]} -gt 0 ]; then
  # Compile to a temp dir so no __pycache__ lands in the repo.
  PYTHONPYCACHEPREFIX="$(mktemp -d)" python3 -m py_compile "${py[@]}"
fi
python3 tools/check-plan.py
echo "check.sh: all checks pass"
