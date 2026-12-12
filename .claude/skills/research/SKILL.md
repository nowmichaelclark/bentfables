---
name: research
description: Use when Mikey starts a Research session. Researches a question before a new row, or a new place for the lookbook, and writes what we know in the Workshop Wiki. With lab, tests one idea with a prototype and a measurement. With scout, looks for new techniques, models and tools that could beat what Bent Fables does now. Changes no app code on main.
argument-hint: "[a question, scout [area], or lab [idea]]"
disable-model-invocation: true
model: claude-sonnet-5-5
effort: medium
---

# Research: the wiki and the next row

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session).
The Research session writes what we know in the Workshop Wiki and
researches before a new row. It does the rows of the "Research" table in
`plan/QUEUE.md`, if there is one, or the question that Mikey gives. It
changes no app code on `main`, so it can run in the cloud. This is the
Bent Fables copy of the `research` skill of Broken Friends and Ballad
Falls.

## Scout mode

If Mikey starts the session with `scout` (`/research scout`, or
`/research scout <area>`), follow `.claude/skills/research/scout.md`
instead of the steps below. Read "Find what is new" first.

## Lab mode

If Mikey starts the session with `lab` (`/research lab`, with or without an
idea), follow `.claude/skills/research/lab.md` instead of the steps below.
A row or a line whose name starts with "Lab:" or "Scout:" uses that mode.

## Steps

1. If the hub (the wiki's repo) is not at `~/dev/hub` (for example, in
   the cloud), clone it: `gh repo clone nowmichaelclark/hub ~/dev/hub`.
   Read the hub's `CLAUDE.md`. Then read
   `~/dev/hub/.claude/skills/write-article/SKILL.md`, and use it for step 3.
2. Use subagents to read external sources. Each one sends back a short
   summary: the method, the cost, the license and the source URL. The
   cost is the RAM, the time and the download size.
3. Write the article in `~/dev/hub/wiki/Bent Fables/`. Never invent a
   source. Link to background articles. Do not repeat them.
4. For a new place, follow `lookbook/README.md`, "A new place". The
   research goes in the wiki. The lookbook page in this repo stays short
   and links to it.
5. In this repo, keep only the result that a row needs, with a link to
   the article.
6. Follow the wiki's `finish` skill
   (`~/dev/hub/.claude/skills/finish/SKILL.md`). Then follow `/finish` for
   this repo.

## Find what is new

Your training data stops months before today. Never trust memory for what
is current. Look at the sources themselves:

- **Releases and changes.** Use `gh` for the projects that we use: egui
  and eframe (`emilk/egui`), tiny-skia (`linebender/tiny-skia`), ort
  (`pykeio/ort`), ONNX Runtime (`microsoft/onnxruntime`), BiRefNet
  (`ZhengPeng7/BiRefNet`), and the other crates in `Cargo.toml`. Read the
  newest releases and the merged pull requests: `gh release list -R
  <repo>`, `gh pr list -R <repo> --state merged`.
- **If `gh` fails** (a cloud session often has no access to other repos),
  use the public REST API with `curl`. It allows about 60 calls an hour,
  so keep them few: `https://api.github.com/repos/<owner>/<repo>/releases?per_page=5`.
  Crates: `curl -A research https://crates.io/api/v1/crates/<name>`.
- **The makers' own posts.** Read the release notes and the model cards.
  For a method, read the newest papers and the posts of the people who
  make it.
- **Fresh search.** Use extended web search with the year and the month in
  the query, and look at the date of each result.

Write the date of each new fact. A fact from a preprint, a pull request or
a blog post is new, not settled. Mark it `[unverified]` until a test in
this repo shows it. A new method goes into the plan only with a row that
tests it.

## Rules

- **Licenses first.** For a model, a font, a crate or a picture, find its
  license page and read it. A non-commercial (NC) or no-changes (ND)
  license is out (D1, D5). Ask Mikey before CC BY-SA. A model that makes
  or fills in pixels is out (D6).
- **The laptop.** A tool that needs more than about 1.5 GB of RAM does not
  fit (`CLAUDE.md`). Write the RAM and the download size of each candidate.
- The wiki has its own writing rules. The plain style of this repo
  (`/plain-style`) is for this repo only.
- Mark a statement about a tool, a model, a license or speed that nobody
  checked with `[unverified]`. `/verify` checks such marks later.
- A new idea goes in `plan/inbox.md`, one line.
- If research shows that a row or `plan/tech.md` is wrong, do not change
  the plan. Write it in **Weak spots** for `/birdseye`.

## End

Follow "End" in `/cycle`. Name the new articles in the commit message.
