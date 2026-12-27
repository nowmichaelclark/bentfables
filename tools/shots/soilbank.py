"""Bare soil between the leaf banks: low, uneven rims of crumbs (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/soilbank.py

It reads two photos in ~/.cache/bentfables/sources/soil: heap.jpg and crumbs.jpg
(iNaturalist, CC BY: fresh earth before the holes of pocket gophers, seen from
low down). `soil-bank-1` to `-4` are short strips that stand up like the leaf
banks of rows.py: a rim with crumbs and clods that goes down to the leaves at its
two ends, light on top and dark at its foot. A few single leaves lie on it, each with
its shade. 1200 pixels are one metre, and the pin [0, 0] is on the ground line.

Lay three or four of them one behind the other, each just before a row of leaves,
and never one alone. Then the soil has depth, and it moves right when the eye goes on.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/soil").expanduser()
PPM = 1200
BOXES = (("heap.jpg", (0, 330, 960, 1010)), ("heap.jpg", (860, 1040, 1640, 1530)), ("crumbs.jpg", (1080, 960, 2040, 1530)), ("crumbs.jpg", (20, 1040, 860, 1530)))


def soft(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) / 255


def soil(shape, rr):
    """Soil of any size: many ragged pieces of the photos, laid over each other."""
    pics = []
    for (name, box), zoom in zip(BOXES * 2, (0.62, 0.62, 0.62, 0.62, 0.95, 0.95, 0.9, 0.9)):
        a = np.asarray(Image.open(SRC / name).convert("L").crop(box), float)
        a = np.asarray(Image.fromarray(a.astype("uint8")).resize((round(a.shape[1] * zoom), round(a.shape[0] * zoom)), Image.Resampling.LANCZOS), float)
        wide = np.asarray(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(60)), float)
        a = a - wide
        pics.append(a / a.std())
    h, w = shape
    out = np.zeros((h + 400, w + 400))
    for _ in range(int(w * h / 3200)):
        p = rr.choice(pics)
        s = rr.randrange(200, 320)
        y, x = rr.randrange(0, max(1, p.shape[0] - s)), rr.randrange(0, max(1, p.shape[1] - s))
        q = p[y : y + s, x : x + s]
        q = q[:, ::-1] if rr.random() < 0.5 else q
        gy, gx = np.mgrid[0 : q.shape[0], 0 : q.shape[1]]
        far = np.hypot(gx - q.shape[1] / 2, gy - q.shape[0] / 2) / (s / 2)
        m = np.clip((0.86 - far + 0.05 * q) / 0.12, 0, 1)  # its edge goes between the crumbs
        Y, X = rr.randrange(0, h + 400 - s), rr.randrange(0, w + 400 - s)
        b = np.s_[Y : Y + q.shape[0], X : X + q.shape[1]]
        out[b] = out[b] * (1 - m) + q * m
    return out[200 : 200 + h, 200 : 200 + w]


def bank(n, metres, seed, leaves):
    rr, rng = random.Random(seed), np.random.default_rng(seed)
    w, up, dn = round(metres * PPM), round(0.36 * PPM), round(0.40 * PPM)
    h = up + dn
    t = soil((h, w), rr)
    x = np.arange(w)
    u = x / w
    wave = sum(a * np.sin(2 * math.pi * f * u + rr.uniform(0, 6)) for f, a in ((1.5, 0.020), (3.1, 0.014), (6.7, 0.008), (13, 0.005)))
    clod = np.convolve(np.abs(rng.normal(0, 1, w)), np.hanning(34), "same")
    clod = (clod - clod.min()) / (clod.max() - clod.min()) * 0.022
    ends = np.clip(np.minimum(u, 1 - u) / 0.30, 0, 1)
    ends = ends * ends * (3 - 2 * ends)
    rim = (0.205 + wave + clod) * ends - 0.10 * (1 - ends)  # metres over the ground line
    gy = np.arange(h)[:, None]
    deep = gy - (up - rim * PPM)[None, :]  # pixels under the rim
    al = np.clip((deep + 7 * t) / 3, 0, 1)
    al = np.where(deep < -26, 0, al)
    d = np.clip(deep, 0, None) / PPM
    al = al * np.clip((0.04 + 0.42 * ends[None, :] - d + 0.012 * t) / 0.03, 0, 1)  # at its ends it is only a thin edge
    slope = np.gradient(np.convolve(np.pad(rim, 40, mode="edge"), np.ones(81) / 81, "valid"))
    light = (0.42 + 0.72 * np.exp(-d / 0.10)) * (1 + np.clip(slope * 0.6, -0.25, 0.25))[None, :]
    light *= np.clip(1.15 - np.clip(d - 0.15, 0, 1) * 3.4, 0.10, 1)
    g = np.clip(68 + 30 * t, 5, 190) * light
    for i in range(leaves):
        k = rr.choice((1, 2, 3, 4))
        img = Image.open(ROOT / f"assets/bank-leaf-{k}/parts/leaf.png").convert("LA")
        s = PPM / 3000 * rr.uniform(0.9, 1.25) * (1.5 if k == 4 else 1)
        img = img.resize((round(img.width * s), round(img.height * s)), Image.Resampling.LANCZOS).rotate(rr.uniform(0, 360), Image.Resampling.BICUBIC, expand=True)
        img = img.resize((img.width, round(img.height * rr.uniform(0.42, 0.72))), Image.Resampling.LANCZOS)  # seen from low down
        lg, la = (np.asarray(v, float) for v in img.split())
        la = la / 255
        cx = round((0.14 + 0.72 * (i + rr.uniform(0.1, 0.9)) / leaves) * w)
        cy = round(up - rim[cx] * PPM + rr.uniform(0.0, 0.10) * PPM)
        X, Y = min(max(cx - img.width // 2, 14), w - img.width - 14), min(max(cy - img.height // 2, 4), h - img.height - 24)
        p = 12
        sh = soft(np.pad(la, p), 5)
        b = np.s_[max(0, Y - p + 9) : Y + p + 9 + img.height, X - p + 3 : X + p + 3 + img.width]
        g[b] *= 1 - 0.62 * sh[-g[b].shape[0] :]
        b = np.s_[Y : Y + img.height, X : X + img.width]
        fall = 1.08 - 0.30 * np.linspace(0, 1, img.height)[:, None]
        g[b] = g[b] * (1 - la) + lg * fall * rr.uniform(0.8, 1.05) * la
        al[b] = np.maximum(al[b], la)
    foot = np.clip((h - gy) / 40, 0, 1)
    d_ = ROOT / "assets" / f"soil-bank-{n}"
    (d_ / "parts").mkdir(parents=True, exist_ok=True)
    out = Image.merge("LA", tuple(Image.fromarray(np.clip(v, 0, 255).astype("uint8")) for v in (g, al * foot * 255)))
    out.save(d_ / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [w / 2, up], "at": [0, 0], "z": 1}
    (d_ / f"soil-bank-{n}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": f"soil-bank-{n}", "parts": [part]}, indent=2) + "\n")
    print(f"soil-bank-{n}", out.size, round((d_ / "parts/body.png").stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    bank(1, 1.5, 1, 3)
    bank(2, 1.9, 2, 4)
    bank(3, 1.2, 3, 2)
    bank(4, 1.7, 4, 3)
