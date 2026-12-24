"""Foam on dark water, as light only (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/foam.py

`foam-swirl-1`, `foam-swirl-2` and `foam-field` are drift ice on the sea,
photographed from the space station (NASA, public domain). From above, the
eddies of the ice look like foam that turns in a quiet corner of a creek. The
light of the photo is the alpha, the dark water is clear, and the edge is
soft. Nothing is drawn (D39). It always writes the same files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
# name: photo, box, the size to write, the middle and the half sizes of what
# stays (in shares of the box), the grey that is clear and the one that is full
FOAM = {
    "foam-swirl-1": ("iss030e162344.png", (1090, 130, 1810, 1010), 2, (0.54, 0.40), (0.44, 0.40), 78, 190),
    "foam-swirl-2": ("iss030e162344.png", (2380, 880, 3220, 1760), 2, (0.56, 0.45), (0.45, 0.46), 78, 190),
    "foam-field": ("iss012e15918.png", (640, 520, 1440, 1420), 2, (0.5, 0.5), (0.5, 0.5), 70, 185),
}

if __name__ == "__main__":
    for name, (photo, box, big, (mx, my), (rx, ry), low, high) in FOAM.items():
        img = Image.open(SRC / photo).convert("L").crop(box)
        img = img.resize((img.width * big, img.height * big), Image.Resampling.BICUBIC)
        v = np.asarray(img.filter(ImageFilter.GaussianBlur(1.2)), float)
        y, x = np.mgrid[0:1:img.height * 1j, 0:1:img.width * 1j]
        far = np.hypot((x - mx) / rx, (y - my) / ry)
        a = np.clip((v - low) / (high - low), 0, 1) ** 1.15 * ramp((1 - far) / 0.35)
        out = Image.merge("LA", (Image.new("L", img.size, 236), Image.fromarray((a * 255).astype(np.uint8))))
        write(name, out, [round(mx * img.width), round(my * img.height)])
        print("wrote", name, img.size)
