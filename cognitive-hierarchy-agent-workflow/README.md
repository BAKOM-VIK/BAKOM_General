# Cognitive hierarchy and double diamond as an agent workflow

Three research loops on one question: what does a research and decision process for AI agents look
like if it follows the cognitive hierarchy of US Army doctrine (data, information, knowledge,
understanding; ADP 6-0, July 2026) and the two diamonds of the Design Council's double diamond?
Each loop went through the levels in order (the numbered folders) and ended in a picture.

| loop | question | picture in `deliverables/` | trail |
|---|---|---|---|
| 1 | Can the hierarchy and the double diamond carry an agent workflow? | `cognitive-hierarchy-double-diamond-agent-workflow.png` | `research/` |
| 2 | How is context managed along it: what each step sees, what crosses a hand-off, where drift and chance enter? | `cognitive-hierarchy-double-diamond-context-layer.png` | `research-2-context/` |
| 3 | Which steps need a written procedure, how is a skipped part noticed, and can the picture get simpler? | `cognitive-hierarchy-double-diamond-method-layer.png`, chosen by the person on 15 December 2026; not chosen, the same content in a second arrangement: `cognitive-hierarchy-double-diamond-method-layer-alternative-map-and-table.png` | `research-3-method/` |

The work was done on 14 December 2026 by an AI agent (Claude Code) with helper agents, directed by a
person.

## The method as a skill

The method of the loop 3 picture is packaged as a skill for Claude Code, in
`.claude/skills/cognitive-hierarchy-orchestrator/` at the top of this repository. The session that
loads it becomes the orchestrator between one person and the agents. It runs steps 1 to 11, from
Set direction to Decide, and ends with a hand-off. Execute and Assess are left to a separate skill.
Its `references/evidence.md` says which rule rests on which finding of these loops, and what was
tested on the skill itself.

## Limits to keep in mind

- The readers and evaluators in the tests were language models, not people.
- Most of the cited studies on agents are preprints from 2025 and 2026. Some were read as abstracts only.
- No source tests the method layer as a whole. It is assembled from findings on its parts.
- Each loop records its own limits in its test record and decision file.

## Where to start reading

- Loop 3: `research-3-method/7-decision/decision.md` (what was decided and why),
  `research-3-method/6-test/test-record.md` (what the test showed), `research-3-method/3-knowledge/claims.md`
  (claims with quotes and sources), `research-3-method/4-understanding/judgments.md`.
- Loop 2: `research-2-context/5-options/decision.md`, `research-2-context/6-test/test-record.md`,
  `research-2-context/3-knowledge/claims.md`.
- Loop 1: `research/3-knowledge/claims.md`, `research/4-understanding/judgments.md`.

## Folders

- `deliverables/`: the four pictures.
- `diagram/`: the pages the pictures are rendered from. `workflow.html` is loop 1, `workflow-v2.html`
  loop 2, `workflow-v3.html` the three loop 3 prototypes (`#g1`, `#g2`, `#g3`, rendered in `v3-out/`),
  `workflow-v4.html` the loop 3 result (`#final`, `#alt`). `v2-work/` and the files marked `draft1` and
  `check1` are earlier versions.
- `research/`, `research-2-context/`, `research-3-method/`: one folder per level, `0-direction`,
  `1-data`, `2-information`, `3-knowledge`, `4-understanding`, then `5-options`, `6-test`, `7-decision`.
- `scripts/`: the code that stored, checked, scored and rendered. Scripts take their paths as arguments.
- `eval-room/`: the comparison sheets handed to the two evaluators of loop 2.

## Rendering the pictures again

Needs Node with Playwright and Chromium, and the Inter font. From this folder:

```bash
node scripts/render_png.js diagram/workflow.html loop1.png 2
```

```bash
node scripts/render_png2.js diagram/workflow-v2.html#final loop2.png 2
```

```bash
node scripts/render_png2.js diagram/workflow-v4.html#final loop3.png 2
```

```bash
node scripts/render_png2.js diagram/workflow-v4.html#alt loop3-alt.png 2
```

On the machine the pictures were made on, these commands reproduce the four pictures pixel for pixel
(checked from this copy on 15 December 2026). Another browser version or a missing font will shift
the result.

## What is not in this copy

The repository is public. The working folder held copies of other people's texts, and they are not
republished here.

- 47 stored full texts of pages and publications (loop 1: 24, loop 2: 10, loop 3: 13).
- The passages returned by 33 full-text reads of papers (loop 2: 8, loop 3: 25).
- The abstracts and passages that came with the 475 paper index results, and the descriptions of the
  114 web search hits.
- 19 files of paragraph excerpts cut from the stored pages.

Each loop's `1-data/sources.md` lists these pages and papers with their addresses. The short quotes
the claims rest on are in the evidence tables and the claims files, each with its source.

Also left out: about 350 images that are copies, bands, crops or drafts of the pictures, made for the
test rooms (one full render per delivered or tested picture is kept), and five stored harness status
messages that hold no report text.

Three kinds of file were changed on the way in:

- The index files under `1-data/index/` keep every record without the fields that hold other people's
  text. Each record says under `left_out` how many characters were removed.
- The stored hand-backs of helper agents keep the report without the harness frame around it.
- `research-3-method/5-options/generators-record.md` names the model family each option generator was
  started with. The working copy gave a full version identifier, which was never checked against what
  served the run.

The rule and every exception are code: `scripts/make_repo_copy.py`.

Some records and scripts point to files that are not here, for example `1-data/pages/`. The checks
that compare quotes with the stored text cannot be run again from this copy alone.
