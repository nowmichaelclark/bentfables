#!/usr/bin/env python3
"""A soft strip of fog or cloud from a photo, for `parts/body.png` (B-056).

    ~/.cache/bentfables/venv/bin/python -I tools/soft.py FIGURE LOW HIGH

`bent cut parts` gives each figure a hard edge. Fog needs a soft one. This
reads the picture that cut.json names and uses its own brightness as the
alpha: LOW is clear, HIGH is full. The four edges fade out. Nothing is drawn
(D39). Run it again after `bent cut parts`. The same picture always gives
the same file.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def ramp(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    d = ROOT / "assets" / Path(sys.argv[1]).name
    low, high = float(sys.argv[2]), float(sys.argv[3])
    src = json.loads((d / "cut.json").read_text())["source"]["path"]
    img = Image.open(Path(src).expanduser()).convert("L")
    w, h = img.size
    # A blur of the alpha, so that no leaf behind the fog shows as an edge.
    light = np.asarray(img.filter(ImageFilter.GaussianBlur(w / 250)), float)
    x, y = np.linspace(0, 1, w)[None, :], np.linspace(0, 1, h)[:, None]
    alpha = (ramp((light - low) / (high - low)) * ramp(x / 0.2) * ramp((1 - x) / 0.2)
             * ramp(y / 0.15) * ramp((1 - y) / 0.5))
    fog = np.clip(np.asarray(img.filter(ImageFilter.GaussianBlur(w / 600)), float) * 235 / high, 0, 255)
    out = Image.merge("LA", [Image.fromarray(np.round(v).astype(np.uint8)) for v in (fog, alpha * 255)])
    out.save(d / "parts/body.png", optimize=True)
    rig = d / f"{d.name}.rig.json"
    data = json.loads(rig.read_text())
    data["parts"] = [{"name": "body", "file": "parts/body.png", "pin": [w // 2, h // 2],
                      "at": [w // 2, h // 2], "z": 4}]
    rig.write_text(json.dumps(data, indent=2) + "\n")
    print(f"{d.name}: {w}x{h}, soft")


if __name__ == "__main__":
    main()
