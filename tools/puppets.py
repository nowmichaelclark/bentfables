#!/usr/bin/env python3
"""Joint many puppets from one short text file, and check the joints.

Run it with the shared venv (Pillow and NumPy) after `cargo build --release`:

    PY=~/.cache/bentfables/venv/bin/python
    $PY -I tools/puppets.py look  OUT.png FIGURE...   # the grid to read points from
    $PY -I tools/puppets.py joint SPEC [FIGURE...]    # cut.json, parts, rig, limits
    $PY -I tools/puppets.py check OUT.png FIGURE...   # poses at the limits, and faults

A SPEC file has blocks like this one:

    @opossum
    head body 5 -20 20 : 610,300 640,420 : 900,430 900,200
    trim : 0,900 1000,900 1000,1000 0,1000

A part line is: name, parent, z, lowest and highest limit, then the two ends
A and B of the joint's cut, then the outline from B round the part and back
to A. Points are in thousandths of the picture's width. The pin is in the
middle of A and B. The part gets a round end there, as wide as the cut, so
it turns in a round socket and no gap opens. The body is the rest of the
figure, at z 4. A `trim` line cuts a region away (a branch, a caption).
"""

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BENT = ROOT / "target/release/bent"
BODY_Z = 4


def fig_dir(name):
    return ROOT / "assets" / Path(name).name


def pts(text):
    return [tuple(float(v) for v in p.split(",")) for p in text.split()]


def read_spec(path):
    figures, cur = {}, None
    for n, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        if line.startswith("@"):
            cur = figures.setdefault(line[1:].strip(), {"parts": [], "trim": []})
            continue
        if cur is None:
            sys.exit(f"{path}:{n}: a line before the first @figure")
        f = [s.strip() for s in line.split(":")]
        head = f[0].split()
        if head == ["trim"] and len(f) == 2:
            cur["trim"].append(pts(f[1]))
        elif len(head) == 5 and len(f) == 3 and len(pts(f[1])) == 2:
            lo, hi = int(head[3]), int(head[4])
            if lo > hi:
                sys.exit(f"{path}:{n}: the limit is upside down")
            cur["parts"].append(dict(name=head[0], parent=head[1], z=int(head[2]),
                                     limit=[lo, hi], cut=pts(f[1]), out=pts(f[2])))
        else:
            sys.exit(f"{path}:{n}: cannot read this line")
    return figures


def outline(cut, out):
    """B, the outline, A, then a half circle back to B, away from the part."""
    (ax, ay), (bx, by) = cut
    px, py, r = (ax + bx) / 2, (ay + by) / 2, math.dist(cut[0], cut[1]) / 2
    cx = sum(p[0] for p in out) / len(out)
    cy = sum(p[1] for p in out) / len(out)
    a0 = math.atan2(ay - py, ax - px)
    mid = a0 + math.pi / 2
    toward = math.cos(mid) * (cx - px) + math.sin(mid) * (cy - py) > 0
    step = -math.pi / 12 if toward else math.pi / 12
    arc = [(px + r * math.cos(a0 + step * i), py + r * math.sin(a0 + step * i))
           for i in range(1, 12)]
    return [cut[1], *out, cut[0], *arc], (px, py)


def joint(spec_path, only):
    bad = 0
    for name, spec in read_spec(spec_path).items():
        if only and name not in only:
            continue
        d = fig_dir(name)
        k = Image.open(d / "mask.png").width / 1000
        px = lambda ps: [[round(x * k), round(y * k)] for x, y in ps]
        parts = [{"name": "body", "polygon": "rest", "z": BODY_Z}]
        for p in spec["parts"]:
            poly, pin = outline(p["cut"], p["out"])
            parts.append({"name": p["name"], "parent": p["parent"], "pin": px([pin])[0],
                          "polygon": px(poly), "z": p["z"]})
        cut = json.loads((d / "cut.json").read_text())
        cut["parts"] = parts
        cut["trim"] = [px(t) for t in spec["trim"]] or None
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
    k = size / (max(big) * 1.35)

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


def pieces(alpha):
    """The share of the figure that is apart from its biggest piece."""
    left, sizes = alpha.copy(), []
    while left.any():
        y, x = np.argwhere(left)[0]
        im = Image.fromarray(left.astype(np.uint8) * 255)
        ImageDraw.floodfill(im, (int(x), int(y)), 128)
        hit = np.asarray(im) == 128
        sizes.append(int(hit.sum()))
        left &= ~hit
    return 1 - max(sizes) / sum(sizes)


def check(out, names):
    cell, cols = 200, 6
    rows = math.ceil(len(names) * 3 / cols)
    sheet = Image.new("RGB", (cell * cols, (cell + 12) * rows), (150, 160, 170))
    draw, bad = ImageDraw.Draw(sheet), 0
    for n, name in enumerate(names):
        faults = []
        rest = None
        for i, which in enumerate((None, 0, 1)):
            img, pins = pose(name, which, 400)
            alpha = np.asarray(img)[..., 3] > 100
            loose = pieces(alpha)
            if which is None:
                rest = loose
                d = fig_dir(name)
                parts = json.loads((d / f"{name}.rig.json").read_text())["parts"]
                for p in (p for p in parts if "parent" in p):
                    q = next(q for q in parts if q["name"] == p["parent"])
                    for part, at in ((p, p["pin"]), (q, p["at"])):
                        a = np.asarray(Image.open(d / part["file"]).convert("LA"))[..., 1]
                        x, y = int(at[0]), int(at[1])
                        r = max(3, max(Image.open(d / "mask.png").size) // 60)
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
    if len(sys.argv) < 3 or sys.argv[1] not in ("look", "joint", "check"):
        sys.exit(__doc__)
    cmd, first, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    sys.exit(1 if {"look": look, "joint": joint, "check": check}[cmd](first, rest) else 0)


if __name__ == "__main__":
    main()
