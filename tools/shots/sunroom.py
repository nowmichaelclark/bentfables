"""A card on the wall of a sunny room comes loose, for scenes/quiet-sunroom (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sunroom.py

It reads ~/.cache/bentfables/sources/walk/paula.jpg ("Sun Rays-Paula, Berlin",
Alfred Stieglitz, 1889, Art Institute of Chicago 66284, public domain, 2243 px
wide). The person is not cut and not changed. The photo shows one card with a
small landscape, held by a pin in each upper corner. It writes:

- `sunroom-place`: the room without that card. The wallpaper behind it is the
  photo's own, from two stripes of sun higher up.
- `sunroom-heart`: the paper heart that lies over the card's edge.
- `sunroom-curl-00` to `-15`: the card with its free corner bent up more and more,
  with its shade on the wall. The back is plain card.
- `sunroom-swing-1` to `-6`: the card held by its left pin only, turned by 3
  degrees more each time. The stripes of sun stay where they are on the wall.

- `sunroom-wall`: a part of the wallpaper as if the sun fell on all of it, and
  `sunroom-blind`: the shade of the blind on it. Both together are the photo.
  The shade can slide a little when the blind moves.

The card and the heart have their joint on the left pin.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/paula.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 45, 440, 2155  # the stage in pixels of the photo
U = W / WIDE
PIN = (1322.5, 812.5)
CARD = [(1312.7, 806.8), (1556, 791), (1558.3, 793.5), (1564.3, 952.7), (1500, 957.2), (1321, 968.2)]
HEART = [(1372, 966), (1385, 948), (1402, 941), (1412, 938), (1424, 942), (1436, 953), (1452, 944), (1470, 942), (1488, 948), (1499, 960), (1503, 978),
         (1501, 1006), (1492, 1026), (1474, 1050), (1433, 1092), (1396, 1050), (1378, 1014), (1370, 988)]
SLOPE = 0.275  # how the stripes of sun go down to the right
CLONE = (2, 151)  # the wallpaper and its stripes come again after this step


# The two pieces of open wall where the shade of the blind can slide. They stay off the person and the cards.
WALL = [[(1030, 455), (1975, 455), (1975, 800), (1575, 800), (1572, 940), (1505, 940), (1440, 935), (1335, 935), (1332, 818), (1306, 800), (1306, 665), (1030, 650)],
        [(1512, 1020), (1566, 1035), (1566, 1272), (1930, 1276), (1930, 1440), (1345, 1440), (1345, 1160), (1470, 1155), (1490, 1115)]]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def poly(points, soft, size, k=1.0, move=(0, 0)):
    page = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(page).polygon([((x - move[0]) * k * 4, (y - move[1]) * k * 4) for x, y in points], fill=255)
    return np.asarray(page.resize(size, Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(soft)), float) / 255


def take(a, x, y):
    """The value of `a` between its pixels."""
    x, y = np.clip(x, 0, a.shape[1] - 1.001), np.clip(y, 0, a.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    y, x = np.arange(h)[:, None], np.arange(w)[None, :]

    # The light of the sun on white paper, for each stripe: from the card's own white edge and the large sheet beside it.
    down = (y - SLOPE * (x - 1311.0)) * np.ones((1, w))
    white = poly([(1536, 800), (1552, 800), (1560, 948), (1543, 948)], 0, (w, h)) + poly([(1314, 822), (1337, 822), (1342, 962), (1321, 962)], 0, (w, h))
    white = white + poly([(1335, 808), (1540, 794), (1540, 802), (1335, 816)], 0, (w, h)) + poly([(1268, 830), (1306, 826), (1314, 1140), (1272, 1140)], 0, (w, h))
    white = white > 0.99
    steps = np.arange(700, 1180, 2.0)
    light = np.array([np.median(raw[white & (abs(down - s) < 3)]) if (white & (abs(down - s) < 3)).sum() > 15 else np.nan for s in steps])
    ok = ~np.isnan(light)
    light = np.interp(steps, steps[ok], light[ok])
    light = np.convolve(np.pad(light, 3, mode="edge"), np.ones(7) / 7, "valid")
    print("light on white", light.min().round(), light.max().round())

    def sun(px, py):
        return np.interp(py - SLOPE * (px - 1311.0), steps, light)

    # The card without light and without the heart that hides its lower edge.
    ink = raw / sun(x * np.ones((h, 1)), y * np.ones((1, w)))
    # Its lower white edge goes on behind the heart: the clean piece at its right, there and back.
    run = 44
    for col in range(1355, 1512):
        t = (col - 1512) % (2 * run)
        s = 1512 + (t if t < run else 2 * run - t)
        up = -0.0605 * (col - s)
        rows = np.arange(936, 975)
        ink[rows, col] = np.where(rows > 950.5 - 0.0605 * (col - 1346), take(ink, np.full(len(rows), float(s)), rows - up), ink[rows, col])
    ink = np.clip(ink, 0.05, 1.12)
    # The picture on the card where bow and heart lay over it.
    over = poly([(1396, 946), (1404, 932), (1414, 932), (1428, 938), (1440, 950)], 1, (w, h))
    ink = ink * (1 - over) + np.roll(ink, -50, 1) * over
    card = poly(CARD, 0.5, (w, h))

    # The place: wallpaper where the card and its shade were.
    behind = poly([(1300, 797), (1420, 785), (1568, 778), (1571, 797), (1573, 975), (1505, 975), (1494, 940), (1376, 950), (1366, 971), (1300, 972)], 1.2, (w, h))
    sheet = poly([(1290, 813.5), (1327, 812.5), (1331, 975), (1290, 975)], 0.7, (w, h))  # the large sheet goes on under the card
    once, twice = (np.roll(raw, (k * CLONE[1], k * CLONE[0]), (0, 1)) for k in (1, 2))
    low = ramp((y - 915) / 25)
    wall = once * (1 - low) + twice * low
    paper = np.roll(raw, 16, 1)
    under = wall * (1 - sheet) + paper * sheet
    place = raw * (1 - behind) + under * behind
    inside = raw[Y0 : Y0 + round(WIDE * 0.75), X0 : X0 + WIDE]
    lo, hi = np.percentile(inside, 0.3), np.percentile(inside, 99.95)
    print("black and white", lo, hi)

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 0.88 * 224 + 7

    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)

    def stage(a):
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    room = tone(stage(place)) // 3 * 3
    write("sunroom-place", grey(room), [0, 0])

    # The light of the blind on the wall: the soft mean along the stripes, against the lit level.
    sy, sx = np.arange(H)[:, None], np.arange(W)[None, :]
    open_wall = np.zeros((H, W))
    for points in WALL:
        inner = poly([((a - X0) * U, (b - Y0) * U) for a, b in points], 0, (W, H))
        open_wall = np.maximum(open_wall, np.clip(blur(inner, 17) * 2 - 1, 0, 1))
    ax, ay = sx / U + X0, sy / U + Y0
    open_wall = open_wall * ramp((1420 - ay) / 110) * ramp((ay - 455) / 75) * ramp((1975 - ax) / 130) * ramp((ax - 1030) / 75)
    open_wall = open_wall * np.where(ax < 1300, ramp((645 - ay) / 60), 1) * np.where(ay > 1000, ramp((ax - 1340) / 60), 1)
    left, top, right, low = (round(v * U) for v in (1030 - X0, 455 - Y0, 1975 - X0, 1450 - Y0))
    piece = room[top:low, left:right]
    ny, nx = np.arange(low - top)[:, None] * np.ones((1, right - left)), np.arange(right - left)[None, :] * np.ones((low - top, 1))
    soft = np.mean([take(piece, nx + d, ny + SLOPE * d) for d in range(-54, 55, 6)], axis=0)
    soft = blur(soft, 2)
    lit = np.percentile(soft, 93)
    rel = np.clip(soft / lit, 0.16, 1)
    m = open_wall[top:low, left:right]
    bright = np.clip(piece / rel, 0, 215)
    both = piece * (1 - m) + bright * m
    shade = np.clip(1 - piece / np.maximum(both, 1), 0, 1)
    joint = [-left, -top]
    write("sunroom-wall", Image.merge("LA", (grey(bright // 3 * 3), grey(m * 255))), joint)
    write("sunroom-blind", Image.merge("LA", (Image.new("L", m.shape[::-1], 0), grey(blur(shade, 1) * 255))), joint)

    # The poses. They are drawn in a window round the card, at the size of the stage.
    wx, wy, ww, wh = 1270, 745, 340, 330
    size = (round(ww * U), round(wh * U))
    py, px = (np.arange(size[1])[:, None] + 0.5) / U + wy - 0.5, (np.arange(size[0])[None, :] + 0.5) / U + wx - 0.5
    px, py = px * np.ones((size[1], 1)), py * np.ones((1, size[0]))
    joint = [round((PIN[0] - wx) * U), round((PIN[1] - wy) * U)]
    heart = poly(HEART, 0.6, size, U, (wx, wy))
    write("sunroom-heart", Image.merge("LA", (grey(tone(take(raw, px, py)) // 3 * 3), grey(heart * 255))), joint)

    # The line round which the corner bends: from the right edge to the heart. Its normal looks to the corner.
    a, b, corner = np.array([1561.5, 838.0]), np.array([1503.0, 958.0]), np.array([1565.5, 954.0])
    along = (b - a) / np.hypot(*(b - a))
    normal = np.array([along[1], -along[0]])
    normal = normal * np.sign(np.dot(corner - a, normal))
    far = float(np.dot(corner - a, normal))
    grain = blur(np.random.default_rng(1889).normal(size=(h, w)), 1)
    grain = grain / grain.std() * 0.012

    def pose(name, turn, bend):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        qx = PIN[0] + (px - PIN[0]) * c + (py - PIN[1]) * s
        qy = PIN[1] - (px - PIN[0]) * s + (py - PIN[1]) * c
        n = (qx - a[0]) * normal[0] + (qy - a[1]) * normal[1]
        t = (qx - a[0]) * along[0] + (qy - a[1]) * along[1]
        top = math.radians(max(bend, 0.01))
        d = np.linspace(0, far + 2, 400)
        phi = top * d / far
        radius = far / top
        at, high = radius * np.sin(phi), radius * (1 - np.cos(phi))
        shine = sun(px, py)
        out, alpha = np.zeros(n.shape), np.zeros(n.shape)
        cast = np.zeros(n.shape)

        def lay(dd, tt, angle, seen):
            nonlocal out, alpha
            sx, sy = a[0] + normal[0] * dd + along[0] * tt, a[1] + normal[1] * dd + along[1] * tt
            m = take(card, sx, sy) * seen
            front = take(ink, sx, sy) * (1 + 0.16 * np.sin(np.clip(angle, 0, math.pi / 2)))
            back = 0.66 - 0.12 * np.sin(angle) + take(grain, sx, sy)
            v = np.where(angle <= math.pi / 2, front, back) * shine
            new = m + alpha * (1 - m)
            out, alpha = np.where(new > 0.001, (out * alpha * (1 - m) + v * m) / np.maximum(new, 0.001), v), new

        lay(n, t, np.zeros(n.shape), (n <= 0.5).astype(float))
        peak = int(at.argmax())
        up = np.interp(n, at[: peak + 1], d[: peak + 1], left=0, right=far + 9)
        lay(up, t, np.interp(up, d, phi), ((n > 0) & (n <= at[peak])).astype(float))
        if peak < len(d) - 1:
            back = np.interp(n, at[peak:][::-1], d[peak:][::-1], left=far + 9, right=far + 9)
            lay(back, t, np.interp(back, d, phi), ((n > at[-1]) & (n <= at[peak])).astype(float))
        # The shade: each strip of the card throws its own, to the right and a little down.
        for k in range(0, 400, 8):
            hx, hy = 7 + 1.15 * high[k], 3 + 0.35 * high[k]
            ox, oy = px - hx, py - hy
            kx = PIN[0] + (ox - PIN[0]) * c + (oy - PIN[1]) * s
            ky = PIN[1] - (ox - PIN[0]) * s + (oy - PIN[1]) * c
            nn = (kx - a[0]) * normal[0] + (ky - a[1]) * normal[1]
            tt = (kx - a[0]) * along[0] + (ky - a[1]) * along[1]
            strip = (abs(nn - at[k]) < 1.6) if k else (nn <= 1)
            dd = np.full(nn.shape, d[k]) if k else nn
            cast = np.maximum(cast, np.where(strip, take(card, a[0] + normal[0] * dd + along[0] * tt, a[1] + normal[1] * dd + along[1] * tt), 0))
        cast = blur(cast, 2.2) * 0.78
        full = alpha + cast * (1 - alpha)
        g = tone(out) * alpha + 9 * cast * (1 - alpha)
        g = np.where(full > 0.01, g / np.maximum(full, 0.01), 0)
        write(name, Image.merge("LA", (grey(g // 3 * 3), grey(np.where(full > 0.02, full, 0) * 255))), joint)

    for k in range(16):
        pose(f"sunroom-curl-{k:02d}", 0, 9 * k)
    for k in range(1, 7):
        pose(f"sunroom-swing-{k}", 3 * k, 14 if k < 4 else 7)


if __name__ == "__main__":
    main()
