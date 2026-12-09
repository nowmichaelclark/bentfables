# Decisions

Only Mikey makes decisions. Each row has his name and the date.

| # | Decision | Who, when |
|---|---|---|
| D1 | Background removal uses BiRefNet (MIT licence), not BRIA RMBG-2.0 (non-commercial licence). Mikey may sell the work later, so every part must be safe for commercial use. | Mikey, 2026-12-07 |
| D2 | The music comes from the Ballad Falls core. In Broken Friends the music will change with the place: a deep cave gets a new song that fits it (Ballad Falls roadmap item 18). | Mikey, 2026-12-07 |
| D3 | The animation work has its own repo, Bent Fables, and not a folder in Broken Friends. YouTube videos come first. Broken Friends cutscenes come later, from the same files. | Mikey, 2026-12-07 |
| D4 | The look: black and white paper cutouts on pins, like the early Monty Python animations ("Sit Up", series 1, episode 1). Splashes of colour may come later. | Mikey, 2026-12-07 |
| D5 | Pictures come from Pexels, Unsplash (the free photos only, not Unsplash+), Wikimedia Commons and Openverse, or from Mikey. | Mikey, 2026-12-07 |
| D6 | No AI-generated pictures. | Mikey, 2026-12-07 |
| D7 | The first videos need no music. Mikey can add music himself when he uploads them to YouTube. The Ballad Falls music (B-002) comes later. | Mikey, 2026-12-07 |
| D8 | Each video has its own feel. The first video is gentle and looks somewhat natural: a skunk lies among fallen leaves, opens its mouth and moves its paws, legs or belly a little. | Mikey, 2026-12-07 |
| D9 | The YouTube videos are 4:3 at 4K, 30 fps, in high quality. Mikey's export settings show the target (`tech.md`, "Output"). The settings can change. | Mikey, 2026-12-07 |
| D10 | Tools are written in Rust where a good Rust option exists, to keep them fast and light on the laptop. Python stays only where Rust has no good option (for example the one-time PyTorch export of a model). | Mikey, 2026-12-08 |
| D11 | The skunk video uses 30 drawn fps ("Let's stick with 30fps for now"). | Mikey, 2026-12-08 |
| D12 | Puppet keyframes are pose by pose: Mikey pauses the scene, sets the pose of a part, and sets a key at that time. | Mikey, 2026-12-08 |
| D13 | Each joint can have a range of motion (a limit). Claude sets a first limit for each joint of a puppet. Mikey can change a limit, lock it or unlock it in puppet mode. Claude and the tools learn his preferences for limits from his changes over time. | Mikey, 2026-12-08 |
| D14 | Delete the Python cutting tool `tools/cut.py`: `bent cut` (B-012) makes the same files ("Can delete it"). | Mikey, 2026-12-08 |
| D15 | Bent Fables becomes an app on Mikey's computer, made in Rust, only for cut-out animation. Mikey uses it himself (cut out a puppet, pick a background from a picture, add several puppets to a scene, change joint limits), and Claude and the local tools use it too, through the same files and commands. Puppet mode is the starting point. | Mikey, 2026-12-08 |
| D16 | Claude sets the first joint limits of a puppet, and Mikey can change them easily in the app. | Mikey, 2026-12-08 |
| D17 | The white hair edge in the skunk v4 video (B-015) is good enough for now. Some white still shows on the fine hairs. Make it better later ("I would love for it to be even better at some point"). | Mikey, 2026-12-09 |
| D18 | A hole under a cut part (for example an arm cut out of the chest) gets a paper patch. The app picks a first colour from the pixels around the cut, and Mikey can change it with a colour picker. A part can also keep its hole ("allowing a hole as well might make sense in some instances"). | Mikey, 2026-12-09 |
| D19 | The app has a joint viewport: a panel beside the 4:3 stage that shows the picked joint's part up close, apart from the scene that plays. | Mikey, 2026-12-09 |

## Decided against

None yet. The technical choices that are not Mikey's decisions are in
`tech.md`.
