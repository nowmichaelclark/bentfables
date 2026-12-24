"""The flower of scenes/quiet-bee without its bee (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/bee.py

It reads iNaturalist photo 631074586 (CC0) and the mask of
`assets/photo-bumblebee` from ~/.cache/bentfables/sources, and writes
`tithonia-empty.png` there for `bent backdrop`. The round middle of the flower
hides nothing on its left side, so pieces of that side, turned, squeezed and
moved, stand where the bee sat. Round them goes the soft tone of the blurred garden beside the bee. All
pixels are the photo's own (D6, D39).
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path("~/.cache/bentfables/sources").expanduser()
AT = (480, 120)  # where the bee's picture lies in the photo
AXIS = 628  # the middle of the flower
# The left side of the flower's middle, and where its petals begin.
DISC = [(172, 520), (180, 482), (212, 460), (262, 462), (278, 430), (325, 420), (372, 425), (385, 340),
        (415, 275), (462, 275), (482, 330), (560, 322), (600, 340), (628, 420), (628, 1090), (520, 1100),
        (330, 1090), (238, 940), (206, 720), (197, 600), (212, 574), (182, 552)]
# The same without its highest tip and the curl at its edge, for the other side:
# turned, narrower and lower, so that the two sides are not alike.
SIDE = [(262, 560), (262, 462), (300, 430), (372, 440), (440, 400), (500, 345), (560, 322), (600, 340),
        (628, 420), (628, 1090), (520, 1100), (330, 1090), (245, 940), (240, 720)]
TURN, NARROW, DOWN = 11, 0.86, 26
# A second piece of the middle, moved and not mirrored: it covers the part
# where the mirror finds the bee again.
MOVE = (236, 34)
PATCH = [(470, 380), (520, 345), (640, 330), (760, 360), (800, 480), (770, 640), (820, 760), (780, 900), (690, 1060),
         (500, 1060), (480, 800), (450, 600)]
PETALS = [(0, 540), (330, 1000), (900, 1000), (980, 850), (1180, 800), (1500, 800), (1800, 1000), (2048, 1250),
          (2048, 1536), (0, 1536)]


def soft(points, size, blur):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(blur)), float) / 255


def blur(a, radius):
    """About a Gaussian: three running means along each axis."""
    r = max(1, round(radius))
    for axis in (0, 1, 0, 1, 0, 1):
        wide = np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in (0, 1)], mode="edge").cumsum(axis)
        n = a.shape[axis]
        a = (np.take(wide, range(2 * r + 1, n + 2 * r + 1), axis) - np.take(wide, range(n), axis)) / (2 * r + 1)
    return a


def beside(photo, see, blurs):
    """Each pixel gets the soft mean of the pixels near it that `see` allows."""
    out, done = np.zeros(photo.shape), np.zeros(photo.shape)
    for b in blurs:
        near, k = blur(photo * see, b), blur(see.astype(float), b)
        w = np.clip(k / 0.12, 0, 1) * (1 - done)
        out += w * near / np.maximum(k, 1e-6)
        done += w
    return out / np.maximum(done, 1e-6)


def main():
    img = Image.open(SRC / "puppets/tithonia-bee.png").convert("L")
    photo = np.asarray(img, float)
    page = Image.new("L", img.size, 0)
    page.paste(Image.open(SRC / "photo-bumblebee-mask.png").convert("L"), AT)
    # The blurred far wing and the hairs go past the mask.
    ImageDraw.Draw(page).polygon([(1560, 180), (1760, 215), (1800, 290), (1770, 345), (1560, 300)], fill=255)
    for _ in range(4):
        page = page.filter(ImageFilter.MaxFilter(11))
    # The dark side of the head, which the mask leaves out.
    ImageDraw.Draw(page).polygon([(596, 700), (622, 606), (650, 590), (692, 626), (672, 682), (640, 748), (606, 748)], fill=255)
    bee = np.asarray(page) > 40
    hole = np.maximum(np.asarray(page.filter(ImageFilter.GaussianBlur(6)), float) / 255, bee)
    # In the blurred garden the edge can be wide and soft.
    far = page
    for _ in range(4):
        far = far.filter(ImageFilter.MaxFilter(11))
    far = np.asarray(far.filter(ImageFilter.GaussianBlur(18)), float) / 255
    hole = np.where((np.arange(2048) > 1080) & (np.arange(1536)[:, None] < 780), np.maximum(hole, far), hole)

    petals = soft(PETALS, img.size, 10)
    disc = soft(DISC, img.size, 5)
    both = np.maximum(disc, disc[:, np.clip(2 * AXIS - np.arange(2048), 0, 2047)])
    free = ~bee & (both < 0.02)
    garden = beside(photo, free & (petals < 0.02), (22, 60, 160, 400))
    ground = beside(photo, free & (petals > 0.98), (14, 40, 120))
    new = garden * (1 - petals) + ground * petals
    # The photo's own grain, from the garden at the top left.
    top = photo[:256, :512]
    grain = top - blur(top, 3)
    new += np.tile(grain, (6, 4))

    # The other side: turn and squeeze round the foot of the flower's middle.
    x, y = np.meshgrid(np.arange(2048.0), np.arange(1536.0))
    c, d = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))
    dx, dy = (x - AXIS), (y - 1060 - DOWN)
    fx, fy = (dx * c + dy * d) / NARROW, dy * c - dx * d
    i = np.clip(fy + 1060, 0, 1535).round().astype(int)
    j = np.clip(AXIS - fx, 0, 2047).round().astype(int)
    clean = (np.where(bee, 0, 1) * soft(SIDE, img.size, 5))[i, j]
    new = new * (1 - clean) + photo[i, j] * clean
    moved = [np.roll(v, (MOVE[1], MOVE[0]), (0, 1)) for v in (photo, np.where(bee, 0, 1) * disc)]
    piece = soft(PATCH, img.size, 14) * moved[1]
    new = new * (1 - piece) + moved[0] * piece
    # The lower right of the middle lies in the shade, as its real rest shows.

    def ramp(v):
        v = np.clip(v, 0, 1)
        return v * v * (3 - 2 * v)

    shade = 0.55 * ramp((x - 760) / 220) * ramp((y - 640) / 260)
    shade = np.maximum(shade, 0.35 * ramp((x - 500) / 60) * ramp((y - 850) / 150))
    new = new * (1 - shade * np.maximum(clean, piece))
    out = photo * (1 - hole) + new * hole
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(SRC / "tithonia-empty.png")


if __name__ == "__main__":
    main()
