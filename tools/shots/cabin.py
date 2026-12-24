"""The light of scenes/quiet-cabin (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/cabin.py

`cabin-dark` is the night over `bg-ga-cabin`. `cabin-fire` is the light in the
open door: it lies only on the black of the photo, so the rail in the room
stands dark in front of it. `cabin-spill` is a piece of the same photo,
lighter, with a soft edge: the door posts, the step and the ground that the
light reaches. `cabin-someone` is the outline of `old-walker`, soft and dark:
the shadow of somebody in the room. It always writes the same files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp, write  # noqa: E402

PHOTO = Image.open(ROOT / "assets/bg-ga-cabin/parts/bg.png").convert("L")
DOOR = [(1684, 1070), (1852, 1074), (1858, 1672), (1716, 1630)]
BOX = (1150, 960, 2450, 2160)
# The posts, the step, and the light that opens out on the ground.
POSTS = [(1645, 1050), (1965, 1050), (1985, 1700), (1660, 1740)]
GROUND = [(1700, 1690), (1900, 1690), (2200, 2160), (1420, 2160)]


def sheet(alpha, tone, blur=0):
    img = Image.fromarray((255 * np.clip(alpha, 0, 1)).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(blur)) if blur else img
    return Image.merge("LA", (tone if isinstance(tone, Image.Image) else Image.new("L", img.size, tone), img))


def shape(points, blur):
    page = Image.new("L", (BOX[2] - BOX[0], BOX[3] - BOX[1]), 0)
    ImageDraw.Draw(page).polygon([(x - BOX[0], y - BOX[1]) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(blur)), float) / 255


def main():
    # The night: the wood and the ground go first, the sky in the trees last.
    x, y = np.meshgrid(np.arange(720) * 4 + 2, np.arange(540) * 4 + 2)
    light = 0.10 + 0.10 * ramp((900 - y) / 900)
    write("cabin-dark", sheet(1 - light, 5), [360, 270])

    photo = PHOTO.crop(BOX)
    v = np.asarray(photo, float)
    gx, gy = np.meshgrid(np.arange(BOX[0], BOX[2]), np.arange(BOX[1], BOX[3]))
    # Brightest low at the left, where the hearth is.
    fire = 0.16 + 0.84 * np.exp(-(((gx - 1690) / 120) ** 2 + ((gy - 1520) / 230) ** 2))
    fire *= shape(DOOR, 2) * ramp((78 - v) / 46)
    write("cabin-fire", sheet(fire * 0.95, 236, 1.5), [650, 600])

    posts = shape(POSTS, 9) * (0.55 + 0.45 * ramp((gx - 1840) / 60))
    far = np.clip(1 - (gy - 1690) / 470, 0, 1)
    # Near the step the edge of the light is clear. Far from it, it is soft.
    near = np.clip((gy - 1700) / 300, 0, 1)
    fan = shape(GROUND, 24) * (1 - near) + shape(GROUND, 85) * near
    # The grass takes the light unevenly, as the photo shows it.
    rough = 0.55 + 0.45 * ramp((v - 70) / 90)
    ground = fan * far ** 1.7 * (gy > 1600) * rough
    lit = Image.fromarray(np.clip(v * 1.25 + 14, 0, 255).astype(np.uint8))
    write("cabin-spill", sheet(np.maximum(posts, ground) * 0.9, lit, 3), [650, 600])

    who = Image.open(ROOT / "assets/old-walker/mask.png").convert("L")
    who = who.resize((round(who.width * 900 / who.height), 900))
    page = Image.new("L", (who.width + 120, 1020), 0)
    page.paste(who, (60, 60))
    soft = np.asarray(page.filter(ImageFilter.GaussianBlur(24)), float) / 255
    write("cabin-someone", sheet(soft * 0.7, 8), [page.width // 2, 960])


if __name__ == "__main__":
    main()
    print("wrote cabin-dark, cabin-fire, cabin-spill, cabin-someone")
