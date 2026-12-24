"""Real poses between two photos of one animal: both photos are stretched to one shape.

A scene script imports it (see treefrog.py and quiet-frog-calls):

    from stretch import between
    picture, ma, mb = between(a, b, mask_a, mask_b, points_a, points_b, s)

a and b are grey pictures of the same size, as arrays. The masks are 0 to 1.
points_a and points_b are the same places on the animal in a and in b, as
arrays of (x, y). s says how far: 0 is b, 1 is a. The new mask is
ma * s + mb * (1 - s). Nothing is drawn or made up: each pixel is a mix of the
two photos. Use a hard mask edge after it, for example ramp((m - .12) / .76).

This finds most of the points, and how b lies on a. It needs OpenCV
(opencv-python-headless, Apache 2.0) in a venv of its own:

    python tools/shots/stretch.py A.jpg B.jpg A-mask.png B-mask.png

It prints `same`, the scale, turn part, x and y that lay b over a, and then
the points as (x in a, y in a, x in b, y in b), b laid over a.

How the frog was made:
- Lay b over a by the animal (`same`), not by the ground behind it.
- Points: 134 came from the matching. 10 were set by hand on the edge of the
  back and the flank, where the matching finds none, and one on a finger. 16
  went on the throat: 9 on its edge and 7 inside it. The corners and the middles
  of the sides of the picture stay where they are.
- Steps: 11, closer together at both ends (0, .05, .1, .2, .32, .45, .58, .7,
  .82, .91, 1). The small ones are for the breath and the trembling. About 5
  steps are enough for one fast move.
- One figure for each step, and exactly one shows at a time (`show` keys).
  Do not fade from one to the next: that shows two animals.
- A part that swells in front of another part is a layer of its own, with its
  own points. The first try had no layers, and the jaw and a finger smeared.
- The ground behind: take each pixel from the photo in which the animal is not
  there. Where it is in both, leave the animal: the figure covers it.

It fails when:
- the animal turns its head or moves a leg to another place. A side that only
  one photo shows cannot come from the other one. Cut hard instead, as in
  quiet-heron-waits.
- the light comes from another side, or one photo is not sharp.
- the points are far apart where much moves. The skin then swims. In the middle
  steps the pattern is always a little soft, so do not stop there for long.
"""

import sys

import numpy as np
from PIL import Image


def bend(a, to, frm):
    """The picture a, stretched so that the points `frm` come to `to` (a thin plate spline)."""
    H, W = a.shape

    def rise(d2):
        return d2 * np.log(np.maximum(d2, 1e-9)) / 2

    size = 1000.0
    p, q = to / size, frm / size
    n = len(p)
    k = rise(((p[:, None] - p[None]) ** 2).sum(-1)) + 2e-4 * np.eye(n)
    one = np.hstack([np.ones((n, 1)), p])
    big = np.vstack([np.hstack([k, one]), np.hstack([one.T, np.zeros((3, 3))])])
    w = np.linalg.solve(big, np.vstack([q, np.zeros((3, 2))]))
    gx, gy = np.meshgrid(np.arange(0, W + 8, 8), np.arange(0, H + 8, 8))
    g = np.stack([gx.ravel(), gy.ravel()], 1) / size
    out = rise(((g[:, None] - p[None]) ** 2).sum(-1)) @ w[:n] + np.hstack([np.ones((len(g), 1)), g]) @ w[n:]
    maps = []
    for c in range(2):
        m = Image.fromarray((out[:, c] * size).reshape(gx.shape).astype(np.float32))
        # grid point i lies at stage pixel 8 i
        maps.append(np.asarray(m.transform((W, H), Image.Transform.AFFINE, (1 / 8, 0, 0.5 - 1 / 16, 0, 1 / 8, 0.5 - 1 / 16), Image.Resampling.BILINEAR)))
    x, y = np.clip(maps[0], 0, W - 1.001), np.clip(maps[1], 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def between(a, b, la, lb, pa, pb, s):
    """Both pictures in the shape between them, laid over each other, and both masks in that shape."""
    to = pb * (1 - s) + pa * s
    x, mx = (a, la) if s == 1 else (bend(a, to, pa), bend(la, to, pa))
    y, my = (b, lb) if s == 0 else (bend(b, to, pb), bend(lb, to, pb))
    # where only one of them has the animal, take that one
    ka, kb = s * (0.004 + mx), (1 - s) * (0.004 + my)
    return (x * ka + y * kb) / np.maximum(ka + kb, 1e-6), mx, my


def match(fa, fb, fma, fmb, apart=24, far=75):
    """The same places in two photos. apart: pixels between two points. far: how much a place can move."""
    import cv2

    a, b, ma, mb = (cv2.imread(f, 0) for f in (fa, fb, fma, fmb))
    sift = cv2.SIFT_create(20000, contrastThreshold=0.02)

    def pairs(img, m):
        ka, da = sift.detectAndCompute(a, (cv2.erode(ma, np.ones((9, 9))) > 128).astype(np.uint8))
        kb, db = sift.detectAndCompute(img, (cv2.erode(m, np.ones((9, 9))) > 128).astype(np.uint8))
        good = [p for p, q in cv2.BFMatcher().knnMatch(db, da, k=2) if p.distance < 0.8 * q.distance]
        return np.float32([ka[g.trainIdx].pt for g in good]), np.float32([kb[g.queryIdx].pt for g in good])

    cv2.setRNGSeed(1)
    qa, qb = pairs(b, mb)
    lie, _ = cv2.estimateAffinePartial2D(qb, qa, ransacReprojThreshold=5, maxIters=9000)
    print("same", [round(float(v), 4) for v in (lie[0, 0], lie[1, 0], lie[0, 2], lie[1, 2])])
    size = a.shape[::-1]
    qa, qb = pairs(cv2.warpAffine(b, lie, size), cv2.warpAffine(mb, lie, size))
    ok = np.hypot(*(qa - qb).T) < far
    qa, qb = qa[ok], qb[ok]
    for _ in range(3):  # keep the points that move like the points beside them
        keep = []
        for i in range(len(qb)):
            d = np.hypot(*(qb - qb[i]).T)
            near = np.argsort(d)[1:9]
            keep.append(np.hypot(*(np.median((qa - qb)[near], 0) - (qa - qb)[i])) < 4.5 and d[near[3]] < 90)
        qa, qb = qa[np.array(keep)], qb[np.array(keep)]
    taken = []
    for i in np.random.RandomState(1).permutation(len(qb)):
        if all(np.hypot(*(qb[i] - qb[j])) > apart for j in taken):
            taken.append(i)
    for i in taken:
        print(f"    ({qa[i][0]:.0f}, {qa[i][1]:.0f}, {qb[i][0]:.0f}, {qb[i][1]:.0f}),")
    print(len(taken), "points")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    match(*sys.argv[1:])
