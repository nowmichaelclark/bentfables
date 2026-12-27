"""An ear in a photo turns round its own long axis, so that its shape changes (B-055). `hearth.py` uses it.

The ear is a cup. When it turns, the inside goes out of sight at one edge and the back comes
into view at the other. The photo does not show the back, so the ear's own edge stands in for it.
"""

import numpy as np
from flax import take
from kettle import ramp


def line(points, n):
    """`n` points at one distance along a line."""
    p = np.array(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def turned(raw, ground, left, right, box, turn, lean, narrow, hold=0.0):
    """The box with the ear turned over `ground`.

    left, right: the edges of the ear from its foot to its tip. turn, lean: degrees. narrow: how much of the
    width goes. hold: 0 when the middle of the ear stays, 1 when its right edge stays.
    """
    a, b, c, d = box
    n, m = 121, 161
    left, right = line(left, n), line(right, n)
    middle, half = (left + right) / 2, (right - left) / 2
    s = np.linspace(0, 1, n)[:, None]
    grow = ramp(s / 0.45)  # nothing turns at the foot
    ang, rel = np.radians(lean) * grow, middle - middle[0]
    mid = middle[0] + np.concatenate([rel[:, :1] * np.cos(ang) - rel[:, 1:] * np.sin(ang), rel[:, :1] * np.sin(ang) + rel[:, 1:] * np.cos(ang)], 1)
    wide = half * (1 - narrow * grow)
    mid = mid + (half - wide) * hold
    v = np.linspace(-1.12, 1.12, m)[None, :]
    phi = np.arcsin(np.clip(v, -1, 1)) - np.radians(turn) * grow
    old = np.where(np.abs(v) > 1, v, np.sin(phi) * 0.93)
    new_x, new_y = mid[:, :1] + wide[:, :1] * v, mid[:, 1:] + wide[:, 1:] * v
    tex = take(raw, middle[:, :1] + half[:, :1] * old, middle[:, 1:] + half[:, 1:] * old)
    solid = ramp((1.07 - np.abs(v)) / 0.20) * np.ones((n, 1))
    # Lay the net on the pixels: many fine points, each spread over its four pixels.
    yi, xi = np.linspace(0, n - 1, n * 6), np.linspace(0, m - 1, m * 2)
    xx, yy = np.tile(xi, (len(yi), 1)), np.tile(yi[:, None], (1, len(xi)))
    px, py, pt, ps = (take(q, xx, yy) for q in (new_x, new_y, tex, solid))
    seen, cover, hit = (np.zeros((d - b, c - a)) for _ in range(3))
    fx, fy = np.floor(px).astype(int), np.floor(py).astype(int)
    for ox in (0, 1):
        for oy in (0, 1):
            g = (1 - np.abs(px - fx - ox)) * (1 - np.abs(py - fy - oy))
            ix, iy = fx + ox - a, fy + oy - b
            ok = (ix >= 0) & (iy >= 0) & (ix < c - a) & (iy < d - b)
            for page, value in ((seen, g * pt), (cover, g * ps), (hit, g)):
                np.add.at(page, (iy[ok], ix[ok]), value[ok])
    inside = np.clip(cover / np.maximum(hit, 1e-6), 0, 1) * (hit > 0.05)
    return ground * (1 - inside) + seen / np.maximum(hit, 1e-6) * inside
