"""The shade of a wren on a window, for scenes/quiet-window (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/window.py

It reads, in ~/.cache/bentfables/sources/walk, `window96.jpg` ("At the Window",
Clarence H. White, 1896, Cleveland Museum of Art 1980.129, CC0, 2551 px wide)
and the masks (by `bent cut mask`) of three photos of Carolina wrens from
iNaturalist: `wr126`, `wr127` (observation 261641577) and `wr117` (observation
333919998). The person and the curtain are not cut and not changed. The wren is
added: it is not in the photo of 1896. It writes:

- `window-place`: the photo without the soft shade of one twig on the clear pane.
  It has half the size of the stage: a scene shows it at scale 2.
- `window-twig`: the shade of that twig, and more of it to the left, so that it
  can swing. Its joint is far outside the picture, at the left.
- `window-wren-up`, `-low`, `-bow`: the outline of the wren, soft like the other
  shades on the glass. The joint is between its feet.
- `window-wren-air`: the same, drawn out along its way, for one picture or two.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 0, 415, 1520  # the stage in pixels of the photo
U = W / WIDE
TWIG = [(0, 1218), (60, 1206), (120, 1183), (180, 1156), (240, 1132), (300, 1113), (330, 1108)]
BIRD = 142  # how long the wren is on the glass, in pixels of the photo


def main():
    raw = np.asarray(Image.open(SRC / "window96.jpg").convert("L"), float)
    h, w = raw.shape
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    tx, ty = zip(*TWIG)
    off = y - np.interp(x, tx, ty)

    # The shade of the twig: how much darker the pane is along it, without the lead lines.
    sy, sx = slice(1000, 1330), slice(0, 330)
    part, o = raw[sy, sx], off[sy, sx]
    lead = part < blur(part, 14) - 17
    lead = blur(lead.astype(float), 3) > 0.08
    clear = ~lead
    pane = beside(part, clear & (abs(o) > 34) & (abs(o) < 90), (10, 25, 60))
    soft = beside(part, clear, (5, 9, 16))
    dark = np.clip(1 - soft / pane, 0, 0.6) * ramp((40 - abs(o)) / 14) * ramp((325 - x[:, sx]) / 40)
    print("the twig takes", (100 * np.percentile(dark[abs(o) < 8], (20, 50, 80))).round(1), "% of the light")
    room = raw.copy()
    room[sy, sx] = part / (1 - dark)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1140, X0 : X0 + WIDE], (0.3, 99.7))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) * 222 + 9

    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
    big = np.asarray(Image.fromarray(room.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.LANCZOS, box=box), float)
    write("window-place", grey(tone(big) // 4 * 4 + 1), [0, 0])

    # The twig, a little clearer than in the print. To the left it goes on as a mirror of itself.
    tall, wide = 170, 640
    gx, gy = np.arange(wide)[None, :] - 310, np.arange(tall)[:, None] - 85
    fold = np.where(gx < 0, -gx, gx)
    line = np.interp(gx, (-310, 0, *tx[1:]), (1290, 1218, *ty[1:]))
    row = np.clip((np.interp(fold, tx, ty) + gy - 1000).round().astype(int), 0, dark.shape[0] - 1)
    band = dark[row, np.clip(fold, 0, 329) * np.ones((tall, 1), int)]
    size = (wide, 420)
    page = np.zeros((420, wide))
    for col in range(wide):
        top = int(round(line[0, col] - 1000 - 85)) + 40
        page[top : top + tall, col] = band[:, col]
    page = np.clip(blur(page, 1.2) * 4.6 - 0.05, 0, 0.36)
    img = Image.fromarray(page.astype(np.float32)).resize((round(size[0] * U), round(size[1] * U)), Image.Resampling.BICUBIC)
    a = np.asarray(img, float)
    one("window-twig", np.full(a.shape, 20.0), a, (0, (1290 - 1000 + 40) * U))

    # The wren. All three poses have one size: measured on the body, from beak to the root of the tail.
    for name, src, long, feet in (("up", "wr126", 1245, (1080, 1070)), ("low", "wr127", 1277, (1050, 1170)), ("bow", "wr117", 1510, (900, 1455))):
        m = np.asarray(Image.open(SRC / f"{src}-mask.png").convert("L"), float) / 255
        k = BIRD * U / (1245 if name != "bow" else 1330)
        img = Image.fromarray((m * 255).astype(np.uint8))
        img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
        pad = Image.new("L", (img.width + 80, img.height + 80), 0)
        pad.paste(img, (40, 40))
        a = np.asarray(pad.filter(ImageFilter.GaussianBlur(4.2)), float) / 255
        rng = np.random.default_rng(1896)
        mott = blur(rng.normal(size=a.shape), 9)
        a = a * (0.57 + 0.03 * mott / mott.std())
        joint = (feet[0] * k + 40, feet[1] * k + 40)
        one(f"window-wren-{name}", np.full(a.shape, 26.0), a, joint)
        if name == "low":
            big = np.pad(a, ((200, 200), (260, 260)))
            s = np.mean([np.roll(big, (round(-0.55 * d), d), (0, 1)) for d in range(-150, 151, 5)], axis=0)
            one("window-wren-air", np.full(s.shape, 26.0), np.clip(blur(s, 4) * 1.3, 0, 0.45), (joint[0] + 260, joint[1] + 200))


if __name__ == "__main__":
    main()
