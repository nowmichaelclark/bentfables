"""Real prints in snow, as light and shade only (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/tracks.py

`owl-print` and `mouse-tracks` come from two iNaturalist photos in
~/.cache/bentfables/sources. The soft tone of the snow goes away. What is
lighter than the snow round it becomes white, what is darker becomes black,
and the alpha says how much. So a print lies on any snow. Nothing is drawn.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
# name: the box in the photo, the outline to keep (in the box), its soft edge,
# the blur that is still snow, the smallest and the full difference
PRINTS = {
    "owl-print": ((270, 280, 1500, 1160),
                  [(20, 150), (120, 130), (330, 230), (440, 30), (560, 20), (720, 60), (740, 240), (830, 110),
                   (1000, 90), (1180, 150), (1190, 330), (1050, 560), (900, 690), (720, 700), (600, 640),
                   (440, 840), (380, 860), (200, 640), (60, 420)], 26, 60, 0.04, 0.30),
    "mouse-tracks": ((800, 130, 1140, 1330),
                     [(180, 10), (280, 10), (275, 500), (235, 900), (170, 1180), (50, 1180), (60, 900), (140, 500)],
                     14, 40, 0.07, 0.62),
}


def main():
    for name, (box, outline, edge, blur, low, full) in PRINTS.items():
        img = Image.open(SRC / f"{name}.jpg").convert("L").crop(box)
        v = np.asarray(img.filter(ImageFilter.GaussianBlur(blur / 22)), float)
        snow = np.asarray(img.filter(ImageFilter.GaussianBlur(blur)), float)
        d = (v - snow) / np.maximum(snow, 12)  # the photo is dark at its edges
        a = np.clip((np.abs(d) - low) / (full - low), 0, 1) ** 0.85
        page = Image.new("L", img.size, 0)
        ImageDraw.Draw(page).polygon(outline, fill=255)
        a *= np.asarray(page.filter(ImageFilter.GaussianBlur(edge)), float) / 255
        tone = Image.fromarray(np.where(d > 0, 255, 20).astype(np.uint8))
        out = Image.merge("LA", (tone, Image.fromarray((a * 255).astype(np.uint8))))
        write(name, out, [img.width // 2, img.height // 2])
        print("wrote", name, img.size)


if __name__ == "__main__":
    main()
