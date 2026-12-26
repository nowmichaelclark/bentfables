"""A black rat snake to lead along any path, and a deep bed of fallen leaves (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/ratsnake.py [snake|bed|leaves]

It reads 4.jpg, 5.jpg and their masks N-mask.png in ~/.cache/bentfables/sources/ratsnake
(iNaturalist observation 279722661, CC BY, the photos counted from 0). The masks
come from BiRefNet-lite (MIT).

The body of the photo is laid straight along its middle line, at one width, so
that the scales keep their shape. It is cut into short pieces that overlap:
They are the parts of one figure, `ratsnake`:
- `p0`: the head and the neck. The pin is where the next piece begins.
- `p1` to `p98`: the body. Each is STEP pixels of the way, with a soft end that lies
  on the next piece. The pin is its middle. The last ones are the tail.
All parts are at [0, 0]. A scene gives each part its `move` and `turn` on a path, each
STEP behind the one before. Then the body follows its own way, as a snake does, and
the scales go with it.
- `leafbed`: the ground, seen from a little above. `bedleaf-1` to `-10`: single
  leaves to lie on it, `bedshade-1` to `-10` their soft shade. `beddusk`: a soft shade
  toward the corners, a tenth of the size of the stage.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/ratsnake").expanduser()
WIDE = 150  # the full width of the body
STEP = 44  # the way from piece to piece
SOFT = 16  # how far a piece goes on under the one before it
HEAD = 330  # the length of the first piece
LONG = 31 * WIDE  # the whole snake
TIPS = {4: (1150, 612), 5: (968, 602)}  # the nose in each photo


def bilinear(a, x, y):
    h, w = a.shape
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def middle(mask, tip):
    """The middle line of the body: from the nose, always inside the mask, by the way walked."""
    import heapq

    k = 4
    small = np.asarray(Image.fromarray((mask * 255).astype("uint8")).resize((mask.shape[1] // k, mask.shape[0] // k), Image.Resampling.BOX)) > 128
    ys, xs = np.nonzero(small)
    n = np.argmin((xs - tip[0] / k) ** 2 + (ys - tip[1] / k) ** 2)
    far = np.full(small.shape, np.inf)
    far[ys[n], xs[n]] = 0
    heap = [(0.0, ys[n], xs[n])]
    near = [(a, b, (a * a + b * b) ** 0.5) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if (a, b) != (0, 0)]
    while heap:
        d, y, x = heapq.heappop(heap)
        if d > far[y, x]:
            continue
        for a, b, c in near:
            p, q = y + a, x + b
            if 0 <= p < small.shape[0] and 0 <= q < small.shape[1] and small[p, q] and d + c < far[p, q]:
                far[p, q] = d + c
                heapq.heappush(heap, (d + c, p, q))
    top = far[np.isfinite(far)].max()
    line = []
    for d in np.arange(2, top - 4, 3):
        y, x = np.nonzero((far >= d - 2.5) & (far < d + 2.5))
        line.append((x.mean() * k + k / 2, y.mean() * k + k / 2))
    line = np.array(line)
    g = np.exp(-0.5 * (np.arange(-14, 15) / 5.0) ** 2)
    g /= g.sum()
    out = np.stack([np.convolve(np.pad(line[:, c], 14, mode="reflect", reflect_type="odd"), g, "valid") for c in (0, 1)], 1)
    return out


def straight(n):
    """The body of photo n as a strip: along it the way, across it the width. One scale everywhere."""
    grey = np.asarray(Image.open(SRC / f"{n}.jpg").convert("L"), float)
    mask = np.asarray(Image.open(SRC / f"{n}-mask.png").convert("L"), float) / 255
    p = middle(mask, TIPS[n])
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    s = np.arange(0, way[-1], 2.0)
    x, y = np.interp(s, way, p[:, 0]), np.interp(s, way, p[:, 1])
    tx, ty = np.gradient(x), np.gradient(y)
    ln = np.hypot(tx, ty)
    tx, ty = tx / ln, ty / ln
    side = np.arange(-160, 161)
    m = bilinear(mask, x[None] - ty[None] * side[:, None], y[None] + tx[None] * side[:, None])
    lo, hi = np.zeros(len(s)), np.zeros(len(s))
    for i in range(len(s)):
        c = m[:, i] > 0.5
        a = b = 160
        while a > 0 and c[a - 1]:
            a -= 1
        while b < 320 and c[b + 1]:
            b += 1
        lo[i], hi[i] = a - 160, b - 160
    g = np.exp(-0.5 * (np.arange(-30, 31) / 12.0) ** 2)
    g /= g.sum()
    even = lambda v: np.convolve(np.pad(v, 30, mode="edge"), g, "valid")  # noqa: E731
    mid, half = even((lo + hi) / 2), np.maximum(even((hi - lo) / 2), 6)
    return dict(grey=grey, mask=mask, s=s, x=x - ty * mid, y=y + tx * mid, tx=tx, ty=ty, half=half)


def sample(strip, start, length):
    """`length` pixels of the way at body width WIDE, from the photo way `start` on. v is -1.25 to 1.25 of half the width."""
    s, half = strip["s"], strip["half"]
    # one scale for along and across: a wide place in the photo is a near place
    at, out = start, []
    for _ in range(length):
        out.append(at)
        at += np.interp(at, s, half) / (WIDE / 2)
        if at > s[-1] - 4:
            break
    at = np.array(out)
    v = np.linspace(-1.25, 1.25, 2 * H2)[:, None]
    f = {k: np.interp(at, s, strip[k])[None] for k in ("x", "y", "tx", "ty", "half")}
    px, py = f["x"] - f["ty"] * v * f["half"], f["y"] + f["tx"] * v * f["half"]
    return bilinear(strip["grey"], px, py), at[-1]


H2 = round(1.25 * WIDE / 2)


def rig(name, img, pin, part="body"):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / f"parts/{part}.png", optimize=True)
    p = {"name": part, "file": f"parts/{part}.png", "pin": [round(float(v), 1) for v in pin], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [p]}, indent=2) + "\n")


def even_light(m):
    """The body gets one tone along its whole length. The scales keep their own light."""
    w = m.shape[1]
    k = np.exp(-0.5 * (np.arange(-240, 241) / 90.0) ** 2)
    k /= k.sum()
    row = np.convolve(np.pad(np.median(m[25:-25], 0), 240, mode="edge"), k, "valid")[:w]
    m = m * (46 / np.maximum(row, 12))[None]
    return m * (0.82 + 0.32 * np.clip((m - 62) / 60, 0, 1))  # deep black, and the light flecks stay


def join(parts, over=90):
    out = parts[0]
    for p in parts[1:]:
        t = np.linspace(0, 1, over)[None]
        t = t * t * (3 - 2 * t)
        mid = out[:, -over:] * (1 - t) + p[:, :over] * t
        out = np.hstack([out[:, :-over], mid, p[:, over:]])
    return out


def snake():
    a, b = straight(4), straight(5)
    A, _ = sample(a, 4, 4000)
    B, _ = sample(b, 4, 4000)
    A, B = even_light(A), even_light(B)
    clean = [A[:, 1830:2960], B[:, 1650:2880], A[::-1, 1830:2960], B[::-1, 1700:2880], A[:, 1830:2960], B[:, 1650:2880]]
    M = join([A[:, :1235], *clean], 130)
    M = M * (1 + 0.85 * np.clip((900 - np.arange(M.shape[1])) / 700, 0, 1))[None]  # the head can be read
    # the shape: head and neck as in the photo, then slowly to the full width, and the tail
    s = np.arange(0, 270, 2.0)
    k = 1.27
    way = np.concatenate([s * k, [520, 800, 1200, 1700, 3000, 3700, 4200, 4520, LONG]])
    half = np.concatenate([np.interp(s, a["s"], a["half"]) * k, [51, 60, 69, 75, 73, 56, 30, 11, 2]])
    half[:8] = np.minimum(half[:8], 34 * np.sqrt(np.clip(np.linspace(0.12, 1, 8), 0, 1)))
    u = np.arange(LONG)
    hw = np.interp(u, way, half)
    g = np.exp(-0.5 * (np.arange(-20, 21) / 7.0) ** 2)
    hw[60:] = np.convolve(np.pad(hw, 20, mode="edge"), g / g.sum(), "valid")[60:]
    at = np.concatenate([[0], np.cumsum(WIDE / 2 / np.maximum(hw, 9))[:-1]])
    at = at % (M.shape[1] - 1) if at[-1] > M.shape[1] else at
    print("strip", M.shape[1], "needed", round(at.max()))
    R = 90
    j = np.arange(-R, R)[:, None] + 0.5
    v = j / hw[None]
    body = bilinear(M, np.broadcast_to(at[None], (2 * R, LONG)), H2 - 0.5 + v * WIDE / 2)
    body = body * (1 - 0.5 * np.clip(np.abs(v), 0, 1) ** 5)  # it is round
    alpha = np.clip(hw[None] - np.abs(j) + 0.5, 0, 1)
    nose = np.clip((u[None] + 1.0 - 26 * (1 - np.sqrt(np.clip(1 - (j / 34) ** 2, 0, 1)))) / 1.5, 0, 1)
    alpha = alpha * nose
    body, alpha = body[:, ::-1], alpha[:, ::-1]  # the head looks to the right

    parts = []

    def cut(name, u0, u1, pin, soft):
        """u0 to u1 behind the nose. The hind end is soft: it lies on the next piece."""
        x0, x1 = LONG - round(u1), LONG - round(u0)
        g, al = body[:, x0:x1], alpha[:, x0:x1].copy()
        if soft:
            t = np.clip(np.arange(x1 - x0) / soft, 0, 1)[None]
            al = al * t * t * (3 - 2 * t)
        ys = np.nonzero(al.max(1) > 0.02)[0]
        y0, y1 = ys[0], ys[-1] + 1
        la = Image.merge("LA", (Image.fromarray(np.clip(g[y0:y1], 0, 255).round().astype("uint8")), Image.fromarray((al[y0:y1] * 255).round().astype("uint8"))))
        d = ROOT / "assets/ratsnake/parts"
        d.mkdir(parents=True, exist_ok=True)
        la.save(d / f"{name}.png", optimize=True)
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": [round(LONG - pin - x0, 1), int(R - y0)], "at": [0, 0], "z": 200 - len(parts)})

    n = int((LONG - HEAD) // STEP)
    cut("p0", 0, HEAD + SOFT, HEAD, SOFT)
    for i in range(1, n + 1):
        mid = HEAD + STEP * (i - 0.5)
        cut(f"p{i}", mid - STEP / 2 - SOFT, min(LONG, mid + STEP / 2 + SOFT), mid, SOFT if i < n else 0)
    (ROOT / "assets/ratsnake/ratsnake.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "ratsnake", "parts": parts}, indent=1) + "\n")
    print("pieces", n + 1)
    Image.merge("LA", (Image.fromarray(np.clip(body, 0, 255).astype("uint8")), Image.fromarray((alpha * 255).astype("uint8")))).save(SRC / "whole.png")


def leaves(rng, most=900):
    """The single leaves of the library, all in one light (as in rows.py)."""
    from rows import LEAVES

    pool = []
    for name, size, often in LEAVES:
        r = ROOT / "assets" / f"{name}.rig.json"
        img = Image.open(r.parent / json.loads(r.read_text())["parts"][0]["file"]).convert("LA")
        img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
        k = most / max(img.size)
        img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
        g, a = (np.asarray(c, float) for c in img.split())
        lo, hi = np.percentile(g[a > 200], (2, 98))
        g = np.clip((g - lo) / (hi - lo), 0, 1)
        a = np.clip((a / 255 - 0.3) / 0.4, 0, 1)
        pool.append((g, a, size, often))
    return pool


def turned(g, a, wide, turn, flat):
    k = wide / max(g.shape)
    pics = [Image.fromarray((v * 255).astype("uint8")).resize((round(g.shape[1] * k * 2), round(g.shape[0] * k * 2)), Image.Resampling.LANCZOS).rotate(turn, Image.Resampling.BICUBIC, expand=True) for v in (g, a)]
    size = (max(3, pics[0].width // 2), max(3, round(pics[0].height / 2 * flat)))
    return [np.asarray(p.resize(size, Image.Resampling.LANCZOS), float) / 255 for p in pics]


def bed():
    rng = np.random.default_rng(57)
    pool = leaves(rng)
    odds = np.array([p[3] for p in pool], float) / sum(p[3] for p in pool)
    w, h, pad = 3080, 2320, 260
    page = np.full((h + 2 * pad, w + 2 * pad), 26.0)
    for layer in range(5):
        spots = [(x, y) for x in range(0, w + 2 * pad, 190) for y in range(0, h + 2 * pad, 150)]
        for i in rng.permutation(len(spots)):
            g, a, size, _ = pool[rng.choice(len(pool), p=odds)]
            wide = size / 0.20 * rng.uniform(300, 410)
            p, m = turned(g, a, wide, rng.uniform(0, 360), rng.uniform(0.62, 0.95))
            x, y = spots[i][0] + rng.uniform(-90, 90), spots[i][1] + rng.uniform(-75, 75)
            x0, y0 = round(x - m.shape[1] / 2), round(y - m.shape[0] / 2)
            X0, Y0, X1, Y1 = max(0, x0 - 30), max(0, y0 - 30), min(page.shape[1], x0 + m.shape[1] + 30), min(page.shape[0], y0 + m.shape[0] + 36)
            if X1 - X0 < 80 or Y1 - Y0 < 80:
                continue
            big, pic = np.zeros((Y1 - Y0, X1 - X0)), np.zeros((Y1 - Y0, X1 - X0))
            sx, sy = max(0, X0 - x0), max(0, Y0 - y0)
            dx, dy = max(0, x0 - X0), max(0, y0 - Y0)
            part = m[sy : sy + big.shape[0] - dy, sx : sx + big.shape[1] - dx]
            big[dy : dy + part.shape[0], dx : dx + part.shape[1]] = part
            part = p[sy : sy + big.shape[0] - dy, sx : sx + big.shape[1] - dx]
            pic[dy : dy + part.shape[0], dx : dx + part.shape[1]] = part
            shade = np.asarray(Image.fromarray((np.roll(np.roll(big, 9, 0), 5, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(9)), float) / 255
            view = page[Y0:Y1, X0:X1]
            view *= 1 - 0.50 * shade
            bright = rng.uniform(0.72, 1.05) * (0.70 + 0.075 * layer)
            view[:] = view * (1 - big) + (34 + pic**1.05 * 178 * bright) * big
    page = page[pad:-pad, pad:-pad]
    x, y = np.meshgrid(np.linspace(-1, 1, 288), np.linspace(-1, 1, 216))
    far = np.clip((np.hypot(x, y) - 0.52) / 0.85, 0, 1)
    dusk = np.pad(0.62 * far * far * (3 - 2 * far), 30, mode="edge")
    rig("beddusk", Image.merge("LA", (Image.new("L", dusk.shape[::-1], 0), Image.fromarray((dusk * 255).round().astype("uint8")))), (174, 138), "shade")
    rig("leafbed", Image.fromarray((np.clip(page, 0, 255) // 2 * 2).astype("uint8")), (w / 2, h / 2))
    print("leafbed", w, h)


def single():
    rng = np.random.default_rng(12)
    pool = leaves(rng)
    for n, (i, wide, bright) in enumerate(((3, 390, 0.96), (4, 370, 0.90), (0, 410, 0.98), (6, 380, 0.85), (5, 380, 0.86), (1, 420, 0.92), (3, 340, 0.80), (7, 240, 1.0), (2, 400, 0.88), (4, 330, 0.99)), 1):
        g, a, _, _ = pool[i]
        p, m = turned(g, a, wide, rng.uniform(0, 360), 1.0)
        la = Image.merge("LA", (Image.fromarray((34 + p**1.05 * 186 * bright).astype("uint8")), Image.fromarray((m * 255).astype("uint8"))))
        rig(f"bedleaf-{n}", la, (la.width / 2, la.height / 2), "leaf")
        soft = np.asarray(Image.fromarray((np.pad(m, 40) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(11)), float)
        small = Image.fromarray(soft.astype("uint8")).resize((soft.shape[1] // 3, soft.shape[0] // 3), Image.Resampling.BOX)
        rig(f"bedshade-{n}", Image.merge("LA", (Image.new("L", small.size, 0), small)), (small.width / 2, small.height / 2), "shade")


if __name__ == "__main__":
    what = sys.argv[1:] or ["snake", "bed", "leaves"]
    for name, make in (("snake", snake), ("bed", bed), ("leaves", single)):
        if name in what:
            make()
