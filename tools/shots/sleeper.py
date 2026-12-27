"""The smoke of a camp fire drifts beside a person who sleeps by a canoe, for scenes/quiet-sleeper (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sleeper.py

It reads ~/.cache/bentfables/sources/walk/sleeper.jpg (William Lyman Underwood,
Smithsonian American Art Museum 1994.91.186, CC0, 3000 x 2357 px). The person is not
cut and not changed, and the smoke over the foot of the blanket stays as it is. It writes:

- `sleeper-place`: the photo, cut to the stage. The thin smoke before the canoe and
  the sky at the left is thinner than in the photo, so that the wisps can bring it back.
- `sleeper-wisp-1` to `-3`: wisps. Each is a piece of the photo's own smoke, made larger,
  at half the size of the stage.
- `sleeper-stone`: the stone before the fire, which the wisps go behind.
- `sleeper-glow`: the stone and the logs beside the fire, a little lighter.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/sleeper.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 156, 123, 2668  # the stage in pixels of the photo
U = W / WIDE
WHITE = 233.0  # the thick smoke in the photo
# The smoke that may change: the canoe and the sky at the left. The blanket is not in it.
AIR = [(100, 60), (1000, 60), (1000, 700), (800, 900), (700, 1150), (560, 1235), (100, 1290)]
# The stone stands before the fire, so the smoke goes behind it.
STONE = [(100, 1752), (232, 1742), (262, 1704), (288, 1734), (400, 1738), (470, 1754), (592, 1758), (650, 1780), (690, 1812), (705, 1850), (706, 1900), (694, 1930), (690, 2300), (100, 2300)]
# The pieces of smoke: left, top, width, height, turned over or not.
PIECES = [(156, 130, 330, 460, 0), (160, 1030, 420, 250, 0), (156, 200, 300, 420, 1)]


def low(a, size):
    """The darkest tone near each pixel, soft."""
    small = Image.fromarray(np.clip(blur(a, 3), 0, 255).astype(np.uint8)).resize((a.shape[1] // 4, a.shape[0] // 4), Image.Resampling.BOX)
    small = small.filter(ImageFilter.MinFilter(size))
    return blur(np.asarray(small.resize((a.shape[1], a.shape[0]), Image.Resampling.BICUBIC), float), 26)


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    lo, hi = np.percentile(raw[Y0 : Y0 + 2000, X0 : X0 + WIDE], (0.2, 99.6))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.25 * 222 + 6

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    # How thick the smoke is, from the darkest tone near each pixel, and the ground without a part of it.
    clear = 122.0
    thick = np.clip((low(raw, 11) - clear) / (WHITE - clear), 0, 0.97)
    air = np.clip(blur(shape(AIR, 20, size), 24), 0, 1)
    less = air * 0.55 * (1 - ramp((thick - 0.5) / 0.35))
    bare = (raw - thick * WHITE) / (1 - np.minimum(thick, 0.8))
    keep = thick * (1 - less)
    thin = bare * (1 - keep) + WHITE * keep
    m = ramp(less / 0.05)
    room = raw * (1 - m) + thin * m
    write("sleeper-place", grey(stage(tone(room)) // 4 * 4), [0, 0])

    smooth = blur(raw, 5)
    for k, (x, y, wide, high, over) in enumerate(PIECES, 1):
        part = smooth[y : y + high, x : x + wide]
        part = part - blur(part, 70)  # its own billows, without the ground
        lo_, hi_ = np.percentile(part, (8, 97))
        part = np.clip((part - lo_) / (hi_ - lo_), 0, 1)
        if over:
            part = part[:, ::-1]
        big = Image.fromarray(part.astype(np.float32)).resize((520, 640), Image.Resampling.BICUBIC)
        a = np.clip(blur(np.asarray(big, float), 5), 0, 1)
        u, v = np.linspace(-1, 1, 520)[None, :], np.linspace(-1, 1, 640)[:, None]
        r = np.hypot(u * (1.05 + 0.25 * v), v)
        a = a**0.9 * ramp((0.98 - r) / 0.75)
        a = blur(a, 3) / a.max()
        one(f"sleeper-wisp-{k}", np.full(a.shape, tone(WHITE)), a * 0.8, (260, 320))

    one("sleeper-stone", stage(tone(raw)) // 4 * 4, stage(np.clip(blur(shape(STONE, 4, size), 5), 0, 1)), (0, (1752 - Y0) * U))
    glow = np.exp(-(((gx - 900) / 520) ** 2) - (((gy - 1880) / 190) ** 2)) * ramp((gy - 1690) / 110)
    one("sleeper-glow", stage(np.clip(tone(raw) * 1.22 + 6, 0, 232)) // 4 * 4, stage(np.clip(glow * 0.9, 0, 1)), ((900 - X0) * U, (1880 - Y0) * U))


if __name__ == "__main__":
    main()
