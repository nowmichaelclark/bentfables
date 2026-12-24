"""Three young swallows wait in their nest, for scenes/quiet-swallows (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/nest.py line   # first: lay the photos over each other
    ~/.cache/bentfables/venv/bin/python tools/shots/nest.py        # then: the figures

It reads four photos of one nest in ~/.cache/bentfables/sources/walk
(iNaturalist observation 394554621, CC BY) and their masks by `bent cut mask`.
`line` fits a shift, a turn and a size for each photo, from many small blocks
of the nest, and writes them to sources/nest at the size of the stage. All
figures but `nest-parent-air` have the pin of [0, 0] of the stage: at scale 1
each bird sits where it sat. The birds are only cut out.

- `nest-place`: the roof and the nest without birds. Each photo shows what the
  birds hide in another. What no photo shows gets the soft dark beside it.
- `nest-wait-two`, `nest-wait-one`: beaks closed.
- `nest-beg-two`, `nest-beg-one`: beaks wide open. `one` is the bird at the right.
- `nest-beg-last`: `one` with a strip of its neighbour, for the time when only its beak is open.
- `nest-land`, `nest-land-parent`: the parent holds on to the nest, wings open.
- `nest-feed`, `nest-feed-parent`: the parent feeds one of them.
- `nest-parent-air`: the parent drawn out along its way, for one picture or two.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from doe import shift  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
IDS = {"beg": 723337694, "land": 723337739, "feed": 723337773, "wait": 723337829}
# Where a point of `beg` lies in each photo, roughly: size, right, down. `line` makes it exact.
FIRST = {"beg": (1, 0, 0), "land": (1, -128, 13), "feed": (1.006, -330, -41), "wait": (1.176, -245, -284)}
X0, Y0, WIDE = 120, 480, 1536  # the stage in pixels of the photo `beg`
W, H, U = 2880, 2160, 2880 / 1536


# The bird at the right, in pixels of the stage, and the parent.
ONE = {"wait": [(1570, 640), (1600, 620), (1700, 590), (1950, 590), (1950, 1130), (1580, 1130), (1602, 1030), (1602, 900), (1599, 810), (1592, 720)],
       "beg": [(1658, 602), (1685, 577), (1735, 547), (1752, 514), (1770, 500), (1800, 470), (1950, 470), (1950, 1130), (1585, 1130), (1600, 1040), (1630, 960), (1655, 900), (1650, 850), (1662, 780), (1658, 700)]}
PARENT = {"land": [(1950, 760), (1985, 722), (2060, 708), (2120, 703), (2400, 640), (2880, 700), (2880, 2160), (1900, 2160), (1870, 1250), (1882, 1000), (1893, 900), (1910, 872), (1978, 866), (1955, 800)],
          "feed": [(1825, 800), (1900, 788), (1950, 760), (1965, 700), (2100, 640), (2880, 600), (2880, 2160), (1870, 2160), (1850, 1250), (1850, 1015), (1822, 930), (1800, 840)]}


def line():
    photos = {n: Image.open(SRC / f"walk/sw{i}.jpg").convert("L") for n, i in IDS.items()}
    ref = np.asarray(photos["beg"], float)
    h, w = ref.shape
    for n, img in photos.items():
        size, dx, dy = FIRST[n]
        m = np.array([[size, 0, dx], [0, size, dy]], float)
        for k in range(5 if n != "beg" else 0):
            now = np.asarray(img.transform((w, h), Image.Transform.AFFINE, m.ravel(), Image.Resampling.BICUBIC), float)
            at, move = [], []
            big, far = (380, 90) if k < 2 else (180, 30)
            for y in range(1010, 1640 - big, 50):  # the nest and the beam under it, not the birds
                for x in range(10, w - big, 60):
                    a, b = ref[y:y + big, x:x + big], now[y:y + big, x:x + big]
                    if (b < 1).mean() > 0.02:
                        continue
                    sy, sx, q = shift(a, b)
                    if q > 0.05 and abs(sy) < far and abs(sx) < far:
                        at.append((x + big / 2, y + big / 2))
                        move.append((x + big / 2 - sx, y + big / 2 - sy))
            at, move = np.array(at, float), np.array(move, float)
            keep = np.ones(len(at), bool)
            for _ in range(8):
                one = np.c_[at, np.ones(len(at))]
                fit = np.linalg.lstsq(one[keep], move[keep], rcond=None)[0].T
                off = np.hypot(*(one @ fit.T - move).T)
                keep = off < max(1.5, 2.2 * np.median(off[keep]))
            m = m @ np.vstack([fit, [0, 0, 1]])
        if n != "beg":
            print(n, "blocks", keep.sum(), "of", len(keep), "off by", round(float(off[keep].mean()), 2), m.round(4).tolist())
        big = np.array([[m[0, 0] / U, m[0, 1] / U, m[0, 2] + m[0, 0] * X0 + m[0, 1] * Y0], [m[1, 0] / U, m[1, 1] / U, m[1, 2] + m[1, 0] * X0 + m[1, 1] * Y0]])
        for src, name in ((img, n), (Image.new("L", img.size, 255), n + "-there"), (Image.open(SRC / f"walk/sw{IDS[n]}-mask.png").convert("L"), n + "-mask")):
            src.transform((W, H), Image.Transform.AFFINE, big.ravel(), Image.Resampling.BICUBIC).save(SRC / f"nest/{name}.png")


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def cut(name, pic, alpha):
    alpha = np.where(alpha < 0.02, 0, alpha)
    write(name, Image.merge("LA", (grey(np.where(alpha > 0, pic, 0) // 3 * 3), grey(alpha * 255))), [0, 0])


def main():
    names = ["beg", "wait", "feed", "land"]
    raw = {n: np.asarray(Image.open(SRC / f"nest/{n}.png"), float) for n in names}
    bird = {n: np.asarray(Image.open(SRC / f"nest/{n}-mask.png"), float) / 255 for n in names}
    x, y = np.arange(W)[None, :], np.arange(H)[:, None]
    for n in names:  # only the birds: not the feathers of the nest, not a root under it
        left = {"beg": 690, "wait": 830, "land": 850, "feed": 850}[n]
        bird[n] = bird[n] * ((x > left) & (y < (1130 if n in ("beg", "wait") else H)))
        if n in ("beg", "wait"):
            bird[n] = bird[n] * (1 - ((x > 1805) & (y > 870)))
    there = {n: blur((np.asarray(Image.open(SRC / f"nest/{n}-there.png")) > 250).astype(float), 6) > 0.995 for n in names}
    wide = {n: blur(bird[n], 14) > 0.03 for n in names}
    # One light for all: each photo gets the soft light of `wait`, measured well away from the birds and their shade.
    pic, k = {"wait": raw["wait"]}, 8
    far = {n: blur(bird[n][::k, ::k], 110 / k) < 0.04 for n in names}
    for n in names:
        if n != "wait":
            both = (there[n] & there["wait"])[::k, ::k] & far[n] & far["wait"]
            r = beside((np.log(blur(raw["wait"], 12) + 8) - np.log(blur(raw[n], 12) + 8))[::k, ::k], both, (30, 80))
            r = np.asarray(Image.fromarray(r.astype(np.float32)).resize((W, H), Image.Resampling.BILINEAR), float)
            pic[n] = (raw[n] + 8) * np.exp(r) - 8
            print(n, "light", np.percentile(np.exp(r), (5, 50, 95)).round(2))
    # The place: the first photo that shows it. First well away from the birds, then close to them.
    place, have = np.zeros((H, W)), np.zeros((H, W))
    near = {n: blur(bird[n], 3) > 0.12 for n in names}
    # At the right edge the parent's wing is in one photo and its tail in the other. One goes softly over into the next.
    left, high = ramp((2630 - x) / 170), np.where(x > 2300, ramp((1880 - y) / 80), 0.5)
    soft = {"wait": left, "beg": left, "land": 1 - high, "feed": high}
    edge = {"beg": bird["beg"] > 0.25, "wait": bird["wait"] > 0.85}  # the last hair of its own picture round each waiting bird
    for hide, order in ((wide, ("wait", "beg", "land", "feed", "feed", "land")), (near, ("wait", "beg")), (edge, ("beg", "wait"))):
        for n in order:
            w = blur((there[n] & ~hide[n]).astype(float), 5 if hide is wide else 1 if hide is near else 0.4)
            w = np.clip(w * 2 - 1, 0, 1) * (np.where(x > 2300, soft[n], 1) if hide is wide else 1)
            w = w * (1 - have)
            place, have = place + pic[n] * w, have + w
    dark = beside(place / np.maximum(have, 0.01), have > 0.98, (15, 40, 120))
    hidden = np.clip(1 - have, 0, 1)
    print("no photo shows", round(100 * float((hidden > 0.5).mean()), 1), "%")
    place = place + np.minimum(dark, 38) * hidden
    lo, hi = np.percentile(pic["wait"][there["wait"]], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.03) * 218 + 8

    write("nest-place", grey(tone(place) // 3 * 3), [0, 0])
    for n in names:
        a = np.clip(blur(bird[n], 1) * 1.25 - 0.12, 0, 1)
        if n in ONE:
            one = shape(ONE[n], 2)
            cut(f"nest-{n}-one", tone(pic[n]), a * one)
            if n == "beg":  # with a strip of its neighbour's breast, to stand beside the two with closed beaks
                head = shape([(1500, 600), (1650, 612), (1682, 574), (1716, 549), (1754, 533), (1792, 527), (1826, 540), (1950, 600), (1950, 1130), (1500, 1130)], 1.5)
                strip = shape([(1587, 672), (1612, 656), (1690, 640), (1690, 1060), (1592, 1060)], 3)
                shade = 1 - 0.5 * (1 - one) * np.clip((1000 - y) / 160, 0, 1)  # it is in the shade between the two
                cut("nest-beg-last", tone(pic[n]) * shade, a * head * np.maximum(one, strip))
            cut(f"nest-{n}-two", tone(pic[n]), a * (1 - one))
        else:
            old = shape(PARENT[n], 2)
            cut(f"nest-{n}", tone(pic[n]), a * (1 - old))
            cut(f"nest-{n}-parent", tone(pic[n]), a * old)
            if n == "land":
                k = 4
                small, ink = (a * old)[::k, ::k], (tone(pic[n]) * a * old)[::k, ::k]
                pad = ((60, 160), (60, 200))
                small, ink = np.pad(small, pad), np.pad(ink, pad)
                way = [(round(0.62 * d), d) for d in range(0, 121, 2)]
                s = np.mean([np.roll(small, m, (0, 1)) for m in way], axis=0)
                g = np.mean([np.roll(ink, m, (0, 1)) for m in way], axis=0) / np.maximum(s, 0.01)
                box = grey(s * 255).point(lambda v: 255 if v > 2 else 0).getbbox()
                pin = [round(2100 / k) + 60 - box[0], round(900 / k) + 60 - box[1]]
                write("nest-parent-air", Image.merge("LA", (grey(np.where(s > 0.005, g, 0)), grey(blur(s, 1) * 255))).crop(box), pin)


if __name__ == "__main__":
    line() if "line" in sys.argv[1:] else main()
