# For Claude Code sessions

This repo is **Bent Fables**. It makes short black and white cutout
animations for YouTube (`README.md`). Later, Broken Friends uses the same
files for its cutscenes. We started it on 2026-12-07.

## Start of every session

1. Read `plan/QUEUE.md`. "Run B-NNN" means that row. The full text of the
   row is in `plan/rows.md`.
2. Read `plan/tech.md` and `.claude/skills/cycle/SKILL.md` (the rules of
   every session). Mikey starts a session type with `/<type>`, or several
   sessions with `/cycle start`.
3. To open or change a scene, read `plan/scenes.md`. The scene file is the
   original. Do not commit videos.
4. Do not edit `plan/MIKEY.md` if it exists. It is Mikey's file.

## The most important rules

- **Safe licences only.** Each picture, model, font and sound must allow
  commercial use. Mikey may sell or monetise the work later. Write each
  source in `THIRD-PARTY-NOTICES.md` before you commit it. Use BiRefNet
  (MIT), not BRIA RMBG (D1).
- **Pictures** can come from any site, or from Mikey (D5, D38). Use a picture
  only if its own licence allows changes and commercial use: public domain,
  CC0, CC BY, the Pexels licence or the Unsplash licence. Do not use NC or
  ND licences. Ask Mikey before you use CC BY-SA. Do not draw a thing that a
  real picture can show (D39).
- **No AI-generated pictures** (D6). Skip a picture that is AI-made or
  tagged as AI. Do not make or fill in pixels with an AI model (no image
  generation, no AI inpainting). Tools that only cut out or measure a picture,
  such as BiRefNet, are allowed.
- **Light on the laptop.** Mikey's laptop has 7.6 GB of RAM (about 1.5 GB
  free while Claude runs), a GTX 1650 with 4 GB and Fedora 45. Do not run a
  model or a tool that needs more than about 1.5 GB of RAM. Do not start a
  web browser to render. Say the size of each download before it starts.
- **Look at little.** Do not load full pictures or video into your context.
  Read the rig and scene files. To check a render, make one small contact
  sheet of frames and look at that.
- **Same input, same video.** The same files and seeds must always make the
  same frames and the same sound.
- **The game reads the same files.** Keep the rig and scene formats simple
  and written down in `plan/format.md`, so that Broken Friends can play them
  later. Its rules are Rust first and 60 fps on integrated graphics.
- **Music by mood, not by file.** A scene names its music as a Ballad Falls
  seed and request. Do not commit rendered audio as the source of a scene
  (D2).
- **Mikey decides.** If the plans do not answer a design question, build
  the simplest version and ask Mikey. When he agrees to a decision, write it
  in `plan/decisions.md` with his name and the date.
- **One job per row.** Write ideas for later in `plan/inbox.md`, one line
  for each idea.
- **Mark guesses.** If you did not check a statement about a tool, a model,
  a licence or speed, add `[unverified]` after it.
- **Make tools and skills** when you do a check or a procedure for the
  second time. The skills keep the names of the shared skills of Broken
  Friends and Ballad Falls.
- **Research goes in the wiki**: `nowmichaelclark/hub`, folder
  `wiki/Bent Fables/`. Follow the hub's `CLAUDE.md`.
- **Ask before you delete or move a file.**
- **Land changes on `main`.** Run the checks, then push to `main`, as Broken
  Friends does.

## How Claude talks to Mikey

These rules are the same in Broken Friends and Ballad Falls.

- **Ask Mikey only about feel and taste.** Do not ask him technical
  questions. He watches the videos and says what he feels.
- **Report facts that you checked.** Say what you ran, read or measured,
  and what it showed. If you did not check a statement, mark it
  `[unverified]`.
- **A behavior that agrees with a row or a decision is not a weak spot.**
  If you think that the row or the decision is wrong, ask Mikey about it
  as a taste question.
- **If you cannot tell if a result is intended, say so.** Name the row or
  the decision that does not answer it.

## Writing style

Write prose about 80% of the way to Simplified Technical English (ASD-STE100).
Use short sentences (25 words at most, 20 in a step), the active voice and
simple words. The rules and a scanner are in the `/plain-style` skill.

## Skills (`.claude/skills/`)

Session types. Mikey starts each one. The model and effort are in the skill.

- `/cycle`: pick the next session from `plan/QUEUE.md`. `/cycle start` (or
  "continue the queue") keeps up to two running.
- `/build`: build the rows of the Build table, or the rows that you name.
- `/tune`: turn Mikey's notes on a video into new values.
- `/fix`: find a bug, show it, fix it, and add the check for the next one.
- `/hygiene`: clean after a run of rows. No features.
- `/research`: research for the wiki and the next row. `lab` tests an
  idea, `scout` looks for better ways.
- `/birdseye`: plan with Mikey, red-team the plan, sort the inbox.

Helpers. A session can use these on its own.

- `/finish`: the end of every row (`tools/check.sh`, `QUEUE.md`, commit,
  push).
- `/plain-style`: the writing style, and a scanner for `.md` files.
- `/verify`: check `[unverified]` claims against primary sources.

Sessions may run the checks, the tests, `bent scene`, read-only git and gh,
commit and push without a prompt (`.claude/settings.json`). A force push
still asks. Do not change that file except in a `/workflow` session.
