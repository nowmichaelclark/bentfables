"""The light and the dust of scenes/quiet-attic (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/attic.py

`attic-dark` is the dim of a cloud over `bg-attic-room`, but not on the panes.
`attic-beam` is the soft light from one window, with the gaps of its bars.
`attic-lit-1` to `-5` are pieces of the room photo, lighter, with a soft edge:
the places where the sun falls. `attic-bars` is the shadow of the window's bars. `attic-dust` is small stars out of the photo
of `bg-night-stars` (CC0): the only bright specks that the library has.
It always writes the same files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp, write  # noqa: E402

ROOM = Image.open(ROOT / "assets/bg-attic-room/parts/bg.png").convert("L")
# name: the middle on the stage, half the length and half the width, the turn
LIT = {
    "attic-lit-1": ((1700, 1890), (330, 105), -14),
    "attic-lit-2": ((1090, 1690), (300, 105), -20),
    "attic-lit-3": ((800, 1420), (250, 120), -27),
    "attic-lit-4": ((560, 1530), (270, 130), -27),
    # The same place without the bars: `attic-bars` moves over it.
    "attic-lit-5": ((600, 1510), (330, 135), -27),
}


def grey(alpha, blur=0):
    img = Image.fromarray((255 * np.clip(alpha, 0, 1)).astype(np.uint8))
    return img.filter(ImageFilter.GaussianBlur(blur)) if blur else img


def dark():
    x, y = np.meshgrid(np.arange(720) * 4 + 2, np.arange(540) * 4 + 2)

    def pane(x0, y0, x1, y1):
        return ramp((x - x0) / 40) * ramp((x1 - x) / 40) * ramp((y - y0) / 40) * ramp((y1 - y) / 40)

    panes = pane(1375, 670, 1640, 1180) + pane(2180, 670, 2450, 1180) + pane(1750, 70, 2050, 320)
    a = grey(0.52 * (1 - 0.55 * np.clip(panes, 0, 1)))
    write("attic-dark", Image.merge("LA", (Image.new("L", a.size, 4), a)), [360, 270])


def beam():
    w, h = 1000, 300  # half of the stage's size
    far, q = np.meshgrid(1 - np.arange(w) / w, (np.arange(h) - h / 2) / (h / 2))
    # Three rows of panes, then the bars between them.
    rows = sum(np.exp(-(((q - c) / 0.19) ** 4)) for c in (-0.46, 0.0, 0.46))
    near, soft = grey(rows), grey(rows, 16)
    a = np.asarray(near, float) * (1 - far) + np.asarray(soft, float) * far
    a = a / 255 * ramp(far / 0.10) * (1 - 0.55 * far) * ramp((1 - far) / 0.22)
    a = grey(a, 5)
    write("attic-beam", Image.merge("LA", (Image.new("L", a.size, 245), a)), [w, h // 2])


def lit():
    for name, ((cx, cy), (rx, ry), turn) in LIT.items():
        box = (cx - rx - 60, cy - rx, cx + rx + 60, cy + rx)
        x, y = np.meshgrid(np.arange(box[0], box[2]) - cx, np.arange(box[1], box[3]) - cy)
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        u, v = (x * c + y * s) / rx, (y * c - x * s) / ry
        a = ramp((1 - np.abs(u)) / 0.18) * ramp((1 - np.abs(v)) / 0.3)
        if name != "attic-lit-5":
            a *= 1 - 0.6 * np.exp(-((np.abs(np.abs(u) - 0.33) / 0.035) ** 2))  # the bars
        photo = np.asarray(ROOM.crop(box), float)
        light = 255 * (1 - np.exp(-photo * 2.1 / 255 * 1.25)) + 10
        img = Image.fromarray(np.clip(light, 0, 255).astype(np.uint8))
        write(name, Image.merge("LA", (img, grey(a, 5))), [rx + 60, rx])


def bars():
    """The shadow of the window's bars: two across, one along."""
    x, y = np.meshgrid(np.arange(900) - 450, np.arange(560) - 280)
    c, s = np.cos(np.radians(-27)), np.sin(np.radians(-27))
    u, v = x * c + y * s, y * c - x * s
    lean = u + 0.35 * v
    a = sum(np.exp(-(((lean - m) / 17) ** 2)) for m in (-250, 0, 250)) + 0.8 * np.exp(-(((v - 15) / 13) ** 2))
    a = np.clip(a, 0, 1) * ramp((1 - np.abs(u) / 430) / 0.2) * ramp((1 - np.abs(v) / 200) / 0.3)
    a = grey(0.62 * a, 5)
    write("attic-bars", Image.merge("LA", (Image.new("L", a.size, 6), a)), [450, 280])


def dust():
    sky = Image.open(ROOT / "assets/bg-night-stars/parts/bg.png").convert("L").crop((900, 200, 1700, 800))
    v = np.asarray(sky, float)
    round_it = np.asarray(sky.filter(ImageFilter.GaussianBlur(9)), float)
    y, x = np.mgrid[-1:1:600j, -1:1:800j]
    a = ramp((v - round_it - 38) / 90) * ramp((1 - np.abs(x)) / 0.2) * ramp((1 - np.abs(y)) / 0.2)
    a = grey(a, 0.8)
    write("attic-dust", Image.merge("LA", (Image.new("L", a.size, 250), a)), [400, 300])


if __name__ == "__main__":
    dark()
    beam()
    lit()
    bars()
    dust()
    print("wrote attic-dark, attic-beam, attic-lit-1 to -5, attic-bars, attic-dust")
