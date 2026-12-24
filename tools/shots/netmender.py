"""A net mender on the dunes, under a sky that goes by, for scenes/quiet-net-mender (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/netmender.py

It reads two files in ~/.cache/bentfables/sources: `netmender.jpg` ("The Net
Mender", 1894, Alfred Stieglitz, Art Institute of Chicago 66261, CC0, 3000 x
2321 px) and `netmender-mask.png` (the woman and her net by `bent cut mask`,
of the box CUT). It writes, with the pin of [0, 0] of the dunes:

- `dunes-land`: the land, clear above the horizon. She does not move, so
  nothing is filled behind her there.
- `dunes-sky`: the photo's own sky without her, at half the size, and then the
  same sky once more, so that it can go by for a long time.
- `dunes-far-sky`: only its light and shade, at a quarter of the size.
- `net-mender`: the woman with her net, as in the photo.
- `dunes-grass-1` to `-9`: tufts of the dune grass, each with its foot.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
CUT = (450, 480, 2450, 1900)
X0, Y0, U = 24, 38, 2880 / 1352  # the outlines are in a view of the photo, 1400 wide
LAP = 1500  # px
RIDGE = [(24, 553), (120, 552), (200, 555), (270, 559), (350, 566), (640, 570), (700, 565), (760, 561), (830, 556), (900, 562), (970, 570), (1050, 564), (1130, 557), (1250, 560), (1376, 562)]
GRASS = [([(150, 720), (180, 640), (225, 630), (225, 740)], (190, 738)), ([(60, 760), (70, 690), (150, 690), (150, 790), (80, 800)], (105, 795)),
         ([(320, 840), (350, 780), (450, 770), (450, 860), (330, 870)], (390, 862)), ([(230, 950), (250, 880), (370, 860), (390, 960), (290, 980)], (310, 972)),
         ([(610, 870), (615, 805), (700, 830), (725, 890), (640, 905)], (668, 898)), ([(740, 960), (745, 880), (850, 880), (900, 960), (820, 1010)], (820, 1000)),
         ([(1040, 920), (1050, 850), (1200, 845), (1210, 930), (1100, 940)], (1120, 932)), ([(1220, 800), (1225, 720), (1300, 720), (1310, 800)], (1262, 798)),
         ([(690, 1078), (700, 990), (790, 985), (800, 1078)], (742, 1076))]


def at(points):
    return [((x - X0) * U, (y - Y0) * U) for x, y in points]


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def side(a, radius):
    """Soft only from left to right: high clouds lie flat."""
    r = max(1, round(radius))
    for _ in range(3):
        wide = np.pad(a, ((0, 0), (r + 1, r)), mode="reflect").cumsum(1)
        a = (wide[:, 2 * r + 1:] - wide[:, :-2 * r - 1]) / (2 * r + 1)
    return a


def layer(name, picture, alpha, step):
    la = Image.merge("LA", (grey(picture // step * step), grey(alpha * 255)))
    seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    box = seen.getbbox()
    write(name, Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "netmender.jpg").convert("L")
    mask = Image.new("L", img.size, 0)
    mask.paste(Image.open(SRC / "netmender-mask.png").convert("L"), CUT[:2])
    k = img.width / 1400
    box = (X0 * k, Y0 * k, (X0 + 1352) * k, (Y0 + 1014) * k)
    raw = np.asarray(img.resize((W, H), Image.Resampling.LANCZOS, box=box), float)
    her = np.asarray(mask.resize((W, H), Image.Resampling.LANCZOS, box=box), float).clip(0, 255) / 255
    lo, hi = np.percentile(raw, (0.2, 99.95))
    t = np.clip((raw - lo) / (hi - lo), 0, 1)
    photo = t**1.02 * 228 + 9
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    line = np.interp(np.arange(W) / U + X0, *zip(*RIDGE))[None, :]
    line = (line - Y0) * U

    near = np.asarray(grey(her * 255).filter(ImageFilter.MaxFilter(25)), float) > 5
    open_sky = ~near & (y < line - 14)
    sky = beside(photo, open_sky, (12, 40, 110, 260, 500))
    keep = blur(open_sky.astype(float), 9) * open_sky
    sky = blur(photo, 4) * keep + sky * (1 - keep)
    # The filled place gets the soft forms of the sky beside it, or round shapes would show.
    form = blur(sky, 5) - blur(sky, 90)
    fine = np.roll(form, round(330 * U), 1) * np.roll(keep, round(330 * U), 1)
    sky = sky * keep + (blur(sky, 60) + fine * ramp((x - 330 * U) / 40)) * (1 - keep)
    sky = blur(sky, 3)
    tall = round((575 - Y0) * U)
    sky = sky[:tall]
    # The sky, and then the same sky again with a wide soft overlap. Before that, the light
    # from left to right is made even, or the join would show.
    rows = sky.mean(1, keepdims=True)
    even = sky - 0.85 * (blur(sky, 420) - blur(np.repeat(rows, W, 1), 420))

    def long(q):
        out = np.zeros((tall, 2 * W - LAP))
        w = np.clip(np.arange(W)[None, :] / LAP, 0, 1)
        w = w * w * (3 - 2 * w)
        out[:, :W] = q
        out[:, W - LAP:] = out[:, W - LAP:] * (1 - w) + q * w
        return out

    rows = rows[:tall]
    even = rows + 1.35 * (even - rows)  # the clouds a little clearer
    high = 1 - ramp((np.arange(tall)[:, None] - 330) / 420)
    # The high clouds: a piece of the same sky without anybody in it, drawn out sideways,
    # so that they lie flat and still have their own texture.
    x0, x1 = round(690 * U), round(1330 * U)
    drawn = np.asarray(Image.fromarray(even[:, x0:x1].astype(np.float32)).resize((W, tall), Image.Resampling.BICUBIC), float)
    drawn = side(drawn, 26)
    even = even * (1 - high) + drawn * high
    write("dunes-sky", grey(long(even)).resize((W - LAP // 2, tall // 2), Image.Resampling.LANCZOS), [0, 0])
    lie = side(blur(drawn[:, ::-1], 9), 60)
    soft = long(lie - blur(lie, 230))
    up = np.arange(tall)[:, None]
    a = np.clip(np.abs(soft) / 14, 0, 1) * ramp((tall - 200 - up) / 500)
    la = Image.merge("LA", (grey(np.where(soft > 0, 235.0, 18.0)), grey(a * 80)))
    write("dunes-far-sky", la.resize(((2 * W - LAP) // 4, tall // 4), Image.Resampling.LANCZOS), [0, 0])

    land = ramp((y - line + 3) / 10)
    layer("dunes-land", photo, land, 4)
    layer("net-mender", photo, her, 3)
    for i, (points, _) in enumerate(GRASS):
        layer(f"dunes-grass-{i + 1}", photo, shape(points, 11), 5)
    print("feet", [tuple(round(v) for v in at([f])[0]) for _, f in GRASS], "sky height", tall)


if __name__ == "__main__":
    main()
