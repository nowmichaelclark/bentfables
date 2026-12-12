# Scout mode: look for better ways

Mikey starts it with `/research scout`, or `/research scout <area>` (for
example `/research scout the cut`). A normal research session answers one
question. A scout session has no question. It looks for new techniques,
math, models and tools that could solve the project's hardest problems
better than we do now. It changes no app code.

## Steps

1. **Find the hard problems.** Read `README.md`, `plan/decisions.md`, the
   phase in `plan/QUEUE.md`, the open rows, `plan/inbox.md` and the Weak
   spots of the last 20 commits (`git log -20`). Pick three to five
   problems where a better method would matter most. Examples are the
   white edge on fine hair (D17), the feel of puppeting, and the render
   time and RAM. Others are the paper look and the file format that
   Broken Friends reads. With an area, pick the problems in that area.
2. **Read how we do it now.** For each problem, read its part of
   `plan/tech.md` or `plan/format.md`, and the code that it names. A
   candidate must beat this.
3. **Scout widely, in parallel.** Send one subagent for each problem.
   Tell each one to look in:
   - papers of the last two years: image matting, 2D animation and
     rigging, stylized rendering.
   - other cutout and 2D animation tools, and their write-ups.
   - open-source code: Rust crates (`gh search repos <words> --sort
     updated`, crates.io), and new releases of egui, tiny-skia, ort and
     BiRefNet.
   - math from other fields that fits the problem (filters, easing,
     inverse kinematics, sampling).
   Each subagent sends back candidates with the source URL, its date and
   its license.
4. **Judge each candidate.** Write what it is, which problem it solves,
   and why it could beat what we do. Give its cost (RAM, render time,
   download size, our work), its license and its risk. Name one cheap test
   in this repo that would prove it, for example a contact sheet or a
   `cut-compare.py` run. Drop what the plan already tried or decided
   against (`plan/decisions.md`, `plan/inbox.md`, the wiki).
5. **Rank and keep five at most.** Rank by the gain for the cost. A
   surprise idea from outside the field is welcome if its test is cheap.
6. **Write the shortlist.** Add one line for each candidate to
   `plan/inbox.md`: `- Scout YYYY-MM-DD: <technique, or own idea> for
   <problem> (<source URL>, <date>). Test: <cheap test>. [unverified]`.
   If a technique needs explaining, write a wiki article with
   `~/dev/hub/.claude/skills/write-article/SKILL.md`.
7. Follow "End" in `/cycle`. In the summary, give the ranked table: the
   problem, the candidate, the gain, the cost and the test.

## Rules

- Your training data is months old. A candidate from the field needs a
  source that you read in this session, with its date. Never present one
  from memory as current.
- A candidate with a non-commercial or no-changes license is out (D1). A
  model that makes or fills in pixels is out (D6). A tool over about
  1.5 GB of RAM does not fit the laptop.
- Your own ideas are welcome: a new combination of methods, or a trick
  that fits our sizes and limits. Mark such a candidate "own idea". Say
  the reasoning behind it, and name what you read that is close to it. An
  own idea always goes to lab mode first.
- A candidate is a proposal. It goes into the plan only when `/birdseye`
  makes a row for its test.
