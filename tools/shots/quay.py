"""The shade of a cloud, and the sky over it, for scenes/quiet-quay (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/quay.py

`cloud-shade` is the outline of the real cloud `photo-cloud-big`, very soft
and dark. It lies wide over a scene and goes with the wind. `quay-sky` is the
sky of `bg-quay-men` alone. It lies over the shade, because a shade falls on
the water and the men, and hardly on the sky. It always writes the same files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, write  # noqa: E402

# The backs of the men, in the photo (5044 px wide, from y 150). Their pale
# jumpers have the tone of the sky, so the sky must not run into them.
MEN = [[(870, 1900), (915, 1680), (1000, 1545), (1085, 1480), (1140, 1480), (1270, 1510), (1400, 1610), (1450, 1800), (1450, 2100), (870, 2100)],
       [(1400, 1500), (1500, 1520), (1570, 1700), (1570, 2100), (1430, 2100)],
       [(1560, 1590), (1610, 1545), (1700, 1545), (1770, 1610), (1800, 2100), (1560, 2100)],
       [(1800, 1720), (1890, 1550), (1960, 1500), (2050, 1500), (2130, 1540), (2230, 1700), (2230, 2100), (1800, 2100)],
       [(2190, 1260), (2350, 1210), (2390, 1360), (2540, 1500), (2560, 2100), (2200, 2100), (2240, 1700), (2180, 1500)],
       [(2560, 1540), (2720, 1400), (3050, 1390), (3190, 1510), (3310, 1800), (3310, 2100), (2450, 2100)],
       [(3350, 1480), (3470, 1350), (3640, 1260), (3770, 1250), (3910, 1470), (3930, 2100), (3350, 2100)]]


def sky():
    photo = Image.open(ROOT / "assets/bg-quay-men/parts/bg.png").convert("L")
    small = photo.resize((720, 540), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(1.2))
    # Out from the top, as far as the tone stays the sky's.
    free = small.point(lambda v: 255 if 128 < v < 186 else 0)
    ImageDraw.Draw(free).rectangle((0, 262, 720, 540), fill=0)  # the far land
    for man in MEN:
        ImageDraw.Draw(free).polygon([(x * 720 / 5044, (y - 150) * 720 / 5044) for x, y in man], fill=0)
    for x in (20, 300, 560, 700):
        if free.getpixel((x, 6)) == 255:
            ImageDraw.floodfill(free, (x, 6), 128)
    mask = free.point(lambda v: 255 if v == 128 else 0)
    # Grain leaves small holes. Then a step back from the heads, and soft.
    mask = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.4))
    fade = np.clip((264 - np.arange(540)[:, None]) / 40, 0, 1)
    alpha = Image.fromarray((np.asarray(mask, float) * fade).astype(np.uint8))
    write("quay-sky", Image.merge("LA", (photo, alpha.resize(photo.size, Image.Resampling.BICUBIC))), [0, 0])


if __name__ == "__main__":
    cloud = Image.open(ROOT / "assets/photo-cloud-big/parts/body.png").convert("LA")
    page = Image.new("L", (900, 700), 0)
    small = cloud.getchannel("A").resize((620, 440), Image.Resampling.LANCZOS)
    page.paste(small, (140, 130))
    # The side that the wind blows to is sharper than the tail.
    near, far = (np.asarray(page.filter(ImageFilter.GaussianBlur(b)), float) for b in (26, 60))
    k = np.linspace(0, 1, 900)[None, :]
    alpha = Image.fromarray((far * (1 - k) + near * k).astype(np.uint8))
    write("cloud-shade", Image.merge("LA", (Image.new("L", page.size, 8), alpha)), [450, 350])
    sky()
    print("wrote cloud-shade, quay-sky")
