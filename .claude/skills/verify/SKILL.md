---
name: verify
description: Use to check claims marked [unverified] in the plan, the docs and the code against primary sources (official docs, the tool's own repo, the licence page of a picture or a model). Records the version of each source. Never marks a claim true from memory.
---

# Verify: check the facts

A claim that nobody checked has `[unverified]` after it (CLAUDE.md, "The
most important rules"). This skill clears those marks, or proves them
wrong. A model that checks facts from its own memory does not verify. You
need web access (WebFetch or WebSearch), or docs that Mikey saved. This is
a copy of the Broken Friends skill, with the paths of this repo.

## Steps

1. List the open claims: `grep -rn "\[unverified" plan src tools
   CLAUDE.md README.md`. Take them in order of the work that waits on
   them. Stop after about 15, so the session stays small. If Mikey names a
   file or a claim, do that first.
2. For each claim, find a **primary source**. Use the official docs, the
   docs or repository of the crate or the model, a release note, or the
   licence page of the picture. Use a forum post only when nothing better
   exists, and say so. A wiki article is not a primary source. Follow its
   link to the source.
3. Note the **version** that the source applies to (the crate version, the
   model version, the date of the page). The pinned versions are in
   `Cargo.toml` and the Python requirements in `tools/`.
4. Write the result in the doc, next to the claim.
   - True: replace `[unverified]` with `[checked: <source title and URL>,
     <name and version>, YYYY-MM-DD]`.
   - False: rewrite the sentence to what is true, add `(corrected)`, and
     write the consequence in **Weak spots**. If the fix needs a design
     change, do not make it. Add a row to the Build table.
   - Unclear: keep `[unverified]`, and add what you found and the next
     step.
5. Never mark a claim true from memory. If you find no source, the claim
   stays `[unverified]`.
6. A claim about licences is never "probably fine". If the licence page
   does not allow changes and commercial use, the picture or the model is
   out (D1, D5).
7. A claim about RAM or speed needs a measurement on Mikey's laptop. No
   document proves it. Leave the mark, and add a row for a Build session.

Follow `/finish` for the commit. Write the summary in the plain style
(`/plain-style`), and end with **Weak spots**.
