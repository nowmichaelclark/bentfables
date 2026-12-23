#!/usr/bin/env python3
"""Hide a figure in its own photo, so that the photo can be its background (B-055).

    ~/.cache/bentfables/venv/bin/python -I tools/own_place.py PHOTO MASK \\
        X0,Y0,X1,Y1 BOX OUT.png [DIVIDE]

The cut figure then stands in front of the place that it comes from, in the
same light. MASK is the figure's mask before `bent cut joint` trims it.
X0,Y0,X1,Y1 is where the mask lies in the photo, in shares (0.2,0.08,0.7,0.97).
BOX is the part of the photo to keep, 4:3, in photo pixels. DIVIDE makes a big
scan smaller. Each row of the figure is filled with the pixels beside it,
mirrored from the edge of the outline: nothing is drawn or made up (D6, D39).
Then `bent backdrop OUT.png` makes the background. Only a few pixels at the
edge ever show, because the figure stands in front.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None  # the scans are the size of 150 million pixels


def fill(row, run):
    """The pixels for one run of the figure in one row."""
    w, left, right = len(row), run[0], run[-1]
    a = row[np.clip(np.abs(2 * (left - 1) - run), 0, w - 1)] if left > 2 else None
    far = 2 * (right + 1) - run
    far = np.where(far >= w, 2 * (w - 1) - far, far)
    b = row[np.clip(far, 0, w - 1)] if right < w - 3 else None
    if a is None or b is None:
        return b if a is None else a
    t = np.clip(((run - left) / max(1, right - left) - 0.35) / 0.3, 0, 1)
    t = t * t * (3 - 2 * t)
    return a * (1 - t) + b * t


def main():
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    photo, mask, share, box, out = sys.argv[1:6]
    div = int(sys.argv[6]) if len(sys.argv) == 7 else 1
    img = Image.open(Path(photo).expanduser()).convert("L")
    w, h = img.size
    x0, y0, x1, y1 = (round(float(v) * s) for v, s in zip(share.split(","), (w, h, w, h)))
    page = Image.new("L", (w // div, h // div), 0)
    page.paste(Image.open(mask).convert("L").resize(((x1 - x0) // div, (y1 - y0) // div)),
               (x0 // div, y0 // div))
    box = [int(v) // div for v in box.split(",")]
    img = img.resize(page.size, Image.Resampling.LANCZOS).crop(box)
    page = page.crop(box)
    wide = max(5, 2 * (img.width // 260) + 1)
    figure = np.asarray(page.filter(ImageFilter.MaxFilter(wide))) > 20
    old = np.asarray(img, float)
    new = old.copy()
    for y in range(old.shape[0]):
        xs = np.nonzero(figure[y])[0]
        for run in np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1):
            if len(run):
                got = fill(old[y], run)
                if got is not None:
                    new[y, run] = got
    soft = Image.fromarray((figure * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    soft = np.asarray(soft, float) / 255
    Image.fromarray(np.round(old * (1 - soft) + new * soft).astype(np.uint8)).save(Path(out).expanduser())
    print(f"{out}: {img.width}x{img.height}")


if __name__ == "__main__":
    main()
