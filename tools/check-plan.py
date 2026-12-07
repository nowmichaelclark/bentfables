#!/usr/bin/env python3
"""Check the plan: each row is in both plan/QUEUE.md and plan/rows.md,
and no row waits on a row that is gone."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"B-\d{3}")


def main() -> int:
    queue = (ROOT / "plan/QUEUE.md").read_text()
    rows = (ROOT / "plan/rows.md").read_text()
    in_queue = {m.group(1) for m in re.finditer(r"^\|\s*(B-\d{3})\s*\|", queue, re.M)}
    in_rows = {m.group(1) for m in re.finditer(r"^## (B-\d{3})\b", rows, re.M)}
    errors = []
    for r in sorted(in_queue - in_rows):
        errors.append(f"{r} is in QUEUE.md but not in rows.md")
    for r in sorted(in_rows - in_queue):
        errors.append(f"{r} is in rows.md but not in QUEUE.md")
    for line in queue.splitlines():
        m = re.match(r"^\|\s*(B-\d{3})\s*\|", line)
        if not m:
            continue
        status = line.rstrip(" |").rsplit("|", 1)[-1]
        for w in re.findall(r"waiting on ([^|]*)", status):
            for dep in ROW.findall(w):
                if dep not in in_queue:
                    errors.append(f"{m.group(1)} waits on {dep}, which is gone")
    for e in errors:
        print("check-plan:", e)
    if not errors:
        print(f"check-plan: {len(in_queue)} rows OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
