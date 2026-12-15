# Loop 3 search plan (method statement)

Status: draft 2. Draft 1 was checked by a separate agent (a different model from the lead agent and from the challenger of the brief) BEFORE any search ran. It failed three of nine floor items. What the check changed is listed at the end.

## How this plan was made (the method, stated before the work)
1. Each question of the direction brief (Q1 to Q6) is turned into one or more collection tasks. Q3 is split in three because it spans five steps. The evaluation part of Q1 is covered by task Q3c (searches 1 to 3); the variety-of-options part by task Q3b (searches 5 and 6).
2. The stores of loops 1 and 2 were searched by code first, so nothing already held is collected again. Held and relevant: the full text of ADP 6-0 (2026); loop 2 papers on self-evolving agents and memory (arxiv:2510.04860, 2608.00017, 2609.08832, 2505.16067, 2603.11768) and on model judges (arxiv:2609.33044, 2603.04417, 2609.22512, 2606.13685, 2604.07650).
3. Every task names: the question; a statement in two parts to rate finds against; what a useful hit looks like; what counts as evidence against, point by point; the opening searches word for word; the limits; the path of the sheet.
4. Collection is done by collector agents, one task each, each in its own window, not shown the others' finds. They run the opening searches first (wide), then may add searches of their own (narrow).
5. Pilot before the work spreads: one collector (Q2) runs first. Its calls and its sheet go through the code gate (point 7). The task format is corrected if needed. Only then do the other seven start.
6. The raw results are stored by code from the tool results, not from the collectors' retelling. The collectors' sheets are leads.
7. Code gate on every collector, before its sheet is used: every opening search appears word for word in the call log, with the set parameters; every call carries the fixed objective text and nothing private; the limits and the credit cap are kept; every call is on the sheet and the reverse; every quote and every number on the sheet is found in the stored text of that source; the useful-hit count of each search is computed from the stored results.
8. The lead agent measures the loop 1 and loop 2 pictures by code (words, text blocks, kinds of mark, lines, colours, ink share). This is a collection task without Firecrawl.

## The floor for a search plan (provisional, second version)
This floor is the lead agent's own attempt, extended by the checker. Loop 3 researches what such a floor should be, so it is used here as a provisional check and compared with the researched one afterwards.
- F1. Every question of the brief, and every part of it, is covered by at least two searches with different wording.
- F2. Every part of every statement has at least one search worded neutrally and at least one that looks for evidence against.
- F3. Every question draws on two independent kinds of source where they exist (studies; doctrine or method guidance; reports of practice).
- F4. Every task says what a useful hit looks like and how finds are rated: `for`, `against`, `mixed`, `prescribes`, `n/a`, each defined.
- F5. The budget, a credit ceiling and the stop rule are fixed before the first search. The stop rule for a second round is tied to what the decisions need.
- F6. What is not searched is declared, with the reason.
- F7. Date limits are stated, with the cases where older sources are allowed.
- F8. The rule for what is kept is fixed before the results are seen.
- F9. Every search and every read that was run is reported, including the ones that found nothing useful; the tool, the parameters and the time of each call are logged by code.
- F10. Every search is mapped to a decision of the brief.
- F11. A pilot runs before the work spreads out.
- F12. Whether the collectors followed the plan is checked by code, not taken from their reports.

## Date rule
- Studies of LLM agents: the opening searches start at 2024-01-01 or 2024-06-01 (2025-01-01 for research agents). The brief prefers 2025 and 2026. The lower bound is earlier so that the first study of a finding is caught. A find from before 2025 is used only if it is the origin of a finding or nothing newer exists.
- Doctrine, method literature and studies of people: no date limit.
- Web searches: no date filter. The year of the page goes on the sheet.

## Rule for what is kept (fixed before the results)
- Kept as evidence: a source that reports its own measurement (`study`), or is the origin of a doctrine or method (`origin`). A full copy of an origin document hosted by someone else is `origin-copy`, with edition and year. Marked `secondary`: a source that retells another. Marked `practice`: an engineering report by a team that builds or runs agents; it counts as a second kind of source and never as the only support of a claim.
- A doctrine or method document shows what a field prescribes. It does not show that the prescription works.
- A claim needs two independent sources. Two papers by the same group on the same data count as one. A collector's sheet is never a source.
- Preprints are kept and marked as preprints.

## Map: searches to decisions
Labels: N neutral wording, A looks for evidence against, F looks for evidence for, K looks for one known document.
| Decision of the brief | Task and searches | What the decision needs at the least |
|---|---|---|
| A. Written procedure at all? | Q1: 1 N, 2 N, 3 N, 4 N, 5 A, 6 N. Also Q3c: 1 N, 3 A. Q3b: 5 N. | Two independent studies with and without a procedure on quality; one on spread (else marked thin). |
| B. How is a skipped part noticed? | Q2: 1 N, 2 N, 3 F, 4 A, 5 N and A, 6 N, 7 N. | Two measurements of skipping by agents; two sources on ways of detecting it. |
| C. The least each procedure requires | Q3a: 1 K, 2 N, 3 A, 4 N, 5 N, 6 N, 7 N, 8 N. Q3b: 1 N, 2 A, 3 N, 4 N, 5 N, 6 N. Q3c: 1 N, 2 N, 3 A, 4 A, 5 N, 6 N, 7 N. | Per step in scope: one origin document or faithful account, and one study on whether the element matters. |
| D. Where the procedure comes from | Q4: 1 N, 2 N, 3 N, 4 N, 5 A, 6 A, 7 N. | Two studies of self-made against curated; one of adapted against fixed. |
| E. What changes a procedure | Q5: 1 N, 2 N, 3 N, 4 N, 5 A, 6 N. | Two sources on the effect of reviews; two on how self-revision fails. |
| F. A simpler diagram | Q6: 1 K, 2 K, 3 N, 4 N, 5 N, 6 N, 7 N, 8 A, 9 N. | Two sources on what makes reading hard; two on splitting into levels, for and against; one on how reading is measured. |

## Budget and stop rule
- Per collector: the limits in its task file. Sum of the limits: 52 paper-index searches (43 of them opening searches), 21 web searches (13 opening), 25 page reads, 24 full-text paper reads.
- Credit ceiling for the loop: 66, counted as 2 per web search, 1 per HTML page read, 5 per PDF read (PDFs are read with at most 5 pages, at most one per collector). Expected use: about 50. The earlier loops used about 55 and about 20.
- Unknown: the server describes paper-index calls as billed per request, but no result in loops 1 and 2 reported an amount. The number of such calls is reported at the end.
- A collector's own searches stop when two in a row add no new useful hit. The opening searches are always run in full.
- A second round is run only for a decision whose "needs at the least" in the map is not met. It is planned and checked like this one.

## Declared gaps (not searched, and why)
- Execute and Assess: the person set them aside for their own process.
- How pleasant or comfortable a diagram is for people, beyond comprehension: out of reach for the test in this loop.
- Paywalled originals (for example journal versions of the notation and process-modelling papers): only openly readable copies are read. A page that refuses automated reading is noted and left alone; no archive, cache or mirror is used to get around it.
- Classified or restricted doctrine: not sought. Only publicly released doctrine.
- Product and marketing pages: not evidence.
- Known weak spot: visual clutter measures were built on photographs and maps; their transfer to diagrams is unproven and is marked so.

## Tasks
One file per collector in `1-data/tasks/`, plus the common rules in `1-data/tasks/common.md`: Q1, Q2, Q3a, Q3b, Q3c, Q4, Q5, Q6.

## What the check changed (draft 1 → draft 2)
The checker counted the searches itself and failed F1, F2 and F7.
1. Counter-searches added where a question had none on the agent side (Q2 search 4, Q3a search 3).
2. Q1 no longer rests on one against-worded search for option generation: a neutral search on structured against free idea generation was added, and the plan says which other tasks cover Q1's evaluation part.
3. The stop rule could have ended a run before the opening searches were done. It now applies to a collector's own searches only.
4. A code gate was added: whether the collectors ran the opening searches word for word, kept the limits, listed every call and quoted correctly is checked by code. Draft 1 trusted the sheets.
5. Each statement was split into two parts with a rating per part, the ratings were defined, and doctrine documents can no longer be rated `for`. In draft 1 the statements were compound, so almost any find would have counted as support.
6. Q4 got a search for the middle candidate (a template adapted per task), which draft 1 did not test, and its web search no longer asks for vendor documentation.
7. Q6 got searches on line crossings and colour, on how comprehension is measured, and the note that clutter measures are unproven for diagrams.
8. A date rule was written down. Draft 1 had dates in the tasks and no rule.
9. A credit ceiling was set and PDF reads were capped at five pages, after a look at the logs of loops 1 and 2 showed no price for PDF reads.
10. A pilot was added: one collector first, then the rest.
11. Collectors must read at least one source against, and must say for each point of "evidence against" when nothing was found.
12. Uncovered parts were added: audits in human organisations (Q2), handbook guidance on search planning (Q3a), close calls (Q3c), piling up of rules in organisations (Q5).
13. A map from searches to decisions was added, with what each decision needs at the least, so the trigger for a second round is no longer vague.
Not taken over: the checker's proposal of one neutral, one for and one against search for every statement part. Neutral plus against is kept; a search worded for the statement adds little that a neutral one does not find. Several searches that name a known document are kept and marked K.

## Pilot result (Q2, run alone before the other seven)
- The storage by code worked on the collector's own transcript: 12 calls, 51 papers, 6 web hits, 3 full-text reads, 1 page.
- Gate: all 7 opening searches were run word for word with the set parameters; the limits and the credit cap were kept (3 of 6 by the plan's count); all 12 calls were on the sheet; all 14 finds pointed to stored sources; every quote was found word for word.
- The gate failed the sheet on 2 numbers. Both were number words in the source ("Ten hospitals", "Eighteen studies") written as digits on the sheet. Not an invention. The gate now accepts number words, and the common rules tell collectors to write numbers as the source does.
- Three corrections to the common rules before the other seven started: the two paper-index tools have no objective field (the rule said every call has one); a vendor's guide is `practice`, not `origin`; a source rated `mixed` counts as the strongest source against.
- Useful hits per opening search: 3, 1, 4, 3, 1, 1 of 8 for the paper index, 1 of 6 for the web. No search was noisy.
