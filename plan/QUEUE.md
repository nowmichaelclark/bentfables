# The queue

Updated: 2026-12-30 (B-055 is wrapped up; the quiet scenes: B-053 to B-056; B-058 the player's own repo, D46). Write this
file again each time. One line for each row. The full text of each row is in `rows.md`.

## Phase

**The app.** Bent Fables is a Rust app for cut-out animation, used by
Mikey and by Claude (D15). B-015 to B-021 are done. Mikey cut out the
kurd-man and tried it. His notes became B-024 to B-027, now done.

## Next session

- **The quiet scenes** (D44, D45) run until Mikey says stop. One thread does B-053 and B-054 together. The other does B-056 and then B-055. A conductor thread marks each scene and sends Mikey the good ones.
- The tools of D41 are all in the app (B-041 to B-052, `app-tools.md`).
- **The short scenes** (`scenes/shot-*`, 241 of them) are opened and changed with `scenes.md`, and judged with `tools/shots/README.md`. Next there: lift the shots under 8.5, and put the shots of s2 and s6 to s10 on the beat (`bent scene beat snap`). New scenes can start now, in small sets made with the app's own tools.
- Mikey gives marks and notes on the Board page. Read them with `bent board notes`.
- Mikey tries the app (B-028) and looks at the puppets (B-040) and the reels when he likes.

## Waits on Mikey

Mikey watches each ready video and says how it feels. Then `/tune` runs.

| # | Row | Status |
|---|---|---|
| B-028 | Try the app: Scene > New, add the kurd-man, puppet him, save (B-024 to B-027) | **ready** |
| B-040 | Look at the 1295 Georgia puppets and fall props, and say which ones feel right | **ready** |
| B-055 | Say if real adults in photos may move their hands (whittler, peas, washday, grindstone), and if `quiet-knitting`, with a real child, stays | asked |
| B-055 | Watch `quiet-roof-horse` and say how it feels | sent to Mikey, no answer yet |
| B-056 | Say if the quiet scenes get quiet nature sounds | open |

## Build

The four avenues of the quiet scenes (D44). Two at once, at most. Only B-056 changes `assets/` and the notices.

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-053 | Quiet scenes: forest and weather | the default, medium | **in work**: new scenes follow until Mikey says stop |
| B-056 | New material: calm people, plants for the front, resting animals, the backs of hands | the default, medium | the figures are in, waiting on Mikey for sounds |
| B-054 | Quiet scenes: water and birds | the default, medium | **in work**, in the same thread as B-053 |
| B-055 | Quiet scenes: everyday people | the default, medium | wrapped up (2026-12-30): no new story until Mikey asks. The horse on the roof is sent to Mikey, no answer yet. Its open notes are in `rows.md` |
| B-058 | The scene player in a repo of its own, so Broken Friends does not fetch the pictures | the default, medium | built (2026-12-30): `nowmichaelclark/bentplayer`. Open: Mikey makes it public, then both pull requests merge |
