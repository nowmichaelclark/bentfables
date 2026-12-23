#!/usr/bin/env python3
"""Render and judge many shots. Work files go to ~/.cache/bentfables/shots, never into the repo.

  kit.py render NAME...            check and render, 3 at a time (all shots: `all`)
  kit.py sheet OUT.png NAME...     one row of 8 frames for each shot
  kit.py strip OUT.png NAME START [STEP]   12 frames close together, to judge the timing
  kit.py still NAME...             the longest time with nearly no change, in seconds
  kit.py marks                     how many shots have each mark, and the shots without a mark
  kit.py reel OUT.mp4 NAME...      join shots, with number, name, view and mark in the corner

Beats: `python3 beat.py NAME`. Unused cut pictures: `bent tidy`.
It needs ffmpeg, Pillow and NumPy, and `cargo build --release` first.
"""
import collections, json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = pathlib.Path.home() / ".cache/bentfables/shots"
WORK.mkdir(parents=True, exist_ok=True)
FF = ["ffmpeg", "-v", "error", "-y"]


def run(*a, **k):
    return subprocess.run([str(x) for x in a], capture_output=True, check=True, **k).stdout


def video(n):
    f = WORK / f"{n}.raw.mp4"
    if sys.argv[1] != "render" and not f.exists():
        sys.exit(f"No video of {n} yet. Run: kit.py render {n}")
    return f


def every(f, names, jobs=3):
    with ThreadPoolExecutor(jobs) as p:
        return list(p.map(f, names))


def length(f):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))


def grey(n, w, h, fps):
    raw = run(*FF, "-i", video(n), "-an", "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-")
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def marks():
    """The view and the mark of each shot, from the Board. Mikey's mark wins."""
    rows = json.loads((ROOT / "scenes/board.json").read_text())["scenes"]
    m = {}
    for r in rows:
        mark = r.get("mikey", r.get("claude"))
        if r["scene"].startswith("shot-") and mark is not None:
            m[r["scene"][5:]] = (r.get("view", ""), float(mark))
    return m


def shots():
    return sorted(p.name[5:-11] for p in (ROOT / "scenes").glob("shot-*.scene.json"))


def render(n):
    f, bent = ROOT / f"scenes/shot-{n}.scene.json", ROOT / "target/release/bent"
    c = subprocess.run([bent, "scene", "check", f], capture_output=True, text=True)
    r = subprocess.run([bent, f, "--out", video(n)], capture_output=True, text=True)
    print(n, (c.stdout + c.stderr).strip().split("\n")[-1], "" if r.returncode == 0 else "RENDER FAILED " + r.stderr[-300:], flush=True)
    return c.returncode or r.returncode


def sheet(out, names):
    [video(n) for n in names]
    w, h = 245, 184
    im = Image.new("RGB", (w * 8, (h + 14) * len(names)), "white")
    d = ImageDraw.Draw(im)
    for i, a in enumerate(every(lambda n: grey(n, w, h, 10), names)):
        d.text((4, i * (h + 14) + 1), names[i], fill=(180, 0, 0))
        for j in range(8):
            im.paste(Image.fromarray(a[int((j + 0.5) * len(a) / 8)]), (j * w, i * (h + 14) + 13))
    im.save(out)


def still(n):
    a = grey(n, 160, 120, 10).astype(float).reshape(-1, 30, 4, 40, 4).mean((2, 4))
    best = now = 0
    for x in np.abs(np.diff(a, axis=0)).mean((1, 2)):
        now = now + 1 if x < 0.25 else 0
        best = max(best, now)
    print(f"{n} {best / 10:.1f} s of {len(a) / 10:.1f} s", flush=True)


def reel(out, names):
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    m = marks()

    def one(q):
        i, n = q
        view, mark = m.get(n, ("", None))
        t = "  ·  ".join(x for x in (f"{i}. {n.replace('-', ' ')}", re.sub(r"\s*\(.*?\)", "", view), f"{mark:g}/10" if mark else "") if x)
        im = Image.new("RGBA", (1440, 1080))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 1030, d.textlength(t, font=font) + 36, 1080), fill=(255, 255, 255, 235))
        d.text((18, 1036), t, font=font, fill=(0, 0, 0, 255))
        lab, res = WORK / f"{n}.lab.png", WORK / f"{n}.lab.mp4"
        im.save(lab)
        run(*FF, "-i", video(n), "-i", lab, "-filter_complex", "[0:v]scale=1440:1080,hqdn3d=3:3:6:6[a];[a][1:v]overlay,format=yuv420p",
            "-r", 30, "-c:v", "libx264", "-crf", 26, "-preset", "veryfast", "-c:a", "aac", "-ar", 48000, "-ac", 2, res)
        return res

    [video(n) for n in names]
    parts = every(one, list(enumerate(names, 1)))
    lst = WORK / "reel.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    run(*FF, "-f", "concat", "-safe", 0, "-i", lst, "-c", "copy", out)
    print(out, f"{length(out):.0f} s, the shots add up to {sum(map(length, parts)):.0f} s")


def main(a):
    if not a or a[0] not in ("render", "sheet", "strip", "still", "marks", "reel"):
        sys.exit(__doc__)
    cmd, a = a[0], a[1:]
    if cmd == "marks":
        m, s = marks(), shots()
        print(len(m), "marks:", " ".join(f"{k:g}:{v}" for k, v in sorted(collections.Counter(int(m[n][1] * 2) / 2 for n in s if n in m).items())))
        print("no mark:", " ".join(n for n in s if n not in m) or "none")
    elif cmd == "render":
        sys.exit(any(every(render, shots() if a == ["all"] else a)))
    elif cmd == "still":
        [video(n) for n in a]
        every(still, a)
    elif cmd == "strip":
        run(*FF, "-ss", a[2], "-i", video(a[1]), "-vf", f"fps=1/{a[3] if len(a) > 3 else 0.1},scale=400:-1,tile=6x2", "-frames:v", 1, a[0])
    else:
        {"sheet": sheet, "reel": reel}[cmd](a[0], a[1:])


main(sys.argv[1:])
