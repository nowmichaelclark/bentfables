"""The kit of the quiet scenes (D44, D45): `shot.py` plus fade, openings, light and fog.

    python3 tools/shots/quiet.py example     writes scenes/quiet-example.scene.json (do not commit it)

For a new scene, write a script that starts with `from quiet import *`, builds
a `Quiet`, and ends with `s.finish()`. The scene file is the original after
that (plan/scenes.md): change it with `bent scene` or the app. finish() stops
if the file is there. AGAIN=1 writes it again.

    s = Quiet('owl-moon', 60)                 60 seconds
    s.cam = lambda t: (1440, 1080, 1)         x, y and zoom at time t
    s.put('prang-owl', 1300, 1700, 1200, ...) as in shot.py: x, y, height
    s.fade(.5) or s.fade(lambda t: ...)       of the member that was put last
    s.inside(points, of='owl')                it shows only inside the points
    s.on('owl/body'), s.run(-40)              it sits on a part, it repeats

Times are seconds, sizes are stage pixels (2880 x 2160). Keep few keys: a low
`rate` (keys a second) for all that is slow. A scene file stays near 1 MB.
"""
import sys
from shot import *
from shot import Shot, R, mix, noise, ss, path
import json, os, random
from math import pi, sin, cos

BG = '../assets/bg-{}/{}.rig.json'


def gust(t, winds):
    """The wind at time t. winds: (start, peak, end, strength)."""
    return sum(k * ss(a, b, t) * (1 - ss(b, c, t)) for a, b, c, k in winds)


def blink(t, blinks):
    """How far an eyelid is shut, as the pose of a `lid` part. blinks: (start, how long it stays shut)."""
    v = 0
    for a, h in blinks:
        d = .1 if h < .4 else .5
        v = max(v, ss(a, a + d, t) * (1 - ss(a + d + h, a + d + h + d * 1.4, t)))
    return dict(scale=(1, max(.03, v)), show=v > .04)


class Quiet(Shot):
    kind = 'quiet'

    def __init__(s, name, length, **k):
        super().__init__(name, length, **k)
        s.more = {}

    def of_last(s, **k):
        s.more.setdefault(s.cast[-1]['name'], {}).update(k)

    def fade(s, g, step=.5):
        """0 is nothing, 1 is all of it: a number or a function of time."""
        s.of_last(fade=(g if callable(g) else lambda t: g, step))

    def inside(s, points, of=None):
        s.of_last(inside=dict(**({'of': of} if of else {}), points=[[round(float(x), 1), round(float(y), 1)] for x, y in points]))

    def on(s, target):
        s.of_last(on=target)

    def run(s, speed):
        s.of_last(run=speed)

    def pin(s, x, y):
        """The point of the picture that stands on x, y of `put`."""
        m = s.cast[-1]
        m['_'] = m['_'][:3] + ((x, y),) + m['_'][4:]

    def photo(s, name, which, at, k, quiet=False, x=1440, y=1080, z=-50, depth=.5, f=None, rate=1):
        """A background with its point `at` on x, y, k times as big."""
        s.put(BG.format(which, 'bg-quiet' if quiet else 'bg-' + which), x, y, k, pivot=None, z=z, depth=depth, name=name, f=f, rate=rate)
        s.pin(*at)

    def plant(s, name, which, at, k, outline, foot, f, z=-49, depth=.5, quiet=False, rate=6):
        """A plant of the photo moves: a second copy of it, inside the outline
        of the plant, turns on its foot. Give about 1 degree. The points are
        pixels of the photo. at, k and depth are as in photo()."""
        S = lambda p: (1440 + (p[0] - at[0]) * k, 1080 + (p[1] - at[1]) * k)
        x, y = S(foot)
        s.photo(name, which, foot, k, quiet, x, y, z, depth, f, rate)
        s.inside([S(p) for p in outline])

    def paper(s, name, x, y, k=2.4, z=0, depth=1, f=None, rate=1):
        """White paper: light, mist, snow. Its middle is on x, y."""
        s.photo(name, 'old-paper', (1440, 1080), k, True, x, y, z, depth, f, rate)

    def black(s, name, g, z=30):
        """A black sheet over all of the frame: night, or a day that ends."""
        s.put('photo-pine-edge', 1440, 1080, 1, pivot=None, z=z, depth=0, name=name, rate=1, f=lambda t: dict(sx=30, sy=14.5), whole=True)
        s.pin(156, 988)  # a black place in this photo
        s.fade(g)

    def put(s, rig, x, y, h=None, whole=False, **k):
        """whole: h is a scale, not a height, as for a rig path."""
        return super().put(f'../assets/{rig}/{rig}.rig.json' if whole else rig, x, y, h, **k)

    def fog(s, name, x, y, k, speed, g, z=0, depth=1, flip=False):
        """A soft strip of fog that drifts. speed: stage pixels a second."""
        s.put('fog-ground', x, y, k, whole=True, pivot=None, z=z, depth=depth, flip=flip, name=name, rate=3,
              f=lambda t: dict(x=speed * (t - s.L / 2), y=14 * sin(2 * pi * t / 13 + x)))
        s.pin(1500, 224)
        s.fade(g)

    def glow(s, name, x, y, first, last, g, n=22, z=-45, depth=.15, move=None):
        """Light round a moon or a sun: n thin discs, one in the other.
        g is the fade of one disc (.03 is much). move(t) gives (dx, dy)."""
        f = (lambda t: dict(x=move(t)[0], y=move(t)[1])) if move else None
        s.paper(name + '-host', x, y, 1, -60, depth, f, 4)
        s.fade(0)
        for j in range(n):
            r = first + (last - first) * (j / (n - 1)) ** 1.6
            s.paper(f'{name}{j}', x, y, 2.4, z, depth)
            s.inside([(1440 + r * cos(2 * pi * i / 40), 1080 + r * sin(2 * pi * i / 40)) for i in range(40)], of=name + '-host')
            s.fade(g)

    def beam(s, name, x, w, g, z=-10, depth=.6, down=2100, n=8, seed=1):
        """A sunbeam: n thin sheets, one in the other, so that no edge shows.
        x and w are at the top. It gets wider and fainter to the ground."""
        q = random.Random(f'{seed}{name}')
        for j in range(n):
            f = 1 - j / n
            end = 700 + (down - 700) * (.35 + .65 * f) * q.uniform(.93, 1.05)
            c, half = x + q.uniform(-.05, .05) * w, w * f / 2
            Y = [-500 + (end + 500) * i / 9 for i in range(10)]
            side = lambda e: [(c - .21 * (y + 500) + e * half * (1 + .55 * (y + 500) / 2800) * (1 - .5 * (i / 9) ** 4), y) for i, y in enumerate(Y)]
            s.paper(f'{name}{j}', 1440, 1080, 2.4, z, depth)
            s.inside(side(-1) + side(1)[::-1])
            s.fade((lambda t: g(t) / n) if callable(g) else g / n)

    def finish(s):
        """Writes the scene, one line for each member and key."""
        s.save()
        fn = f'{R}scenes/{s.kind}-{s.name}.scene.json'
        with open(fn) as h:
            d = json.load(h)
        for m in d['cast']:
            k = s.more.get(m['name'], {})
            m.update({f: k[f] for f in ('inside', 'on', 'run') if f in k})
            if 'on' in k:
                m.pop('depth', 0)
        for who, k in s.more.items():
            if 'fade' in k:
                d['keys'] += [dict(t=t, who=who, fade=v, ease='linear' if t else 'step') for t, v in few(*k['fade'], s.L)]
        d['keys'].sort(key=lambda k: k['t'])
        lists = {n: d.pop(n) for n in ('camera', 'cast', 'keys') if d.get(n)}
        rows = [f' {json.dumps(a)}: {json.dumps(b)}' for a, b in d.items()]
        rows += [f' "{n}": [\n  ' + ',\n  '.join(map(json.dumps, v)) + '\n ]' for n, v in lists.items()]
        with open(fn, 'w') as h:
            h.write('{\n' + ',\n'.join(rows) + '\n}\n')
        print(fn, os.path.getsize(fn) // 1024, 'KB')


def few(g, step, length):
    """The fade g as few keys (time, value), with straight lines between them."""
    n = max(1, round(length / step))
    T = [min(length, i * step) for i in range(n)] + [length]
    V = [max(0, min(1, g(t))) for t in T]
    V = [v if v > .004 else 0 for v in V]  # nothing is nothing: the renderer skips a member only at exactly 0
    if max(V) - min(V) < .004:
        return [(0, round(V[0], 3))]
    out, i = [0], 0
    while i < n:
        j, lo, hi = i + 1, -9e9, 9e9  # the slopes that keep every value between within .006
        while j < n:
            lo, hi = max(lo, (V[j] - .006 - V[i]) / (j - i)), min(hi, (V[j] + .006 - V[i]) / (j - i))
            if not lo < (V[j + 1] - V[i]) / (j + 1 - i) < hi or (V[j] == 0) != (V[j + 1] == 0) or (V[i] == 0) != (V[j] == 0):
                break
            j += 1
        out.append(j)
        i = j
    return [(round(T[k], 3), round(V[k], 3)) for k in out]


def example():
    """An owl on a misty night. The moon light comes, and it blinks."""
    s = Quiet('example', 12)
    s.cam = lambda t: (1440, 1080, mix(1, 1.2, ss(1, 11, t)))
    s.photo('background', 'night-stars', (745, 560), 2.0, depth=.1)
    s.put('photo-moon-full', 2400, 640, 420, pivot='mid', z=-44, depth=.15, name='moon')
    s.glow('glow', 2400, 640, 230, 1300, .025)
    s.fog('mist', 1500, 1750, 1.4, 14, lambda t: .5 * ss(0, 6, t), z=-20, depth=.6)
    lid = lambda t: blink(t, [(3, .08), (6.5, .08), (9, 1)])
    s.put('prang-owl', 1300, 1330, .36, whole=True, pivot=None, z=5, name='owl', rate=15,
          f=lambda t: dict(sy=1 + .007 * sin(2 * pi * t / 4.4)),
          parts={'head': lambda t: path([(0, -2), (4, -2), (5, 4), (12, 4)], t)[0], 'lid_left': dict(rate=30, f=lid), 'lid_right': dict(rate=30, f=lid)})
    s.pin(1863, 3082)
    s.beam('beam', 2300, 420, lambda t: .3 * ss(2, 8, t))
    s.black('dark', lambda t: .7 - .6 * ss(1, 7, t))
    s.finish()


if __name__ == '__main__':
    if sys.argv[1:] != ['example']:
        raise SystemExit(__doc__)
    example()
