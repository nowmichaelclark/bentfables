"""The figures of scenes/quiet-washday: cloths cut out of one old photo (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/washday.py

It reads ~/.cache/bentfables/sources/washday.tif (Cleveland Museum of Art,
2010.10, CC0) and writes assets/wash-line, assets/wash-arms and
~/.cache/bentfables/sources/washday-place.png, the photo without them, for
`bent backdrop`. Points are in thousandths of the photo's width.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from own_place import fill  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
# name: outline, the pin on the line, the number of strips from top to bottom
# (each hangs on the one above, so a wave can run down), the
# darkest grey that is still cloth (or None: the outline alone)
CLOTHS = {
    "sheet": ([(46, 247), (180, 220), (184, 222), (201, 372), (193, 381), (130, 394), (54, 408),
               (50, 390), (37, 387), (42, 330)], (113, 236), 7, 95),
    "sock": ([(789, 281), (807, 281), (817, 345), (812, 352), (799, 350), (788, 342)], (798, 283), 3, 85),
    "cloth": ([(836, 286), (927, 295), (925, 350), (918, 369), (899, 364), (869, 337), (848, 354),
               (836, 326)], (881, 291), 5, 80),
    "towel": ([(930, 297), (988, 299), (982, 362), (930, 362)], (959, 299), 5, 70),
}
ARMS = [(362, 318), (376, 306), (392, 316), (402, 338), (418, 350), (441, 358), (449, 364), (449, 376),
        (445, 392), (449, 466), (399, 466), (398, 384), (408, 378), (404, 368), (384, 356), (364, 343)]


def main():
    img = Image.open(SRC / "washday.tif").convert("L")
    k = img.width / 1000
    light = np.asarray(img.filter(ImageFilter.GaussianBlur(5)), float)

    q = 4  # the masks are made on a small copy: big filters are slow
    small = light[::q, ::q]

    def mask(points, dark):
        page = Image.new("L", small.shape[::-1], 0)
        ImageDraw.Draw(page).polygon([(x * k / q, y * k / q) for x, y in points], fill=255)
        if dark:
            m = (np.asarray(page) > 0) & (small > dark)
            page = Image.fromarray((m * 255).astype(np.uint8))
            # Close the small dark spots, such as the folds and the holes.
            page = page.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(11))
        big = page.filter(ImageFilter.GaussianBlur(1)).resize(img.size, Image.Resampling.BICUBIC)
        return np.asarray(big) > 127

    old, gone = np.asarray(img, float), np.zeros(light.shape, bool)
    parts, arms = [], []
    d = ROOT / "assets/wash-line/parts"
    d.mkdir(parents=True, exist_ok=True)

    def save(m, folder, name, top=0.0, low=1e9):
        m = m.copy()
        m[:int(top * k)] = m[min(int(low * k), len(m)):] = False
        soft = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
        x0, y0, x1, y1 = Image.fromarray(m).getbbox()
        box = (x0 - 8, y0 - 8, x1 + 8, y1 + 8)
        Image.merge("LA", (img, soft)).crop(box).save(folder / f"{name}.png", optimize=True)
        return box

    def part(name, box, pin, z, parent, at):
        p = {"name": name, "file": f"parts/{name}.png", "z": z,
             "pin": [round(pin[0] * k) - box[0], round(pin[1] * k) - box[1]], "at": at}
        return p | ({"parent": parent, "limit": [-6, 6]} if parent else {})

    hung = np.zeros(light.shape, bool)
    for name, (points, pin, strips, dark) in CLOTHS.items():
        m = mask(points, dark)
        hung |= m
        gone |= m
        ys = np.nonzero(m.any(axis=1))[0] / k
        # The first strip is higher, because the top edge of a cloth slants.
        cuts = np.linspace(max(ys[0] + 12, pin[1] + 14), ys[-1], strips + 1)[:-1]
        parent, above = None, None
        for i in range(strips):
            top = cuts[i] if i else 0
            low = cuts[i + 1] + 4 if i + 1 < strips else 1e9
            part_name = f"{name}_{i + 1}" if i else name
            box = save(m, d, part_name, top, low)
            at = (pin[0], top + 2) if i else pin
            spot = [round(v * k) for v in at]
            if above:
                spot = [spot[0] - above[0], spot[1] - above[1]]
            parts.append(part(part_name, box, at, 4 + i, parent, spot))
            parent, above = part_name, box
    e = ROOT / "assets/wash-arms/parts"
    e.mkdir(parents=True, exist_ok=True)
    m = mask(ARMS, None)
    gone |= m
    box = save(m, e, "body")
    arms.append(part("body", box, (372, 318), 4, None, [round(372 * k), round(318 * k)]))
    for name, ps in (("wash-line", parts), ("wash-arms", arms)):
        rig = {"format": "bentfables-rig 1", "name": name, "parts": ps}
        (ROOT / f"assets/{name}/{name}.rig.json").write_text(json.dumps(rig, indent=2) + "\n")

    # Behind the cloths: from above and below (leaves, grass). Behind the arms:
    # from the sides.
    out = old
    for m, down, by in ((hung, True, 18), (gone & ~hung, False, 6)):
        wide = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(by))
        wide = wide.point(lambda v: 255 if v > 12 else 0)
        base, where = (out.T, np.asarray(wide).T > 0) if down else (out, np.asarray(wide) > 0)
        new = base.copy()
        for y in np.nonzero(where.any(axis=1))[0]:
            xs = np.nonzero(where[y])[0]
            for run in np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1):
                got = fill(base[y], run)
                if got is not None:
                    new[y, run] = got
        new = new.T if down else new
        t = np.asarray(wide.filter(ImageFilter.GaussianBlur(3)), float) / 255
        out = out * (1 - t) + new * t
    out = np.round(out).astype(np.uint8)
    Image.fromarray(out).save(SRC / "washday-place.png")
    print(img.size, [p["name"] for p in parts + arms])


if __name__ == "__main__":
    main()
