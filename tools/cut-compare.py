#!/usr/bin/env python3
"""Compare the outputs of two cuts of the same figure, pixel by pixel.

Use it to check that a change to `bent cut` keeps the same files, or to
compare a new cut with an old one (B-012 used it against `tools/cut.py`).
Run it with the shared venv:

    ~/.cache/bentfables/venv/bin/python -I tools/cut-compare.py A B

A and B are two figure folders (copies of one assets/<figure>/, cut by the
two tools). It compares the rig files byte for byte, and mask.png and each
part's grey and alpha pixel by pixel. preview.png and sheet.png are only for
Claude's eyes, so it does not compare them. Exit code 0 when all are equal.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image


def stats(name, a, b):
    if a.shape != b.shape:
        print(f"{name}: size {a.shape} != {b.shape}")
        return False
    d = np.abs(a.astype(np.int16) - b.astype(np.int16))
    n = int((d > 0).sum())
    if n == 0:
        print(f"{name}: same")
        return True
    print(f"{name}: {n} of {d.size} px differ ({100.0 * n / d.size:.4f}%), "
          f"max {int(d.max())}, more than 2: {int((d > 2).sum())}")
    return False


def main():
    a_dir, b_dir = Path(sys.argv[1]), Path(sys.argv[2])
    ok = True
    for rig in sorted(a_dir.glob("*.rig.json")):
        other = b_dir / rig.name
        same = other.exists() and rig.read_bytes() == other.read_bytes()
        print(f"{rig.name}: {'same' if same else 'DIFFERENT'}")
        ok &= same
    if (a_dir / "mask.png").exists() and (b_dir / "mask.png").exists():
        ok &= stats("mask.png", np.asarray(Image.open(a_dir / "mask.png")),
                    np.asarray(Image.open(b_dir / "mask.png")))
    for part in sorted((a_dir / "parts").glob("*.png")):
        other = b_dir / "parts" / part.name
        if not other.exists():
            print(f"{part.name}: missing in {b_dir}")
            ok = False
            continue
        pa = np.asarray(Image.open(part).convert("LA"))
        pb = np.asarray(Image.open(other).convert("LA"))
        if pa.shape != pb.shape:
            print(f"{part.name}: size {pa.shape} != {pb.shape}")
            ok = False
            continue
        ok &= stats(f"{part.name} alpha", pa[..., 1], pb[..., 1])
        # The grey under alpha 0 is never seen.
        seen = pa[..., 1] > 0
        ok &= stats(f"{part.name} grey", pa[..., 0][seen], pb[..., 0][seen])
    print("all equal" if ok else "NOT equal")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
