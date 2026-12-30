# Scripts that wrote quiet scenes (B-053, B-054, B-055)

Each script here wrote the scene `scenes/quiet-<name>.scene.json`. The scene
file is the original (`plan/scenes.md`). A script only helps when you want to
change the timing of a whole scene, for example the gallop in `roof_horse.py`.

```sh
~/.cache/bentfables/venv/bin/python tools/shots/scenes/roof_horse.py
```

It writes a draft to `out/quiet-roof-horse.scene.json`. It never writes to
`scenes/`. Look at the draft first, then copy it over the scene.

- `kit_sc.py` is what the scripts share. `lnc.py` and `pc.py` place the
  pictures of the lion and of the parlor.
- The scripts in `tools/shots/` make the figures. These scripts only read them.
- On 2026-12-30 every script ran, and the result was compared with its scene.
  All but four gave exactly the same scene.
- `china_cat.py` gives a pin that is one pixel lower in ten figures.
- `flowers.py`, `quay.py` and `knitting.py` are older than their scenes. There
  the people moved, and now they stay still. Do not copy their results.
- `story_kit.py NAME` writes the photo stories of B-053 and B-054 from their `story_*.py`.
  The names are `rabbit-clover`, `wren-fox`, `the-stone` and `last-ice`. `story_snow_wood.py` runs alone.
  `story_sources.json` names the photo behind each source file, because the photos and masks are not in the repo.
  On 2026-12-30 two stories came out exactly the same. `wren-fox` and `the-stone` differ only in a few fades.
  The snow has the same pictures, but other keys than its scene.
- Other scenes were changed by hand or by a script in `tools/shots/`.
