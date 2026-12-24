"""How much of the picture changes, one line for each second (B-054).

    python3 tools/motion.py scenes/quiet-under-leaves.scene.json
    python3 tools/motion.py out/video.mp4 [--limit 14]

A still frame cannot tell if a viewer finds a small movement. This can. It
draws a scene to out/motion-<name>.mp4 at 10 pictures a second, which can take
some minutes, or it reads a video that is there. Then it compares frames
0.2 s apart, at 320 x 240. Each number is the share of the picture, in percent,
that changes by more than --limit grey levels (of 255).

Good for a small thing in a quiet scene: near 0 in the waits, clear peaks when
it moves, and no slide of the camera at the same time (a slide gives 15 to 60).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H, STEPS = 320, 240, 5


def draw(scene):
    """A video of the scene, drawn at 10 pictures a second."""
    data = json.loads(scene.read_text())
    data["drawn_fps"] = 10
    name = scene.name.removesuffix(".scene.json")
    copy, video = ROOT / f"out/motion-{name}.scene.json", ROOT / f"out/motion-{name}.mp4"
    copy.parent.mkdir(exist_ok=True)
    copy.write_text(json.dumps(data))
    done = subprocess.run([ROOT / "target/release/bent", copy, "--out", video], cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr.strip()[-500:])
    return video


def shares(video, limit):
    """For each step of 0.2 s: how much of the picture changed, in percent."""
    size, before = W * H, None
    run = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={STEPS},scale={W}:{H}",
                            "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while len(frame := run.stdout.read(size)) == size:
        if before:
            yield 100 * sum(abs(a - b) > limit for a, b in zip(before, frame)) / size
        before = frame
    if run.wait():
        raise SystemExit("ffmpeg could not read the video")


def main(args):
    limit = 14
    if "--limit" in args:
        i = args.index("--limit")
        limit = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1:
        raise SystemExit(__doc__)
    path = Path(args[0]).resolve()
    row = list(shares(draw(path) if path.name.endswith(".scene.json") else path, limit))
    for s in range(0, len(row), STEPS):
        print(f"{s // STEPS:4d} s " + "".join(f"{v:6.1f}" for v in row[s:s + STEPS]))


if __name__ == "__main__":
    main(sys.argv[1:])
