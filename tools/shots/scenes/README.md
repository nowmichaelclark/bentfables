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
- `b053_*.py` are the older photo scenes of B-053 and B-054, one script for each scene.
  `parts_b053/` holds what some of them share: shapes and the code that finds them.
  On 2026-12-30 all 36 ran. The values were compared with the scene every 0.13 seconds.
  In 31 of them the pictures and the values agree (fades within 0.02, places within one pixel).
  Their files have more keys, because the kit now writes them in another way.
  `surf_feather` has one fade that differs a little.
  `fox_dusk` uses two other leaves. In `twig_in_water` and `wire_swallows` 14 and 15 things move in another way.
  `snow_story` is older than its scene. Do not copy the results of these four.
- `unused_b053/` holds scripts whose result is not in `scenes/` on `main`. They also write drafts to `out/`.
  `dust.py` (attic-dust) and `orb.py` (web-light) use the same pictures as the scenes on the branches
  `claude/quiet-dust` and `claude/quiet-web`. `eave.py` writes `last-drop`, a scene that was never sent in.
  `owl2.py` and `skunk2.py` are one-time changes to `owl-moon` and `skunk-oaks`. They read the scene from `main`,
  and their results differ from it. `kit2.py` holds early helpers. It writes nothing on its own.
- `mephitis/` holds the working scripts of the skunk film. It has its own README.
- Other scenes were changed by hand or by a script in `tools/shots/`.
