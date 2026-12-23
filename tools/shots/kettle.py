"""The figures of scenes/quiet-kettle: steam, and the dark of a morning (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/kettle.py

Steam: four pieces of a NASA photo that the library already has
(photo-cloud-big, public domain). The light of the photo is the alpha. Each
piece is narrow at its foot and fades at its edges.
Dark: three black sheets with a soft alpha. `kitchen-dark` leaves the light of
the window. `kitchen-stove-dark` is the dark over the stove, which the gas
flames make lighter. `kitchen-pane-dark` is the night in the window.
Sun: `kitchen-sun`, a soft patch of light for the wall.
It always writes the same files.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
W, H = 520, 1000
# name: the figure, the middle and the size of the piece in its picture, a flip
STEAM = {
    "steam-wisp-1": ("photo-cloud-big", (760, 430), (420, 640), False),
    "steam-wisp-2": ("photo-cloud-big", (1130, 330), (420, 560), False),
    "steam-wisp-3": ("photo-cloud-big", (900, 250), (520, 420), True),
    "steam-wisp-4": ("photo-cloud-big", (480, 480), (400, 560), True),
}


def ramp(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def write(name, img, pin):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": pin, "at": pin, "z": 4}
    rig = {"format": "bentfables-rig 1", "name": name, "parts": [part]}
    (d / f"{name}.rig.json").write_text(json.dumps(rig, indent=2) + "\n")


def steam(name, figure, middle, size, flip):
    la = Image.open(ROOT / f"assets/{figure}/parts/body.png").convert("LA")
    grey = np.asarray(la.getchannel(0), float) * np.asarray(la.getchannel(1), float) / 255
    y, x = np.linspace(0, 1, H)[:, None], np.linspace(-1, 1, W)[None, :]
    wide = 0.16 + 0.84 * ramp((1 - y) / 0.95)  # the foot is narrow
    # The column leans to and fro as it climbs.
    lean = 0.22 * np.sin(5.2 * y + len(figure) + middle[0]) * (1 - y)
    u = (x - lean) / wide
    sx = middle[0] + np.clip(u, -1.4, 1.4) * size[0] / 2 * (0.45 + 0.55 * wide)
    sy = np.broadcast_to(middle[1] + (y - 0.5) * size[1], sx.shape)
    i = np.clip(sy, 0, grey.shape[0] - 1).astype(int)
    j = np.clip(sx, 0, grey.shape[1] - 1).astype(int)
    piece = Image.fromarray(grey[i, j].astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    v = np.asarray(piece, float)
    soft = np.asarray(piece.filter(ImageFilter.GaussianBlur(60)), float)
    # Brighter than the space round it: a wisp. Darker: a gap.
    wisp = ramp((v - soft) / 70 + 0.42)
    edge = np.clip(1 - np.abs(u), 0, 1) ** 1.3 * ramp((1 - y) / 0.06) * ramp(y / 0.55)
    alpha = Image.fromarray((255 * wisp * edge).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    out = Image.merge("LA", (Image.new("L", (W, H), 238), alpha))
    write(name, out.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else out, [W // 2, H])


def dark():
    # A quarter of the stage's size is enough: the light is soft.
    x, y = np.meshgrid(np.arange(720) * 4 + 2, np.arange(540) * 4 + 2)

    def spot(cx, cy, rx, ry):
        return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))

    pane = ramp((x - 985) / 60) * ramp((1460 - x) / 60) * ramp((y - 370) / 60) * ramp((1130 - y) / 90)
    light = 0.13 + 0.62 * pane + 0.24 * spot(1220, 900, 620, 620) + 0.20 * spot(1300, 1980, 700, 330)
    stove = np.clip(0.75 * spot(2390, 1330, 330, 190), 0, 0.7)
    sheet = Image.fromarray((255 * (1 - np.clip(light, 0, 0.86)) * (1 - stove)).astype(np.uint8))
    # What is still missing over the stove, so that both together are the dark.
    a = np.asarray(sheet, float) / 255
    whole = 1 - np.clip(light, 0, 0.86)
    rest = Image.fromarray((255 * np.clip(1 - (1 - whole) / (1 - a), 0, 1)).astype(np.uint8))
    for name, alpha in (("kitchen-dark", sheet), ("kitchen-stove-dark", rest)):
        write(name, Image.merge("LA", (Image.new("L", alpha.size, 6), alpha)), [360, 270])
    night = Image.fromarray((255 * 0.48 * pane).astype(np.uint8))
    write("kitchen-pane-dark", Image.merge("LA", (Image.new("L", night.size, 6), night)), [360, 270])


def sun():
    """The low sun through the window: two panes of light, soft and slanted."""
    x, y = np.meshgrid(np.arange(560.0), np.arange(520.0))
    v = y - 0.34 * (x - 280) - 60  # the slant
    across = ramp((x - 60) / 26) * ramp((500 - x) / 26)
    up = ramp(v / 22) * ramp((330 - v) / 34)
    bar = 1 - 0.8 * np.exp(-(((v - 165) / 9) ** 2))
    fold = 0.86 + 0.14 * np.sin(x / 19 + 1.7 * np.sin(x / 61))  # the curtain
    alpha = np.clip(across * up * bar * fold, 0, 1)
    img = Image.fromarray((255 * alpha).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    write("kitchen-sun", Image.merge("LA", (Image.new("L", img.size, 255), img)), [280, 260])


if __name__ == "__main__":
    for n, how in STEAM.items():
        steam(n, *how)
    dark()
    sun()
    print("wrote", ", ".join([*STEAM, "kitchen-sun", "kitchen-dark", "kitchen-stove-dark", "kitchen-pane-dark"]))
