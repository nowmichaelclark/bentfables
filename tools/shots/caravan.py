"""The photo of scenes/quiet-caravan (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/caravan.py

It reads ~/.cache/bentfables/sources/nomades.png ("London Nomades", Cleveland
Museum of Art, 2019.48, CC0) and writes assets/caravan-family: the photo
without its page, 2720 px wide, higher than a background, so that the camera
can go up and down. It always writes the same file.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/nomades.png").expanduser()

if __name__ == "__main__":
    Image.MAX_IMAGE_PIXELS = None
    img = Image.open(SRC).convert("L").crop((170, 200, 7230, 9080)).resize((2720, 3421), Image.Resampling.LANCZOS)
    v = np.asarray(img, float)
    low, high = np.percentile(v, (0.5, 99.8))
    out = 10 + 226 * np.clip((v - low) / (high - low), 0, 1)
    out = out // 3 * 3  # fewer greys make a smaller file, and the grain hides it
    write("caravan-family", Image.fromarray(out.astype(np.uint8)), [0, 0])
    print("wrote caravan-family", img.size)
