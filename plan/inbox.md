# Inbox

Ideas for later, one line each.

- Splashes of colour on one part (a mask), after the black and white look works.
- The Broken Friends cutscene player: a small Rust node that reads the same rig and scene files.
- Vertical 9:16 renders for YouTube Shorts.
- Cutouts made from the game's own 3D models, drawn in black and white, so the cutscene characters match the game.
- A thin dark paper edge or a soft drop shadow under each cutout, if the parts look flat on the paper.
- Compare the BiRefNet-lite masks at 512 px and 1024 px (`bent cut mask --size`) for look, peak RAM and workflow, on two or three pictures (Mikey's idea, 2026-12-07).
- A lying skunk: cut a resting photo if one with a safe licence appears, or redraw the Prang skunk's legs folded by hand from its own pixels (no AI), so that the paws can move.
- A sourwood leaf for the Georgia lookbook: the Commons photos found in B-009 are CC BY-SA (ask Mikey), and Pexels had none.
- Make 30 drawn fps the default of `drawn_fps` in `plan/format.md` and `src/` if Mikey wants it for every video (D11 names only the skunk video).
- Let `bent cut` find onnxruntime without the Python venv (the `ort` crate's own download, or a system package), so the venv can go one day.
- The app: a way to use a CC BY-SA picture for a background after Mikey says yes (B-018 refuses it).
- `bent cut`: make the fringe step better, because some white still shows on the skunk's fine hairs in v4 (D17). Measure it on a close-up first.
- The app: "Move to a bigger copy" could take a Commons link too, with `bent commons` (2026-12-12).
- Red-team 2026-12-13: try `bent commons` once on Mikey's laptop with a real Commons link. The cloud cannot reach Commons, so the API field names are still [unverified] (`tech.md`, "Fill in from Commons"), and the Commons buttons depend on them.
- Puppets still missing because Commons has only small drawings (under 960 px): alligator, cardinal, catfish and bullfrog. Look on Openverse or in old plates (2026-12-22).
- The fiddler's bow and the grasshopper's jumping leg cross the body, so they do not move. The cutter needs a way to paint the body behind a part that cuts it in two (2026-12-22).
- `bent scene ... d58` rounds the time to 0.001 s, so a `step` key at some drawings (2, 5, 8 ...) shows one drawing late. The app's camera marks round down (2026-12-23).
- `look:` lines (`bent scene check`) say "it moves backwards" about 200 times in the old shots. Look at ten of them and make the rule better (2026-12-23).
- The app shows the beats, but it does not play the music and cannot give a scene its music (2026-12-23).
- `bent scene doctor` found 27 cut edges and 7 still times in the old shots. Look at them when the shots are lifted (2026-12-23).
- Sparks as an effect: the library has no picture of a spark (B-047, 2026-12-23).
- Torn paper as an opening: the edge of an opening is smooth now (B-048, 2026-12-23).
- `tools/puppets.py add` makes many new figures from `assets/puppets.list.json`. The app makes one at a time (`bent cut new`, `bent cut ink`). A `bent` command for the list, and then the script can go (B-052, 2026-12-23).
- Pillow 13 cuts off the fraction of a polygon point, but `pil_coord` rounds it. Whole points are the same, so no figure changes. Look at it when `cut.json` gets points with a fraction (B-052, 2026-12-23).
- Quiet nature sounds (B-056 looked): Yellowstone's sound library and many `aporee` items on archive.org are public domain, and BigSoundBank is CC0. A scene would need a `sounds` list. Mikey has not said yet if he wants it.
- The app plays a `fade` key, but it has no row in the timeline and no slider for it (B-057, 2026-12-23).
- A glow round a moon or a sun, made of thin discs one in the other. `tools/shots/quiet.py` makes it, the app cannot (D41, 2026-12-23).
- A sunbeam with a soft edge, made of thin sheets. The kit makes it, the app cannot (D41, 2026-12-23).
- A plant of the background photo that moves: draw round it, set its foot, and it sways. The kit does it with a second copy of the photo (D41, 2026-12-23).
- Night, or the end of a day: a dark sheet over the frame with a fade. The kit does it, the app has no button (D41, 2026-12-23).
- Fog as an effect: `fog-ground` strips that drift at some depths. The kit makes them, `bent scene effect` cannot (D41, 2026-12-23).
- A blink as a ready move, for a figure with a `lid` part. The kit has it, `bent scene do` does not (D41, 2026-12-23).
- A quiet scene: a flower opens its many small flowers, one ring after the other, during one minute (`bg-tithonia`). Not directly after another time-lapse (2026-12-24).
- quiet-peas: the person stays still, and one pod slips down the heap in the bowl and comes to rest, others settle after it. Only after Mikey has answered if adults in photos may move their hands (B-055, 2026-12-27).
- Quiet scene: a stubborn frog swims to a frog that calls across the pond, and rests beside two reeds. One of them is a heron's leg. It needs photos of a frog that swims (B-054).
- A quiet story: a dung beetle that does not give up. It pushes its ball up a slope, the ball rolls back, a stalk lies in the way, another beetle takes hold. At the top the ball rolls down by itself. The beetle digs, and the ball sinks into the earth. Last picture: smooth ground, one grain still moves (B-055, 2026-12-30). Photos: one Scarabaeus in seven poses, CC BY, iNaturalist observation 103109352. Other end: the ball rolls away and lies in the beetle's own hole. Fact: beetles climb on the ball to find their direction, https://pmc.ncbi.nlm.nih.gov/articles/PMC3261170.
