"""The solid leaf that falls in the quiet scenes, in two tones (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/fall_leaf.py

It reads the photo cutout `walk-leaf-4` (tulip tree leaf, CC BY 2.0). That
cutout has a soft edge and a dark tone, so in a scene the ground shows through
its edge. Here the edge is hard and the tone is one a small leaf needs:

- `fall-leaf-pale`: for a day scene, as pale as dry leaves on the ground.
- `fall-leaf-dusk`: the same leaf, dark, to stand out against pale haze.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/walk-leaf-4/parts/leaf.png"
TONES = {"fall-leaf-pale": (168, 1.0), "fall-leaf-dusk": (60, 0.7)}  # mean grey, contrast


def main():
    grey, clear = (np.asarray(b, float) for b in Image.open(SRC).convert("LA").split())
    solid = np.clip((clear - 120) / 70, 0, 1)
    mean = grey[solid > 0.99].mean()
    for name, (tone, contrast) in TONES.items():
        g = np.clip(tone + (grey - mean) * contrast, 14, 235)
        out = ROOT / "assets" / name
        (out / "parts").mkdir(parents=True, exist_ok=True)
        art = np.dstack([g, solid * 255]).round().astype("uint8")
        Image.fromarray(art, "LA").save(out / "parts/leaf.png", optimize=True)
        part = {"name": "leaf", "file": "parts/leaf.png", "pin": [177.5, 226.0], "at": [0.0, 0.0], "z": 1}
        rig = {"format": "bentfables-rig 1", "name": name, "parts": [part]}
        (out / f"{name}.rig.json").write_text(json.dumps(rig, indent=2) + "\n")


if __name__ == "__main__":
    main()
