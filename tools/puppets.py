#!/usr/bin/env python3
"""Cut and joint many ink drawings at once, and check the joints.

Run it with the shared venv (Pillow and NumPy) after `cargo build --release`:

    PY=~/.cache/bentfables/venv/bin/python
    $PY -I tools/puppets.py add   LIST.json [NAME...] # new figures and their masks
    $PY -I tools/puppets.py look  OUT.png FIGURE...   # the grid to read points from
    $PY -I tools/puppets.py joint SPEC [FIGURE...]    # cut.json, parts, rig, limits (after `add`)
    $PY -I tools/puppets.py check OUT.png FIGURE...   # poses at the limits, and faults

A LIST is {"fox": {"picture": FILE, "page": URL, "author": TEXT, "what": TEXT,
"licence": TEXT, "url": URL, "model": false}}. `"mask": FILE` gives a soft mask. An ink drawing has white fur or
feathers on white paper, and the model (BiRefNet) takes them for background. So
`add` uses the picture's own clear background. A picture without one is
filled from its edge up to the ink. `gap` closes gaps in the outline, in px of
a copy 960 px wide (default 4: more fills the space between legs). `"model": true` is for painted plates.

A SPEC file has blocks like this one:

    @opossum
    head body 5 -20 20 : 610,300 640,420 : 900,430 900,200
    trim : 0,900 1000,900 1000,1000 0,1000

A part line is: name, parent, z, lowest and highest limit, then the two ends
A and B of the joint's cut, then the outline from B round the part and back
to A. Points are in thousandths of the picture's width. The pin is in the
middle of A and B. The part gets a round end there, as wide as the cut. The
body keeps its own paper up to the cut line, under that end, so no gap opens. The body is the rest of the
figure, at z 4. `wheel name parent z : x,y r` is a round part that turns on its
middle, with `r` a little bigger than the rim. A `trim` line cuts a region away (a branch, a caption).
`clear : x,y x,y` opens a closed gap, such as the paper between two legs: the
white goes out from each point up to the ink. `fill : points` keeps a region
of the drawing's own paper, where the ink of the outline is open.
"""

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BENT = ROOT / "target/release/bent"
BODY_Z = 4
GROW = 14  # thousandths of the width


def fig_dir(name):
    return ROOT / "assets" / Path(name).name


def silhouette(img, gap):
    """The mask of an ink drawing: its own alpha, or a fill from the edge."""
    alpha = img.convert("RGBA").getchannel("A")
    see, grey = np.asarray(alpha), np.asarray(img.convert("LA"))[..., 0]
    # Some files have clear paper inside the figure too: only the ink is there.
    if np.mean(see < 10) > 0.05 and np.mean(grey[see > 200] > 200) > 0.2:
        return alpha.point(lambda v: 255 if v > 127 else 0), "alpha"
    w = min(960, img.width)
    white = Image.new("RGBA", img.size, "white")
    white.alpha_composite(img.convert("RGBA"))
    grey = white.convert("L").resize((w, round(img.height * w / img.width)), Image.Resampling.BOX)
    ink = grey.point(lambda v: 255 if v < 170 else 0)
    big = Image.fromarray(filled(ink, gap)).resize(img.size, Image.Resampling.BICUBIC)
    return big.point(lambda v: 255 if v > 127 else 0), f"fill from the edge, gap {gap}"


def filled(ink, gap):
    """Where the white of the page's edge cannot reach past the ink."""
    wall = ink.filter(ImageFilter.MaxFilter(2 * gap + 1)) if gap else ink
    page = Image.new("L", (wall.width + 2, wall.height + 2), 0)
    page.paste(wall, (1, 1))
    ImageDraw.floodfill(page, (0, 0), 128)
    out = page.crop((1, 1, wall.width + 1, wall.height + 1))
    out = out.point(lambda v: 255 if v == 128 else 0)
    if gap:
        out = out.filter(ImageFilter.MaxFilter(2 * gap + 1))
    return np.where((np.asarray(out) > 0) & (np.asarray(ink) == 0), 0, 255).astype(np.uint8)


def add(list_path, only):
    bad = 0
    for name, v in json.loads(Path(list_path).read_text()).items():
        if only and name not in only:
            continue
        img = Image.open(Path(v["picture"]).expanduser())
        white = Image.new("RGBA", img.size, "white")
        white.alpha_composite(img.convert("RGBA"))
        flat = Path("~/.cache/bentfables/sources").expanduser() / f"{name}-flat.png"
        white.convert("RGB").save(flat)
        d = fig_dir(name)
        cmd = [BENT, "cut", "new", f"assets/{name}", "--picture", flat, "--licence", v["licence"],
               "--page", v["page"], "--author", v["author"], "--what", v["what"], "--not-ai"]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if not r.returncode and v.get("model"):
            r = subprocess.run([BENT, "cut", "mask", f"assets/{name}", "--size", "1024"],
                               cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"{name}: {r.stderr.strip()}")
            bad += 1
            continue
        if not v.get("model"):
            if v.get("mask"):  # a script made the picture and its soft mask
                mask, how = Image.open(Path(v["mask"]).expanduser()).convert("L"), "given"
            elif v.get("alpha"):  # the picture is cut already
                mask, how = img.getchannel("A").point(lambda a: 255 if a > 127 else 0), "alpha"
            else:
                mask, how = silhouette(img, v.get("gap", 4))
            mask.save(d / "mask.png", optimize=True)
            cut = json.loads((d / "cut.json").read_text())
            # No fringe step: the white at the edge is the drawing's own paper.
            cut["options"] = {"mask": how, "fringe": False}
            (d / "cut.json").write_text(json.dumps(cut, indent=2) + "\n")
        print(f"added {name}")
    return bad


def pts(text):
    return [tuple(float(v) for v in p.split(",")) for p in text.split()]


def read_spec(path):
    figures, cur = {}, None
    for n, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        if line.startswith("@"):
            cur = figures.setdefault(line[1:].strip(), {"parts": [], "trim": [], "clear": [], "fill": []})
            continue
        if cur is None:
            sys.exit(f"{path}:{n}: a line before the first @figure")
        f = [s.strip() for s in line.split(":")]
        head = f[0].split()
        if head == ["trim"] and len(f) == 2:
            cur["trim"].append(pts(f[1]))
        elif head == ["fill"] and len(f) == 2:
            cur["fill"].append(pts(f[1]))
        elif head == ["clear"] and len(f) == 2:
            cur["clear"] += pts(f[1])
        elif len(head) == 4 and head[0] == "wheel" and len(f) == 2:
            (mid, (r, _)) = pts(f[1].rsplit(None, 1)[0])[0], pts(f[1].split()[-1] + ",0")[0]
            cur["parts"].append(dict(name=head[1], parent=head[2], z=int(head[3]),
                                     limit=[-180, 180], wheel=(mid, r)))
        elif len(head) == 5 and len(f) == 3 and len(pts(f[1])) == 2:
            lo, hi = int(head[3]), int(head[4])
            if lo > hi:
                sys.exit(f"{path}:{n}: the limit is upside down")
            cur["parts"].append(dict(name=head[0], parent=head[1], z=int(head[2]),
                                     limit=[lo, hi], cut=pts(f[1]), out=pts(f[2])))
        else:
            sys.exit(f"{path}:{n}: cannot read this line")
    return figures


def groups(small):
    """The connected pieces of a small true/false picture, biggest first."""
    left, out = {(int(y), int(x)) for y, x in np.argwhere(small)}, []
    while left:
        todo, got = [left.pop()], []
        while todo:
            y, x = todo.pop()
            got.append((y, x))
            for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if q in left:
                    left.remove(q)
                    todo.append(q)
        out.append(got)
    return sorted(out, key=len, reverse=True)


def pieces(alpha):
    """The share of the figure that is apart from its biggest piece."""
    h, w = alpha.shape[0] // 3, alpha.shape[1] // 3
    small = alpha[: h * 3, : w * 3].reshape(h, 3, w, 3).mean(axis=(1, 3)) > 0.4
    sizes = [len(g) for g in groups(small)]
    return 1 - sizes[0] / sum(sizes) if sizes else 1.0


def drop_strays(mask_path, trims, limbs):
    """Takes the trims and each loose piece (grass, a caption) off the mask.
    Then it does so for the body alone, without the other parts: a thin edge
    of a leg must not stay behind. Returns the share that this took."""
    mask = Image.open(mask_path).convert("L")
    draw = ImageDraw.Draw(mask)
    for t in trims:
        draw.polygon([tuple(p) for p in t], fill=0)
    whole = keep_biggest(mask)
    body = whole.copy()
    draw = ImageDraw.Draw(body)
    for poly in limbs:
        draw.polygon([tuple(p) for p in poly], fill=0)
    lost = np.where(np.asarray(keep_biggest(body)) < np.asarray(body), 255, 0)
    whole = np.asarray(whole)
    Image.fromarray(np.where(lost, 0, whole).astype(np.uint8)).save(mask_path, optimize=True)
    return np.count_nonzero(lost) / np.count_nonzero(whole)


def keep_biggest(mask):
    k = max(1, max(mask.size) // 480)
    small = np.asarray(mask.resize((mask.width // k + 1, mask.height // k + 1),
                                   Image.Resampling.BOX, (0, 0, *mask.size)))
    keep = np.zeros(small.shape, np.uint8)
    for y, x in groups(small > 40)[0]:
        keep[y, x] = 255
    keep = Image.fromarray(keep).filter(ImageFilter.MaxFilter(3))
    keep = keep.resize(mask.size, Image.Resampling.NEAREST)
    return Image.fromarray(np.minimum(np.asarray(mask), np.asarray(keep)))


def outline(cut, out):
    """B, the outline, A, then a half circle back to B, away from the part."""
    (ax, ay), (bx, by) = cut
    px, py, r = (ax + bx) / 2, (ay + by) / 2, math.dist(cut[0], cut[1]) / 2
    cx = sum(p[0] for p in out) / len(out)
    cy = sum(p[1] for p in out) / len(out)
    # Move the outline out a little, so no thin edge of the part stays behind.
    ring = [cut[1], *out, cut[0]]
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring, ring[1:] + ring[:1]))
    side, wide = 1 if area > 0 else -1, []
    for (x0, y0), (x, y), (x1, y1) in zip(ring, ring[1:], ring[2:]):
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy) or 1
        wide.append((max(0, x + side * GROW * dy / n), max(0, y - side * GROW * dx / n)))
    out = wide
    a0 = math.atan2(ay - py, ax - px)
    mid = a0 + math.pi / 2
    toward = math.cos(mid) * (cx - px) + math.sin(mid) * (cy - py) > 0
    step = -math.pi / 12 if toward else math.pi / 12
    arc = [(px + r * math.cos(a0 + step * i), py + r * math.sin(a0 + step * i))
           for i in range(1, 12)]
    return [cut[1], *out, cut[0], *arc], (px, py)


def clear(name, mask_path, seeds):
    """Opens a closed gap, such as the paper between two legs: from each seed
    the white goes out of the mask, up to the ink. Returns faults."""
    flat = Path("~/.cache/bentfables/sources").expanduser() / f"{name}-flat.png"
    mask, faults = Image.open(mask_path).convert("L"), []
    grey = Image.open(flat).convert("L")
    w = min(1200, grey.width)
    grey = grey.resize((w, round(grey.height * w / grey.width)), Image.Resampling.BOX)
    ink = grey.point(lambda v: 255 if v < 170 else 0)
    wall = ink.filter(ImageFilter.MaxFilter(3))
    for x, y in seeds:
        at = (round(x * w / 1000), round(y * w / 1000))
        if wall.getpixel(at) == 255:
            faults.append(f"the clear point {x:g},{y:g} is on ink")
        elif wall.getpixel(at) == 0:
            ImageDraw.floodfill(wall, at, 128)
    gone = wall.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3))
    gone = np.where((np.asarray(gone) > 0) & (np.asarray(ink) == 0), 255, 0).astype(np.uint8)
    gone = Image.fromarray(gone).resize(mask.size, Image.Resampling.BICUBIC)
    out = np.where(np.asarray(gone) > 127, 0, np.asarray(mask)).astype(np.uint8)
    Image.fromarray(out).save(mask_path, optimize=True)
    return faults


def border(region):
    """The outer edge of a true/false region as a ring of (x, y) corners."""
    pad, step = np.pad(region, 1), {}
    for (dy, dx), (y0, x0), (y1, x1) in (((-1, 0), (0, 0), (0, 1)), ((0, 1), (0, 1), (1, 1)),
                                         ((1, 0), (1, 1), (1, 0)), ((0, -1), (1, 0), (0, 0))):
        edge = pad & ~np.roll(pad, (-dy, -dx), (0, 1))
        for y, x in np.argwhere(edge):
            step.setdefault((int(x) + x0 - 1, int(y) + y0 - 1), []).append(
                (int(x) + x1 - 1, int(y) + y1 - 1))
    rings = []
    while step:
        first = at = min(step)
        ring = []
        while at in step:
            ring.append(at)
            nexts = step[at]
            at = nexts.pop()
            if not nexts:
                del step[ring[-1]]
            if at == first:
                break
        rings.append(ring)
    return max(rings, key=len)


def simple(line, slack):
    """Fewer points for a line, none more than `slack` from it."""
    keep, todo = {0, len(line) - 1}, [(0, len(line) - 1)]
    pts = np.array(line, float)
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        d, v = pts[b] - pts[a], pts[a + 1:b] - pts[a]
        n = math.hypot(*d)
        far = abs(d[0] * v[:, 1] - d[1] * v[:, 0]) / n if n else np.hypot(v[:, 0], v[:, 1])
        i = int(far.argmax())
        if far[i] > slack:
            m = a + 1 + i
            keep.add(m)
            todo += [(a, m), (m, b)]
    return [line[i] for i in sorted(keep)]


def tighten(mask, poly):
    """An outline that also holds scraps of a neighbour shrinks to its own
    biggest piece. Without scraps it stays as it is."""
    k = max(1, max(mask.size) // 700)
    size = (mask.width // k, mask.height // k)
    small = np.asarray(mask.resize(size, Image.Resampling.BOX, (0, 0, size[0] * k, size[1] * k)))
    inside = Image.new("L", size, 0)
    ImageDraw.Draw(inside).polygon([(x / k, y / k) for x, y in poly], fill=255)
    found = groups((small > 30) & (np.asarray(inside) > 0))
    if len(found) < 2:
        return poly
    own = np.zeros(small.shape, np.uint8)
    for y, x in found[0]:
        own[y, x] = 255
    # Clear paper stays round the piece: a tight edge leaves a film on the body.
    wide = 2 * max(3, round(GROW * size[0] / 1000)) + 1
    own = np.asarray(Image.fromarray(own).filter(ImageFilter.MaxFilter(wide))) > 0
    for piece in found[1:]:
        for y, x in piece:
            own[y, x] = False
    own &= np.asarray(inside) > 0
    region = np.zeros(own.shape, bool)
    for y, x in groups(own)[0]:
        region[y, x] = True
    return [[x * k, y * k] for x, y in simple(border(region), 0.7)]


def raster(poly, size, k):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon([(x / k, y / k) for x, y in poly], fill=255)
    return np.asarray(page) > 0


def grown(region, px):
    """A true/false region, px wider (or narrower, below 0)."""
    a = np.pad(region if px > 0 else ~region, 1)
    for step in range(abs(px)):
        b = a.copy()
        b[1:] |= a[:-1]
        b[:-1] |= a[1:]
        c = a if step % 2 else b  # turn about, so a corner stays round
        b[:, 1:] |= c[:, :-1]
        b[:, :-1] |= c[:, 1:]
        a = b
    a = a[1:-1, 1:-1]
    return a if px >= 0 else ~a


def mend(mask, parts, spec):
    """Two repairs of the joints, so nothing breaks when a part turns.
    1. A thin sliver of the body beside a cut goes to the part: it would stay
       behind as a spike.
    2. Under a head the body keeps a strip of its own paper where the head
       touches it past the ends of the cut: a crack would open there."""
    k = max(1, max(mask.size) // 700)
    size = (mask.width // k, mask.height // k)
    paper = np.asarray(mask.resize(size, Image.Resampling.BOX, (0, 0, size[0] * k, size[1] * k))) > 100
    yy, xx = np.mgrid[:size[1], :size[0]]
    own = {p["name"]: raster(p.get("hole", p["polygon"]), size, k) for p in parts[1:]}
    s = mask.width / 1000 / k
    for p, given in zip(parts[1:], spec["parts"]):
        if "wheel" in given or p["parent"] != "body":
            continue
        (ax, ay), (bx, by) = ((x * s, y * s) for x, y in given["cut"])
        cx, cy, r = (ax + bx) / 2, (ay + by) / 2, math.dist((ax, ay), (bx, by)) / 2
        if r < 3:
            continue
        hole = own[p["name"]] & paper
        if not hole.any():
            continue
        away = np.hypot(xx - cx, yy - cy)
        # The part's side of the cut line.
        nx, ny = by - ay, ax - bx
        hy, hx = np.nonzero(hole)
        flip = 1 if ((hx - cx) * nx + (hy - cy) * ny).mean() > 0 else -1
        beside = flip * ((xx - cx) * nx + (yy - cy) * ny) > 0
        rest = paper.copy()
        for o in own.values():
            rest &= ~o
        thin = max(1, round(0.13 * r))
        fat = grown(grown(rest, -thin), thin + 1)
        sliver = rest & ~fat & beside & (away < 1.7 * r)
        if sliver.any():
            near = grown(own[p["name"]], 2)
            sliver = joined(sliver | (near & paper & own[p["name"]]), hole) & sliver
            sliver = grown(sliver, 1)
            own[p["name"]] = own[p["name"]] | sliver
            whole = raster(p["polygon"], size, k) | sliver
            p["polygon"] = ring_of(whole | clear_edge(whole, paper & ~own[p["name"]] & ~whole), k)
        if p["name"].startswith("head"):
            most = max(abs(v) for v in given["limit"])
            rest &= ~own[p["name"]]
            rest &= grown(grown(rest, -2), 3)  # not from the film at an edge
            need = np.clip(away * math.sin(math.radians(most)) * 1.15 + 1, 0, 0.45 * r)
            strip = np.zeros(paper.shape, bool)
            for step in range(1, int(need.max()) + 1):
                strip |= grown(rest, step) & (need >= step)
            strip &= own[p["name"]] & (away > 0.85 * r)
            left = own[p["name"]] & ~strip
            if left.any():
                own[p["name"]] = left
        p["hole"] = ring_of(own[p["name"]] | clear_edge(own[p["name"]], paper & ~own[p["name"]]), k)


def clear_edge(region, other):
    """The clear paper round a region: a tight edge leaves a film behind."""
    return grown(region, 5) & ~grown(other, 2)


def joined(region, seed):
    """The pieces of a region that touch the seed."""
    now = region & grown(seed, 2)
    while True:
        more = grown(now, 1) & region
        if (more == now).all():
            return now
        now = more


def ring_of(region, k):
    big = np.zeros(region.shape, bool)
    for y, x in groups(region)[0]:
        big[y, x] = True
    return [[x * k, y * k] for x, y in simple(border(big), 0.7)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def joint(spec_path, only):
    bad = 0
    for name, spec in read_spec(spec_path).items():
        if only and name not in only:
            continue
        d = fig_dir(name)
        # This step cuts into the mask, so a second run would cut twice.
        done = json.loads((d / "cut.json").read_text()).get("options", {}).get("jointed")
        if done == sha(d / "mask.png"):
            print(f"{name}: the mask has its joints already: run `add` again before `joint`")
            bad += 1
            continue
        k = Image.open(d / "mask.png").width / 1000
        px = lambda ps: [[round(x * k), round(y * k)] for x, y in ps]
        # The round ends need no big pad, and a pad takes in thin rims of the limbs.
        parts = [{"name": "body", "polygon": "rest", "z": BODY_Z, "pad_px": 2}]
        for p in spec["parts"]:
            if "wheel" in p:
                pin, r = p["wheel"]
                poly = [(pin[0] + r * math.cos(a * math.pi / 24), pin[1] + r * math.sin(a * math.pi / 24))
                        for a in range(48)]
                hole = None
            else:
                poly, pin = outline(p["cut"], p["out"])
                hole = px(poly[:-11])  # without the round end
            parts.append({"name": p["name"], "parent": p["parent"], "pin": px([pin])[0],
                          "polygon": px(poly), "hole": hole, "z": p["z"]})
            if hole is None:
                del parts[-1]["hole"]
        if spec["fill"]:
            mask = Image.open(d / "mask.png").convert("L")
            for t in spec["fill"]:
                ImageDraw.Draw(mask).polygon([tuple(q) for q in px(t)], fill=255)
            mask.save(d / "mask.png", optimize=True)
        if spec["clear"]:
            for fault in clear(name, d / "mask.png", spec["clear"]):
                print(f"{name}: {fault}")
        mask = Image.open(d / "mask.png").convert("L")
        for t in spec["trim"]:
            ImageDraw.Draw(mask).polygon([tuple(q) for q in px(t)], fill=0)
        for p, given in zip(parts[1:], spec["parts"]):
            if "wheel" in given:
                continue
            p["polygon"] = tighten(mask, p["polygon"])
            p["hole"] = tighten(mask, p["hole"])
        mend(mask, parts, spec)
        cut = json.loads((d / "cut.json").read_text())
        cut["parts"] = parts
        cut["trim"] = [px(t) for t in spec["trim"]] or None
        (d / "cut.json").write_text(json.dumps(cut, indent=2) + "\n")
        lost = drop_strays(d / "mask.png", cut["trim"] or [],
                           [p.get("hole", p["polygon"]) for p in parts if p["polygon"] != "rest"])
        if lost > 0.01:
            print(f"{name}: dropped {100 * lost:.1f}% loose bits of the body: see if a part is short")
        cut.setdefault("options", {})["jointed"] = sha(d / "mask.png")
        (d / "cut.json").write_text(json.dumps(cut, indent=2) + "\n")
        for old in (d / "parts").glob("*.png"):
            if old.stem not in {p["name"] for p in parts}:
                old.unlink()  # a part of an earlier run of this tool
        r = subprocess.run([BENT, "cut", "parts", d], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"{name}: {r.stderr.strip()}")
            bad += 1
            continue
        rig_path = d / f"{name}.rig.json"
        rig = json.loads(rig_path.read_text())
        limits = {p["name"]: p["limit"] for p in spec["parts"]}
        for p in rig["parts"]:
            if p["name"] in limits and not p.get("limit_unlocked"):
                p["limit"] = limits[p["name"]]
        rig_path.write_text(json.dumps(rig, indent=2) + "\n")
    return bad


def pose(name, which, size):
    """The puppet with each joint at its lowest (0) or highest (1) limit, or
    at rest (None). Returns the picture and the pins, on a square of `size`."""
    d = fig_dir(name)
    rig = json.loads((d / f"{name}.rig.json").read_text())
    parts = {p["name"]: p for p in rig["parts"]}
    big = Image.open(d / "mask.png").size
    k = size / (max(big) * 1.2)

    def place(p):
        """The turn and the pin of a part, in the figure's space."""
        turn = 0 if which is None else p.get("limit", [0, 0])[which]
        at = p.get("at", [0, 0])
        if "parent" not in p:
            return turn, (at[0], at[1])
        q = parts[p["parent"]]
        t, (x, y) = place(q)
        dx, dy = at[0] - q["pin"][0], at[1] - q["pin"][1]
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        return t + turn, (x + c * dx - s * dy, y + s * dx + c * dy)

    off = ((size / k - big[0]) / 2, (size / k - big[1]) / 2)
    page, pins = Image.new("RGBA", (size, size)), []
    for p in sorted(rig["parts"], key=lambda p: p.get("z", 0)):
        img = Image.open(d / p["file"]).convert("LA")
        t, (x, y) = place(p)
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        x, y = x + off[0], y + off[1]
        # From a page pixel back to a pixel of the part.
        m = (c / k, s / k, p["pin"][0] - c * x - s * y,
             -s / k, c / k, p["pin"][1] + s * x - c * y)
        part = img.reduce(max(1, int(1 / k / 1.5)))
        f = img.width / part.width
        part = part.transform((size, size), Image.Transform.AFFINE,
                              tuple(v / f for v in m), Image.Resampling.BILINEAR)
        page = Image.alpha_composite(page, part.convert("RGBA"))
        if "parent" in p:
            pins.append((x * k, y * k))
    return page, pins


def check(out, names):
    cell, cols = 300, 6
    rows = math.ceil(len(names) * 3 / cols)
    sheet = Image.new("RGB", (cell * cols, (cell + 12) * rows), (150, 160, 170))
    draw, bad = ImageDraw.Draw(sheet), 0
    for n, name in enumerate(names):
        faults = []
        rest = None
        body = np.asarray(Image.open(fig_dir(name) / "parts/body.png").convert("LA"))[..., 1] > 100
        if (left := pieces(body)) > 0.002:
            faults.append(f"{100 * left:.1f}% of the body is loose bits: widen an outline")
        for i, which in enumerate((None, 0, 1)):
            img, pins = pose(name, which, 2 * cell)
            alpha = np.asarray(img)[..., 3] > 100
            loose = pieces(alpha)
            if which is None:
                rest = loose
                d = fig_dir(name)
                parts = json.loads((d / f"{name}.rig.json").read_text())["parts"]
                for p in (p for p in parts if "parent" in p):
                    q = next(q for q in parts if q["name"] == p["parent"])
                    # The parent has a round socket here, so look further out.
                    # A wheel sits over a hole as big as itself.
                    wheel = p.get("limit") == [-180, 180]
                    for part, at, far in ((p, p["pin"], 60), (q, p["at"], 3 if wheel else 8)):
                        a = np.asarray(Image.open(d / part["file"]).convert("LA"))[..., 1]
                        x, y = int(at[0]), int(at[1])
                        r = max(3, max(Image.open(d / "mask.png").size) // far)
                        near = a[max(0, y - r):max(0, y + r), max(0, x - r):max(0, x + r)]
                        if near.size == 0 or near.max() < 128:
                            faults.append(f"the pin of {p['name']} is off the paper of {part['name']}")
            elif loose > rest + 0.004:
                faults.append(f"{100 * (loose - rest):.1f}% comes loose at the "
                              f"{'highest' if which else 'lowest'} limits")
            c = n * 3 + i
            x, y = c % cols * cell, c // cols * (cell + 12)
            small = img.resize((cell, cell), Image.Resampling.BILINEAR)
            sheet.paste(small.convert("RGB"), (x, y + 12), small.getchannel("A"))
            if which is None:
                draw.text((x + 2, y), name, fill=(120, 0, 0))
                for px, py in pins:
                    px, py = x + px / 2, y + 12 + py / 2
                    draw.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(255, 0, 0))
        if faults:
            bad += 1
            print(f"{name}: " + "; ".join(faults))
    if out != "-":
        sheet.save(out)
    print(f"checked {len(names)} puppets, {bad} with faults")
    return bad


def look(out, names):
    """The figures side by side, with a grid in thousandths of the width."""
    tiles = []
    for name in names:
        d = fig_dir(name)
        src = json.loads((d / "cut.json").read_text())["source"]["path"]
        img = Image.open(Path(src).expanduser()).convert("L").convert("RGB")
        mask = Image.open(d / "mask.png").convert("L")
        w = 760 if img.width >= img.height else 560
        h = round(img.height * w / img.width)
        img, mask = img.resize((w, h)), mask.resize((w, h))
        img = Image.composite(img, Image.blend(img, Image.new("RGB", (w, h), (255, 190, 190)), 0.75),
                              mask.point(lambda v: 255 if v > 127 else 0))
        draw = ImageDraw.Draw(img, "RGBA")
        for g in range(0, 1000 * h // w + 1, 50):
            strong = g % 100 == 0
            for line in ((g * w / 1000, 0, g * w / 1000, h), (0, g * w / 1000, w, g * w / 1000)):
                draw.line(line, fill=(0, 110, 255, 130 if strong else 45))
            if strong:
                draw.text((g * w / 1000 + 2, 0), str(g), fill=(200, 0, 0))
                draw.text((1, g * w / 1000 + 1), str(g), fill=(200, 0, 0))
        for g in range(1000 * h // w // 50 * 50 + 50, 1000, 50):
            draw.line((g * w / 1000, 0, g * w / 1000, h), fill=(0, 110, 255, 90))
            if g % 100 == 0:
                draw.text((g * w / 1000 + 2, 0), str(g), fill=(200, 0, 0))
        draw.text((w - 8 * len(name), h - 14), name, fill=(200, 0, 0))
        tiles.append(img)
    page = Image.new("RGB", (sum(t.width for t in tiles) + 6 * len(tiles),
                             max(t.height for t in tiles)), (255, 255, 255))
    x = 0
    for t in tiles:
        page.paste(t, (x, 0))
        x += t.width + 6
    page.save(out)
    return 0


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("add", "look", "joint", "check"):
        sys.exit(__doc__)
    cmd, first, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    sys.exit(1 if {"add": add, "look": look, "joint": joint, "check": check}[cmd](first, rest) else 0)


if __name__ == "__main__":
    main()
