"""The water, the boat and its mirror image for scenes/quiet-reeds (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/reeds.py

It reads two files in ~/.cache/bentfables/sources: `emerson-boat.png`
("Rowing Home the Schoof-Stuff", Cleveland Museum of Art 1983.206, CC0) and
`schoof-boat-mask.png` (the mask of the boat by `bent cut mask`, of the box
BOAT). It writes:

- `reeds-water`: the photo without the boat. The place is filled with the
  water and the shore beside it (D6, D39).
- `reeds-boat`: the boat with the man, his reeds and his oars.
- `reeds-mirror`: what is darker than that water, as a dark sheet in strips,
  so that it can move as a mirror image on still water does.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402
from own_place import fill  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
CROP = (62, 52, 4944, 2436)  # the photo without the edge of its page
BOAT = (1330, 470)
# On the water: the mirror image, the loose reeds, and the images of the oars.
DARK = [[(2060, 1440), (2060, 1880), (2110, 1960), (2410, 1880), (2430, 2030), (2520, 2080), (2530, 2330), (2760, 2330),
         (2760, 2070), (2930, 1960), (3000, 1770), (3500, 1720), (3900, 1640), (3880, 1240), (3700, 1120), (3000, 1400)],
        [(1370, 1260), (1370, 1350), (1800, 1480), (2190, 1580), (2190, 1440), (1760, 1300)],
        [(3700, 1500), (3700, 1650), (4300, 1590), (4760, 1560), (4760, 1440), (4300, 1400)],
        [(3450, 830), (3450, 960), (3800, 1010), (3850, 1240), (4040, 1220), (4040, 1130), (3860, 1000)],
        [(2690, 730), (2690, 860), (2960, 960), (3500, 960), (3500, 820), (3100, 810), (2800, 840)]]
STRIPS, FIRST = 15, 1290  # the strips begin a little above the water line


def main():
    img = Image.open(SRC / "emerson-boat.png").convert("L")
    # The old print is grey: give it back its light and its dark.
    img = img.point([min(255, max(0, round(14 + (v - 44) * 218 / 156))) for v in range(256)])
    photo = np.asarray(img, float)
    mask = Image.new("L", img.size, 0)
    mask.paste(Image.open(SRC / "schoof-boat-mask.png").convert("L"), BOAT)
    # The mask goes on into the mirror image: the hull ends at the water line.
    line = Image.new("L", img.size, 0)
    ImageDraw.Draw(line).polygon([(2170, 1585), (2600, 1555), (2990, 1500), (3300, 1420), (3500, 1330), (3700, 1290),
                                  (3700, 1800), (2050, 1800), (2050, 1570)], fill=255)
    off = np.asarray(line.filter(ImageFilter.GaussianBlur(3)), float) / 255
    boat = np.asarray(mask, float) / 255 * (1 - off)

    page = Image.fromarray((boat * 255).astype(np.uint8)).point(lambda v: 255 if v > 12 else 0)
    for points in DARK:
        ImageDraw.Draw(page).polygon(points, fill=255)
    for _ in range(3):
        page = page.filter(ImageFilter.MaxFilter(9))
    hole = np.asarray(page) > 0

    # The far shore: each row goes on from beside the hole. The open water: soft.
    rows = photo.copy()
    for y in np.nonzero(hole[:1080].any(axis=1))[0]:
        xs = np.nonzero(hole[y])[0]
        for run in np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1):
            got = fill(photo[y], run)
            if got is not None:
                rows[y, run] = got
    # Pieces of the same photo, moved: the far shore behind the hat (also over
    # the tree there, or a ring of it stays), and the reeds at the right.
    whole = np.zeros(photo.shape)
    for (x0, y0, x1, y1), (mx, my), wide in (((2330, 380, 2860, 742), (470, 0), 1), ((3330, 748, 3760, 900), (400, 0), 0)):
        piece = Image.new("L", img.size, 0)
        ImageDraw.Draw(piece).rectangle((x0, y0, x1, y1), fill=255)
        t = np.asarray(piece.filter(ImageFilter.GaussianBlur(24 if wide else 12)), float) / 255
        rows = rows * (1 - t) + np.roll(photo, (-my, -mx), (0, 1)) * t
        whole = np.maximum(whole, t * wide)
        reeds = t
    # Not the dark tone right beside the boat, and not the shore.
    wide = page
    for _ in range(4):
        wide = wide.filter(ImageFilter.MaxFilter(11))
    open_water = (np.asarray(wide) == 0) & (blur(photo, 12) > 145)
    soft = beside(photo, open_water, (30, 80, 200, 500))
    grain = photo[1900:2156, 300:812] - blur(photo[1900:2156, 300:812], 3)
    soft += np.tile(grain, (10, 10))[: img.height, : img.width]
    k = ramp((np.arange(img.height)[:, None] - 752) / 50) * (1 - reeds)
    edge = np.maximum(np.asarray(page.filter(ImageFilter.GaussianBlur(8)), float) / 255, hole)
    edge = np.maximum(edge, whole)
    water = photo * (1 - edge) + (rows * (1 - k) + soft * k) * edge

    def cut(a):
        return a[CROP[1]:CROP[3], CROP[0]:CROP[2]]

    write("reeds-water", Image.fromarray(np.clip(cut(water), 0, 255).astype(np.uint8)), [0, 0])

    box = Image.fromarray((boat * 255).astype(np.uint8)).getbbox()
    la = Image.merge("LA", (img, Image.fromarray((boat * 255).astype(np.uint8)))).crop(box)
    write("reeds-boat", la, [CROP[0] - box[0], CROP[1] - box[1]])

    # How much darker than the water, only where the hole is and not the boat.
    smooth = np.asarray(img.filter(ImageFilter.GaussianBlur(1.5)), float)
    dark = np.clip(1 - (smooth - 10) / np.maximum(blur(water, 4) - 10, 1), 0, 1)
    near = np.asarray(page.filter(ImageFilter.GaussianBlur(10)), float) / 255
    dark = ramp((dark - 0.05) / 0.2) * dark * near
    dark[:716] = dark[:900, :2830] = 0  # the shore and its image are not the boat
    # The mirror image goes on a little under the hull, so that no light seam shows.
    inner = Image.fromarray((boat * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(15))
    dark *= 1 - np.asarray(inner, float) / 255
    d = ROOT / "assets/reeds-mirror"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    ys, xs = np.nonzero(dark > 0.02)
    x0, x1, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.max()) + 1
    parts, step, over = [], (y1 - FIRST) / STRIPS, 56
    # Two strips over each other are as dark as one: (1 - a)(1 - b) stays the same.
    rows_y = np.arange(img.height)[:, None]
    for i in range(STRIPS):
        a, b = FIRST + i * step, FIRST + (i + 1) * step
        up = np.ones_like(rows_y, float) if i == 0 else np.clip((rows_y - a + over / 2) / over, 0, 1)
        down = np.ones_like(rows_y, float) if i == STRIPS - 1 else np.clip((b + over / 2 - rows_y) / over, 0, 1)
        top = int(ys.min()) if i == 0 else int(a - over)
        end = min(img.height, int(b + over))
        alpha = Image.fromarray(((1 - (1 - np.minimum(dark, 0.995)) ** (up * down)) * 255)[top:end, x0:x1].astype(np.uint8))
        name = f"strip{i + 1}"
        Image.merge("LA", (Image.new("L", alpha.size, 10), alpha)).save(d / f"parts/{name}.png", optimize=True)
        pin = [CROP[0] - x0, CROP[1] - top]
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": pin, "at": [0, 0], "z": i + 1})
    rig = {"format": "bentfables-rig 1", "name": "reeds-mirror", "parts": parts}
    (d / "reeds-mirror.rig.json").write_text(json.dumps(rig, indent=2) + "\n")
    print("wrote reeds-water, reeds-boat, reeds-mirror", box, (x0, int(ys.min()), x1, y1))


if __name__ == "__main__":
    main()
