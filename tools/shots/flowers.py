"""The photo of scenes/quiet-flowers, larger than a background (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/flowers.py

It reads ~/.cache/bentfables/sources/flower-women.png (Cleveland Museum of
Art, 2019.49, CC0) and writes assets/flower-women: the middle of the photo,
4:3 and 3840 px wide, for close views. The tones get a little more light and
dark, as in the sun. It always writes the same file.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/flower-women.png").expanduser()

if __name__ == "__main__":
    Image.MAX_IMAGE_PIXELS = None
    img = Image.open(SRC).convert("L").crop((180, 2800, 6680, 7675)).resize((3840, 2880), Image.Resampling.LANCZOS)
    v = np.asarray(img, float)
    low, high = np.percentile(v, (0.5, 99.7))
    t = np.clip((v - low) / (high - low), 0, 1)
    t = 0.75 * t + 0.25 * t * t * (3 - 2 * t)
    # The light cloth and the paper keep their folds in the sun.
    t = np.where(t > 0.55, 0.55 + 0.40 * (1 - np.exp(-(t - 0.55) / 0.40)), t)
    out = (12 + 236 * t) // 3 * 3  # fewer greys make a smaller file, and the grain hides it
    write("flower-women", Image.fromarray(out.astype(np.uint8)), [0, 0])
    print("wrote flower-women", img.size)
