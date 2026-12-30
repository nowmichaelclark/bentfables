"""The horse on the roof, for scenes/quiet-roof-horse (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/roof_horse.py

It reads, in ~/.cache/bentfables/sources/walk, `vane.jpg` (Smithsonian American Art Museum 1986.65.358, the horse) and
photos from iNaturalist: `ridge2.jpg` (673778733, the roof), `land2.jpg` (132213537, the fields and the sky), `herd9.jpg`
(708161444, the herd) and `herd87.jpg` (129758649, the tall grass), with their masks (`bent cut mask`). It writes the
figures `roofhorse-*`: `land`, `ridge`, `herd`, `meadow`, `grass` (the grass in front), `vane` and its `rod`.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape  # noqa: E402
from hermit import sand  # noqa: E402
from kettle import write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)


def mask(name):
    pic = Image.open(SRC / f"{name}.jpg")
    return np.asarray(Image.open(SRC / f"{name}-mask.png").convert("L").resize(pic.size, Image.Resampling.BICUBIC), float) / 255


def scaled(a, k):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((round(a.shape[1] * k), round(a.shape[0] * k)), Image.Resampling.LANCZOS), float)


def spot(a, box, dx, dy=0):
    """Cover a small thing (a bird, a mast) with the picture beside it."""
    x0, y0, x1, y1 = box
    h, w = a.shape
    m = shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 5, (w, h))
    return a * (1 - m) + np.roll(a, (-dy, -dx), (0, 1)) * m


def land():
    """Wide fields under a big sky (`land2.jpg`), without the mast, the storks and the car in it."""
    a = load("land2")
    a = spot(a, (1748, 465, 1830, 525), -140)
    a = spot(a, (1800, 690, 1845, 775), 0, -95)
    a = spot(a, (415, 795, 470, 835), 0, -45)
    a = spot(a, (820, 885, 905, 925), 130)
    a = spot(a, (1240, 915, 1330, 955), -130)
    return scaled(a, W / a.shape[1])[:H]


def ridge():
    """The roof (`ridge2.jpg`) without the owl on it, and its mask along the ridge."""
    a = load("ridge2")
    h, w = a.shape
    s = blur(a, 2)
    edge = np.array([np.argmax(s[560:, x] < 150) + 560 for x in range(w)], float)
    owl = (np.arange(w) > 955) & (np.arange(w) < 1150)
    x = np.arange(w)
    edge[owl] = np.interp(x[owl], x[~owl], edge[~owl])
    # Under the owl its feet lie on the tile: the tile goes on from its right side.
    feet = shape([(960, 735), (1140, 735), (1140, 772), (960, 772)], 4, (w, h))
    a = a * (1 - feet) + np.roll(a, (3, -45), (0, 1)) * feet
    m = np.clip((np.arange(h)[:, None] - edge[None, :] - 2) / 2 + 0.5, 0, 1)
    a = np.where((np.arange(h)[:, None] < edge[None, :] + 22) & (a > 105), 78.0, a)  # no sky on the tiles
    return a, m, edge


def meadow():
    """The tall grass (`herd87.jpg`) without the three horses and the fence."""
    a = load("herd87")
    h, w = a.shape
    m = mask("herd87")
    gone = np.clip(blur(m, 12) * 6, 0, 1)
    posts = np.zeros((h, w))
    for x in (580, 1070, 1385, 1996):
        posts = np.maximum(posts, shape([(x - 22, 755), (x + 22, 755), (x + 22, 880), (x - 22, 880)], 6, (w, h)))
    wire = shape([(0, 775), (2048, 775), (2048, 800), (0, 800)], 5, (w, h))
    a = sand(a, np.maximum(np.maximum(gone, posts), wire * 0.999), 3, top=60)
    a = spot(a, (915, 790, 1025, 850), 170)
    return scaled(a, W / w)[:H]


def vane():
    """The horse alone, looking to the left, and its dark rod. The pattern is of painted wood; here it is a little lighter."""
    a, m = load("vane")[:, ::-1], mask("vane")[:, ::-1]
    h, w = a.shape
    a = 255 * (np.clip(a - 6, 0, 249) / 249) ** 0.80
    x0 = w - 1744
    rod = shape([(x0 - 34, 1562), (x0 + 34, 1562), (x0 + 34, h), (x0 - 34, h)], 1, (w, h))
    m = np.clip((m - 0.1) / 0.8, 0, 1) * (1 - rod)
    return a, m, (x0, 1545)


def main():
    a = land()
    write("roofhorse-land", grey(a // 2 * 2), [0, 0])
    a, m, edge = ridge()
    k = W / a.shape[1]
    a, m = scaled(a[560:], k), np.clip(scaled(m[560:], k), 0, 1)
    one("roofhorse-ridge", np.where(m < 0.03, 0, np.clip(a * 1.25 + 8, 0, 240) // 3 * 3), m, (1440, (edge[1024] - 560) * k))
    a = meadow()
    write("roofhorse-meadow", grey(a // 3 * 3), [0, 0])
    # The grass in front, as a layer of its own: its upper edge follows the tufts.
    rng = np.random.default_rng(5)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 600), np.hanning(g), "same")[300:-300]) for g, s in ((420, 34), (120, 16), (24, 15), (7, 9)))
    m = np.clip((np.arange(H)[:, None] - 1330 - line[None, :]) / 60 + 0.5, 0, 1)
    one("roofhorse-grass", np.where(m < 0.03, 0, a // 3 * 3), m, (0, 0))
    a, m, pin = vane()
    k = 0.42
    q = np.clip(scaled(m, k), 0, 1)
    a = scaled(a * m, k) / np.maximum(q, 0.02)
    one("roofhorse-vane", np.where(q < 0.03, 0, np.clip(a, 0, 245) // 3 * 3), q, (pin[0] * k, pin[1] * k))
    # Its rod: a plain dark iron, computed.
    gy, gx = np.mgrid[0:900, 0:40]
    m = np.clip(9.5 - np.abs(gx - 20), 0, 1)
    one("roofhorse-rod", np.clip(74 - 5.2 * (gx - 14), 20, 110), m, (20, 0))
    a, m = load("herd9"), np.clip((mask("herd9") - 0.1) / 0.8, 0, 1)
    k = 0.42
    q = np.clip(scaled(m, k), 0, 1)
    one("roofhorse-herd", np.where(q < 0.03, 0, np.clip(0.80 * scaled(a * m, k) / np.maximum(q, 0.02), 0, 245) // 3 * 3), q, (1000 * k, 1040 * k))


if __name__ == "__main__":
    main()
