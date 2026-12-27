"""A pony puts one hoof down and a scale on the cart answers, for scenes/quiet-berry-scale (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/berry_scale.py

It reads ~/.cache/bentfables/sources/walk/berries.jpg (from "Street Life in
London", John Thomson, 1877, Art Institute of Chicago 221849, public domain,
3000 x 2344 px). The woman at the cart is not cut and not changed. The young
person at the right edge of the photo is outside the picture. It writes:

- `berry-place`: the photo, cut to the stage, without the pan and the weight's dish of the
  scale. The basket and the wall behind them go on there.
- `berry-pan`, `berry-weight`: the white pan with the top of its post, and the dish with the weight.
- `berry-hoof-01` to `-12`: the front foot of the pony, each time lifted a little more.
- `berry-breath-1` to `-7`: the belly of the pony, each time a little lower.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/berries.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 108, 336, 2414  # the stage in pixels of the photo
U = W / WIDE


def near(points):
    """Outlines are in a view of the scale: 3 times the photo, from (1860, 1060)."""
    return [(1860 + x / 3, 1060 + y / 3) for x, y in points]


PAN = near([(636, 192), (664, 181), (720, 177), (800, 175), (880, 177), (946, 184), (976, 198), (981, 216), (966, 236), (938, 250), (888, 260), (858, 261), (857, 340), (796, 340), (795, 261), (738, 256), (684, 242), (642, 216)])
WEIGHT = near([(428, 240), (440, 226), (504, 228), (504, 184), (520, 176), (545, 172), (560, 160), (578, 164), (580, 176), (598, 180), (600, 232), (622, 246), (614, 278), (590, 284), (540, 282), (470, 272), (434, 262)])

# The foot with the hoof, in the photo. At the right it goes on into the other leg.
FOOT = [(790, 1660), (707, 1660), (709, 1700), (711, 1760), (711, 1786), (703, 1799), (686, 1809), (668, 1822), (664, 1838), (657, 1856), (654, 1876), (664, 1887), (700, 1890), (738, 1885), (790, 1880)]


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1810, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.1 * 220 + 8

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    def cut(name, alpha, joint, pic, q=3):
        one(name, tone(stage(pic)) // q * q, np.clip(stage(alpha), 0, 1), ((joint[0] - X0) * U, (joint[1] - Y0) * U))

    # A dark crack in the ground runs into the hoof. Without it nothing bends beside the foot when it goes up.
    a, b, c, d = 560, 1780, 700, 1880
    crack = shape([(585, 1815), (640, 1816), (664, 1812), (669, 1826), (672, 1836), (640, 1846), (585, 1844)], 4, size)[b:d, a:c]
    part = raw[b:d, a:c].copy()
    calm = beside(part, (crack < 0.02) & (np.arange(a, c)[None, :] < 664), (6, 14, 40))
    grain = raw[1700:1800, 500:640] - blur(raw[1700:1800, 500:640], 6)
    raw[b:d, a:c] = part * (1 - crack) + (calm + grain) * crack

    pan, weight = shape(PAN, 0.8, size), shape(WEIGHT, 0.8, size)
    # Behind them: the weave of the same basket from farther left, and the wall from above.
    a, b, c, d = 1960, 1080, 2230, 1190
    room, part = raw.copy(), raw[b:d, a:c]
    gx = np.arange(a, c)[None, :] * np.ones((d - b, 1))
    gy = np.arange(b, d)[:, None] * np.ones((1, c - a))
    hide = np.clip(blur(np.maximum(pan * (np.arange(h)[:, None] < 1149), weight)[b:d, a:c], 3.6) * 6, 0, 1)
    see = hide < 0.02
    tones = beside(part, see, (3, 8, 24))

    def weave(dx, dy):
        other = raw[b + dy : d + dy, a + dx : c + dx]
        return other - blur(other, 9)

    basket = ramp((2116 - gx) / 5)
    left = np.where(gx < 2069, weave(-62, -18), weave(-112, -12))
    above = raw[b - 40 : d - 40, a:c]  # the wall, a little darker toward the cart
    wall = blur(above, 5) * (1 - 0.14 * ramp((gy - 1112) / 30)) + (above - blur(above, 3)) * 0.8
    fill = (tones + left * 0.95) * basket + wall * (1 - basket)
    room[b:d, a:c] = part * (1 - hide) + fill * hide
    write("berry-place", grey(tone(stage(room)) // 5 * 5), [0, 0])
    cut("berry-pan", pan, (2130, 1130), raw)
    cut("berry-weight", weight, (2034, 1135), raw)

    def bent(name, box, move, q=3, only=None, behind=None):
        """The photo in the box, where each point has gone by `move`. The edge of the box is soft."""
        a, b, c, d = box
        gx, gy = np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
        dx, dy = move(gx, gy)
        for _ in range(3):  # from where does this point come
            dx, dy = move(gx - dx, gy - dy)
        pic, alpha = raw.copy(), np.zeros((h, w))
        pic[b:d, a:c] = take(raw, gx - dx, gy - dy)
        if only is not None:  # only this piece moves; the ground behind it stands still
            m = take(only, gx - dx, gy - dy)
            pic[b:d, a:c] = pic[b:d, a:c] * m + behind[b:d, a:c] * (1 - m)
        alpha[b:d, a:c] = np.minimum.reduce([ramp((gx - a) / 10), ramp((c - 1 - gx) / 10), ramp((gy - b) / 10), ramp((d - 1 - gy) / 10)])
        cut(name, alpha, (a, b), pic, q)

    # The ground without the foot, a little darker under it, where its shade lies.
    foot = shape(FOOT, 1.4, size)
    a, b, c, d = 600, 1640, 800, 1940
    part, m = raw[b:d, a:c], np.clip(blur(foot[b:d, a:c], 3) * 4, 0, 1)
    gx, gy = np.arange(a, c)[None, :], np.arange(b, d)[:, None]
    m = m * ramp((744 - gx) / 14)
    foot = np.maximum(foot, ramp((np.arange(w)[None, :] - 728) / 14))  # from here on all of the photo goes with it
    calm = beside(part, (m < 0.02) & (gx < 735), (5, 14, 40))
    grain = raw[1660:1960, 420:620] - blur(raw[1660:1960, 420:620], 6)
    shade = 1 - 0.42 * np.exp(-(((gx - 698) / 36) ** 2 + ((gy - 1880) / 17) ** 2))
    ground = raw.copy()
    ground[b:d, a:c] = part * (1 - m) + (calm * shade + grain) * m
    for k in range(1, 13):
        def lift(gx, gy):
            # The foot goes up whole, and the leg over it bends to the front.
            up = ramp((gy - 1705) / 90) * (1 - (1 - ramp((1935 - gy) / 62)) * ramp((gx - 716) / 34))
            side = ramp((778 - gx) / 46)
            toe = 1 - 0.25 * (gx - 690) / 60  # the toe hangs a little
            return -0.55 * k * up * side, -1.75 * k * up * side * np.clip(toe, 0.6, 1.3)

        bent(f"berry-hoof-{k:02d}", (600, 1660, 830, 1960), lift, only=foot, behind=ground)
    for k in range(1, 8):
        bent(f"berry-breath-{k}", (760, 1330, 1290, 1560), lambda gx, gy: (0 * gx, 0.75 * k * np.exp(-(((gx - 1010) / 150) ** 2 + ((gy - 1478) / 55) ** 2))))


if __name__ == "__main__":
    main()
