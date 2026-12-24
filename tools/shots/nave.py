"""A great stone room, and one day of sun on its floor, for scenes/quiet-nave (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/nave.py

It reads `ely.jpg` in ~/.cache/bentfables/sources ("Ely Cathedral: Octagon
from South Transept, Chairs and Benches Removed", 1899, by Frederick H. Evans,
Art Institute of Chicago 215594, CC0, 3000 x 2297 px). It writes:

- `nave-room`: the photo, 2880 x 2160.
- `nave-windows`: the glass alone, to stay light when the room gets dark.
- `nave-pillar-left`, `nave-pillar-right`: a slant patch of sun on each.
- `nave-sun`: the shade on the floor with the light of high windows as holes
  in it. It is cut into strips. Strip i is the light that comes through the
  window at one height. The scene puts each strip where that light falls.
- `nave-bird`: the outline of `hawk-swooping`, small and soft, as a shadow.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
TOP, U = 22, 2880 / 1400  # the outlines are in a view of the photo, 1400 wide
GLASS = [[(76, 0), (108, 0), (108, 160), (76, 160)], [(182, 0), (280, 0), (276, 190), (182, 182)], [(74, 255), (96, 275), (96, 432), (74, 432)],
         [(188, 440), (188, 300), (205, 276), (230, 270), (255, 285), (268, 310), (268, 446)], [(195, 614), (195, 520), (222, 500), (250, 520), (252, 614)],
         [(572, 72), (572, 0), (790, 0), (790, 58)], [(1040, 215), (1072, 215), (1072, 300), (1040, 300)], [(1145, 0), (1190, 0), (1190, 26), (1145, 22)]]
FLOOR = [(70, 735), (330, 738), (415, 762), (600, 765), (735, 775), (830, 776), (915, 777), (1190, 808), (1245, 825), (1232, 880), (1222, 905),
         (1245, 925), (1400, 940), (1400, 1080), (100, 1080), (116, 1040), (92, 962), (92, 905), (70, 885)]
PILLARS = {"left": [(0, 330), (70, 420), (70, 760), (0, 700)], "right": [(1262, 420), (1400, 330), (1400, 700), (1262, 760)]}
N, WIDE, STEP, OVER = 20, 2600, 14, 8  # strips; the size of the sheet; px for each strip


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([(x * U, (y - TOP) * U) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def layer(name, picture, alpha):
    la = Image.merge("LA", (grey(picture // 2 * 2), grey(alpha * 255)))
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    write(name, la.crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "ely.jpg").convert("L")
    k = img.width / 1400
    img = img.resize((W, H), Image.Resampling.LANCZOS, box=(0, TOP * k, img.width, min((TOP + 1050) * k, img.height)))
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.3, 99.7))
    room = np.clip((raw - lo) / (hi - lo), 0, 1.05) ** 0.92 * 214 + 9
    # The floor always lies under the sheet of shade: what the sun meets there may be bright.
    floor = shape(FLOOR, 2)
    # And the stones must show in the sun: more light on the raised ones, less in the joints.
    stones = 255 * (np.clip(room, 0, 235) / 235) ** 0.8
    stones = stones + 0.95 * (stones - blur(stones, 26)) + 0.6 * (stones - blur(stones, 5))
    room = room * (1 - floor) + np.clip(stones, 8, 242) * floor
    write("nave-room", grey(room // 3 * 3), [0, 0])

    glass = np.maximum.reduce([shape(p, 3) for p in GLASS]) * ramp((blur(room, 1) - 120) / 60)
    layer("nave-windows", np.clip(room * 1.05, 0, 236), glass)
    for side, points in PILLARS.items():
        layer(f"nave-pillar-{side}", 255 * (np.clip(room, 0, 232) / 232) ** 0.7, shape(points, 26))

    # The light of three groups of three tall windows with a point, in 200 px for each metre-like unit.
    tall = N * STEP
    page = Image.new("L", (WIDE, tall), 255)
    d = ImageDraw.Draw(page)
    for group in (-1.75, 0, 1.75):
        for j in (-1, 0, 1):
            x = WIDE / 2 + (group + j * 0.33) * 200
            half, top = 25 if j else 28, tall - (4 if j else 0)
            d.polygon([(x - half, 6), (x + half, 6), (x + half, top - 60), (x + half * 0.72, top - 28), (x, top - 3), (x - half * 0.72, top - 28), (x - half, top - 60)], fill=0)
            d.rectangle((x - 1, 0, x + 1, tall), fill=150)
            for y in range(50, tall, 50):
                d.rectangle((x - half, y, x + half, y), fill=130)
    page = np.asarray(page.filter(ImageFilter.GaussianBlur(2.1)), float) / 255
    # Row 0 is the lowest light of the window, which falls nearest to it: it goes to the bottom.
    page = page[::-1]
    folder = ROOT / "assets/nave-sun"
    (folder / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    full = np.pad(np.minimum(page, 0.996), ((OVER, OVER), (0, 0)), constant_values=0.996)
    rows = np.arange(tall + 2 * OVER)[:, None] - OVER
    for i in range(N):
        a, b = tall - (i + 1) * STEP, tall - i * STEP  # strip 0 is the nearest one
        up, down = np.clip((rows - a) / OVER + 0.5, 0, 1), np.clip((b - rows) / OVER + 0.5, 0, 1)
        y0, y1 = a, b + 2 * OVER
        alpha = (1 - (1 - full) ** (up * down))[y0:y1]
        name = f"strip{i + 1}"
        Image.merge("LA", (Image.new("L", (WIDE, y1 - y0), 6), grey(alpha * 255))).save(folder / f"parts/{name}.png", optimize=True)
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": [WIDE // 2, OVER + STEP // 2], "at": [0, 0], "z": i + 1})
    # All that lies nearer than the light, and all that lies farther.
    for name, z in (("near", N + 1), ("far", N + 2)):
        t = np.arange(400)[:, None] * np.ones((1, 60))
        edge = np.clip((t if name == "near" else 399 - t) / OVER + 0.0, 0, 1)
        alpha = 1 - (1 - 0.996) ** edge
        Image.merge("LA", (Image.new("L", (60, 400), 6), grey(alpha * 255))).save(folder / f"parts/{name}.png", optimize=True)
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": [30, OVER // 2 if name == "near" else 400 - OVER // 2], "at": [0, 0], "z": z})
    (folder / "nave-sun.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "nave-sun", "parts": parts}, indent=2) + "\n")

    mask = Image.open(ROOT / "assets/hawk-swooping/mask.png").convert("L")
    mask = mask.resize((200, round(200 * mask.height / mask.width)), Image.Resampling.LANCZOS)
    pad = Image.new("L", (260, mask.height + 60), 0)
    pad.paste(mask, (30, 30))
    write("nave-bird", Image.merge("LA", (Image.new("L", pad.size, 6), pad.filter(ImageFilter.GaussianBlur(10)))), [130, pad.height // 2])
    print("wrote nave-room and its light")


if __name__ == "__main__":
    main()
