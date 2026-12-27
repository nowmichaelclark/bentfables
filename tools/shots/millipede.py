"""An American giant millipede to lead along any path, and a mossy log (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/millipede.py [body|log]

It reads in ~/.cache/bentfables/sources/millipede:
- whole.jpg and near1.jpg: iNaturalist observation 344079110 (CC BY), photos 1 and 2.
- log0.jpg, log2.jpg and their masks: observation 407052006 (CC BY), photos 1 and 3.
  The masks come from BiRefNet-lite (MIT). They need OpenCV to lie on each other.

The figure `giant-millipede` looks to the left. The head and the pieces are at [0, 0], each
leg hangs on its piece and the feelers on the head:
- `head`: face, collar and the first ring, from near1. The pin is where the body begins.
- `feeler1`, `feeler2`: near and far. The pin is the joint.
- `p1` to `pN`: the body, half a ring each, with a soft end. The pin is its middle.
- `l1` to `lN`: one leg for each piece (a ring has two pairs). The pin is the hip, and the
  tip is straight below it, LEG pixels away. So a scene can put the foot on a point with
  `turn` and a `scale` along the leg.
- `mosslog`: the log without its own animal. `mosslog-front`: the moss tips along FEET,
  to lie before the feet.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ratsnake import bilinear  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/millipede").expanduser()
WIDE = 230  # the full height of the body
STEP = 26.5  # half a ring
SOFT = 9
LEG = 92  # hip to tip
HIP = 96  # the hip, below the middle line
# the body in whole.jpg: x, upper edge, lower edge
EDGE = [(236, 251, 393), (260, 253, 395), (337, 262, 403), (440, 272, 418), (560, 288, 437), (640, 300, 446), (760, 316, 458), (840, 324, 465), (940, 334, 486), (1020, 353, 512), (1120, 389, 540), (1220, 424, 572), (1320, 444, 592), (1420, 452, 597), (1520, 463, 600), (1600, 477, 615), (1660, 492, 636), (1700, 510, 652), (1735, 545, 657), (1752, 585, 650)]
NEAR = 230 / 262  # near1 to the stage
# legs in near1: the middle line from the hip to the tip
LEGS = [
    [(596, 774), (606, 788), (614, 803), (619, 820), (619, 836), (611, 850), (598, 860), (581, 870)],
    [(572, 764), (584, 783), (592, 803), (595, 822), (593, 839), (584, 852), (573, 862), (562, 873)],
    [(630, 783), (648, 794), (660, 809), (667, 826), (668, 844), (664, 858), (656, 871)],
    [(455, 713), (461, 730), (467, 747), (473, 763), (470, 780), (461, 794), (453, 807)],
]
FEELERS = [[(326, 608), (331, 628), (334, 650), (335, 672), (330, 693), (315, 711), (297, 720), (277, 727)], [(314, 497), (330, 478), (346, 459), (357, 440), (361, 420), (354, 404), (336, 403)]]
FACE = [(560, 444), (520, 437), (470, 434), (420, 437), (392, 440), (374, 449), (350, 462), (328, 480), (313, 500), (304, 525), (299, 555), (299, 585), (305, 610), (314, 630), (326, 646), (342, 660), (356, 678), (370, 694), (392, 703), (440, 704), (490, 702), (530, 699), (560, 696)]
AXIS = (545, 568)  # the middle line of near1 at the end of the head


def smooth(points, n=16):
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out + [p[-1]])


def grey(name):
    return np.asarray(Image.open(SRC / name).convert("L"), float)


def shine(g):
    """A dark, soft shine: the burnt light in the middle of the back comes down."""
    g = np.clip(g, 0, 255) / 255
    return 255 * (0.80 * g**1.45 - 0.20 * np.clip(g - 0.45, 0, 1) ** 1.2)


def tube(a, line, width, scale, up):
    """A leg or a feeler: only what lies within `width` of its middle line. `up` lays its end straight below its start."""
    p = smooth(line)
    base, end = p[0], p[-1]
    turn = np.arctan2(end[0] - base[0], end[1] - base[1]) if up else 0.0
    R = 170
    gy, gx = np.mgrid[-40:R, -110:110].astype(float)
    x, y = gx / scale, gy / scale
    c, s = np.cos(turn), np.sin(turn)
    px, py = base[0] + c * x + s * y, base[1] - s * x + c * y
    d = np.full(px.shape, 1e9)
    for i, q in enumerate(p):
        w = np.interp(i / (len(p) - 1), [0, 0.5, 0.85, 1], width)
        d = np.minimum(d, np.hypot(px - q[0], py - q[1]) - w)
    alpha = np.clip(0.5 - d / 1.4, 0, 1)
    return bilinear(a, px, py), alpha, (110.0, 40.0)


def crop(parts, d, name, g, alpha, pin, z, on=None, off=(0, 0)):
    ys, xs = np.nonzero(alpha > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    la = Image.merge("LA", (Image.fromarray(np.clip(g[y0:y1, x0:x1], 0, 255).round().astype("uint8")), Image.fromarray((alpha[y0:y1, x0:x1] * 255).round().astype("uint8"))))
    la.save(d / f"parts/{name}.png", optimize=True)
    parts.append({"name": name, "file": f"parts/{name}.png", "pin": [round(float(pin[0] - x0), 1), round(float(pin[1] - y0), 1)], "at": [0, 0], "z": z})
    if on:
        base = next(p for p in parts if p["name"] == on)["pin"]
        parts[-1].update(parent=on, at=[round(base[0] + off[0], 1), round(base[1] + off[1], 1)])


def body():
    d = ROOT / "assets/giant-millipede"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    a, b = grey("whole.jpg"), grey("near1.jpg")
    e = np.array(EDGE, float)
    X = np.arange(e[0, 0], e[-1, 0], 1.0)
    top, low = np.interp(X, e[:, 0], e[:, 1]), np.interp(X, e[:, 0], e[:, 2])
    k = np.exp(-0.5 * (np.arange(-40, 41) / 15.0) ** 2)
    k /= k.sum()
    even = lambda v: np.convolve(np.pad(v, 40, mode="reflect", reflect_type="odd"), k, "valid")  # noqa: E731
    top, low = even(top) + 2.5, even(low) - 4
    mid = (top + low) / 2
    slope = np.gradient(mid)
    half = (low - top) / 2 / np.sqrt(1 + slope**2)
    way = np.concatenate([[0], np.cumsum(np.hypot(1, np.diff(mid)))])
    out, at = [], 0.0
    while at < way[-1] - 1:
        out.append(at)
        at += np.interp(at, way, half) / (WIDE / 2)
    at = np.array(out)
    # near the tail the body gets thin in truth: it keeps the size it has there
    n = len(at)
    x, y, m, h = (np.interp(at, way, v) for v in (X, mid, slope, half))
    ln = np.sqrt(1 + m**2)
    R = 125
    j = np.arange(-R, R)[:, None] + 0.5
    v = j / (WIDE / 2)
    strip = bilinear(a, x[None] - m / ln * v * h, y[None] + v * h / ln)
    u = np.arange(n)
    thin = np.sqrt(np.clip(1 - np.clip(1 - (n - u) / 300, 0, 1) ** 2.6, 0.004, 1)) * np.interp(u, [0, 150], [0.955, 1.0])
    alpha = np.clip((WIDE / 2) * thin[None] - np.abs(j) + 0.5, 0, 1)
    vv = np.clip(np.abs(j) / (WIDE / 2 * thin[None]), 0, 1)
    strip = bilinear(strip, np.broadcast_to(u[None].astype(float), strip.shape), R - 0.5 + j / thin[None])
    strip = shine(strip) * (1 - 0.55 * vv**4)
    count = int((n - SOFT) // STEP)
    # the head
    size = (560, 420)
    page = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    f = smooth(FACE)
    q = [((p[0] - AXIS[0]) * NEAR + 330, (p[1] - AXIS[1]) * NEAR + 200) for p in f]
    ImageDraw.Draw(page).polygon([(p[0] * 2, p[1] * 2) for p in q], fill=255)
    al = np.asarray(page.resize(size, Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(0.8)), float) / 255
    gy, gx = np.mgrid[0 : size[1], 0 : size[0]].astype(float)
    px, py = (gx - 330) / NEAR + AXIS[0], (gy - 200) / NEAR + AXIS[1]
    # where the near feeler lies on the face: the face from above it
    face = b.copy()
    line = smooth(FEELERS[0])
    yy, xx = np.mgrid[590:730, 270:400]
    dist = np.min([np.hypot(xx - r[0], yy - r[1]) for r in line], axis=0)
    w = np.clip((21 - dist) / 7, 0, 1)
    face[590:730, 270:400] = b[590:730, 270:400] * (1 - w) + b[520:660, 278:408] * w
    head = bilinear(face, px, py)
    tone = np.median(strip[150:215, 200:700]) / np.median(head[(al > 0.9) & (gx > 230)])
    head = shine(head * min(1.2, max(0.8, tone)))
    head = head * (1 - 0.30 * np.clip(np.abs(gy - 200) / 118, 0, 1) ** 6)
    al = al * np.clip((330 + 6 - gx) / 14, 0, 1)
    crop(parts, d, "head", head, al, (330 - 14, 200), 300)
    for i, (line, wide) in enumerate(zip(FEELERS, ([7, 9.5, 9, 8.5], [6, 8, 8, 7])), 1):
        g, m_, pin = tube(b, line, wide, NEAR, False)
        crop(parts, d, f"feeler{i}", g * 1.3 + 14, m_, pin, 302 if i == 1 else 10, "head", ((line[0][0] - AXIS[0]) * NEAR + 14, (line[0][1] - AXIS[1]) * NEAR))
    for i in range(1, count + 1):
        c = STEP * (i - 0.5)
        x0, x1 = max(0, round(c - STEP / 2 - SOFT)), min(n, round(c + STEP / 2 + SOFT))
        g, m_ = strip[:, x0:x1], alpha[:, x0:x1].copy()
        t = np.clip((x1 - x0 - np.arange(x1 - x0) - 0.5) / SOFT, 0, 1)[None]
        if i < count:
            m_ = m_ * t
        crop(parts, d, f"p{i}", g, m_, (c - x0, R), 299 - i)
    rng = np.random.default_rng(4)
    pics = []
    for line in LEGS:
        ln = np.hypot(line[-1][0] - line[0][0], line[-1][1] - line[0][1])
        pics.append(tube(b, line, [6.2, 6.0, 5.0, 2.6], LEG / ln, True))
    last = -1
    for i in range(1, count - 2):
        n_ = rng.choice([q for q in range(4) if q != last])
        last = n_
        g, m_, pin = pics[n_]
        crop(parts, d, f"l{i}", g * rng.uniform(0.86, 1.08), m_, pin, 20 + i % 2, f"p{i}", (0, HIP))
    (d / "giant-millipede.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "giant-millipede", "parts": parts}, indent=1) + "\n")
    print("body", n, "pieces", count, "tone", round(float(tone), 2))
    Image.fromarray(np.clip(strip * alpha + 150 * (1 - alpha), 0, 255).astype("uint8")).save(SRC / "strip.png")
    Image.fromarray(np.clip(np.hstack([pics[i][0] * pics[i][1] + 150 * (1 - pics[i][1]) for i in range(4)] + [head[:210] * al[:210] + 150 * (1 - al[:210])]), 0, 255).astype("uint8")).save(SRC / "bits.png")


K = 2880 / 2048  # the stage for one pixel of log0
# where the feet go, in pixels of log0, from the right to the left
FEET = [(2500, 640), (2200, 640), (1900, 652), (1600, 668), (1350, 690), (1120, 700), (920, 678), (740, 625), (590, 592), (440, 648), (300, 706), (150, 752), (0, 800), (-200, 870), (-600, 1010), (-3000, 1850)]


def log():
    import cv2

    a, c = (cv2.imread(str(SRC / f"log{i}.jpg"), 0) for i in (0, 2))
    ma, mc = (cv2.imread(str(SRC / f"log{i}-mask.png"), 0) for i in (0, 2))
    cv2.setRNGSeed(1)
    s = cv2.SIFT_create(9000)
    fa, fc = s.detectAndCompute(a, None), s.detectAndCompute(c, None)
    q = [m for m, n in cv2.BFMatcher().knnMatch(fc[1], fa[1], k=2) if m.distance < 0.75 * n.distance]
    lie, ok = cv2.findHomography(np.float32([fc[0][m.queryIdx].pt for m in q]), np.float32([fa[0][m.trainIdx].pt for m in q]), cv2.RANSAC, 4)
    size = (2048, 1536)
    c2 = cv2.warpPerspective(c, lie, size).astype(float)
    mc2 = cv2.warpPerspective(mc, lie, size)
    in2 = cv2.erode(cv2.warpPerspective(np.full(c.shape, 255, np.uint8), lie, size), np.ones((25, 25)))
    grow = lambda m, n: cv2.dilate((m > 40).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))  # noqa: E731
    low = np.zeros((1536, 2048), np.uint8)  # the legs, which the mask does not have
    cv2.polylines(low, [np.int32([(520, 545), (640, 590), (800, 640), (960, 690), (1100, 725), (1300, 705), (1500, 690), (1640, 690)])], False, 1, 70)
    low2 = np.zeros((1536, 2048), np.uint8)
    cv2.polylines(low2, [np.int32([(480, 640), (640, 650), (840, 650), (1000, 645), (1160, 620), (1300, 550), (1440, 430)])], False, 1, 80)
    bad = np.maximum(grow(ma, 45), low)
    bad2 = np.maximum(np.maximum(grow(mc2, 45), low2), (in2 < 200).astype(np.uint8))
    print("matches", int(ok.sum()), "hole", int((bad & bad2).sum()))
    soft = lambda m, r: cv2.GaussianBlur(m.astype(np.float32), (0, 0), r)  # noqa: E731
    edge = lambda m, r: np.clip(soft(m, r) * 2, 0, 1)  # full inside the hole, soft outside  # noqa: E731
    out = a.astype(float)
    w = edge(bad & (1 - bad2), 7) * (1 - np.clip(soft(bad2, 7) * 1.0, 0, 1))
    out = out * (1 - w) + c2 * w
    left = np.clip(bad.astype(float) - w, 0, 1)
    # the crest at the left goes on up; then moss from the right of it
    move = lambda p, dx, dy: np.roll(np.roll(p, dx, 1), dy, 0)  # noqa: E731
    x = np.arange(2048)[None] * np.ones((1536, 1))
    y = np.arange(1536)[:, None] * np.ones((1, 2048))
    first = move(out, 330, -165)
    second = move(out, -470, -62)
    third = move(out, 60, -210)
    t = np.clip((x - 700) / 110, 0, 1)
    fill = first * (1 - t) + second * t
    deep = np.clip((y - 640) / 60, 0, 1) * np.clip((x - 480) / 80, 0, 1)
    fill = fill * (1 - deep) + third * deep
    w = edge(left > 0.05, 8)
    out = out * (1 - w) + fill * w
    # a last rest of the animal of photo 3
    w = np.clip((1.25 - np.hypot((x - 835) / 105, (y - 492) / 78)) / 0.3, 0, 1)
    out = out * (1 - w) + move(out, -250, -34) * w
    out = np.clip(out, 0, 255) / 255
    out = 255 * (0.05 + 0.74 * out**1.2)
    img = Image.fromarray(out.astype("uint8"))
    big = img.resize((2880, 2160), Image.Resampling.LANCZOS)
    one("mosslog", big.point(lambda v: v // 2 * 2), (0, 0))
    # moss before the feet
    g = np.asarray(big, float)
    f = smooth([(px * K, py * K) for px, py in FEET][::-1])
    keep = np.concatenate([[True], np.diff(f[:, 0]) > 0])
    line = np.interp(np.arange(2880), f[keep][:, 0], f[keep][:, 1])[None]
    yy = np.arange(2160)[:, None]
    tips = np.clip((g - cv2.GaussianBlur(g.astype(np.float32), (0, 0), 16)) / 26, -1, 1)
    rise = (yy - line) / 30 + 0.75 * tips
    al = np.clip(rise * 1.6 + 0.1, 0, 1) * (yy > line - 26) * np.clip((line + 95 - yy) / 40, 0, 1)
    al = cv2.GaussianBlur(al.astype(np.float32), (0, 0), 0.8)
    la = Image.merge("LA", (big, Image.fromarray((al * 255).astype("uint8"))))
    box = Image.fromarray(((al > 0.02) * 255).astype("uint8")).getbbox()
    one("mosslog-front", la.crop(box), (-box[0], -box[1]))


def one(name, img, pin):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / "parts/moss.png", optimize=True)
    part = {"name": "moss", "file": "parts/moss.png", "pin": list(pin), "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


if __name__ == "__main__":
    what = sys.argv[1:] or ["body", "log"]
    if "body" in what:
        body()
    if "log" in what:
        log()
