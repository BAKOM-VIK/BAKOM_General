# Loop 2 understanding: how context management maps onto the workflow

Status: these are judgments, not findings. They are stated by the assistant standing in for
the person, because the person asked for the full loop without stops. Each one names the
claims it rests on (K1 to K13 in `3-knowledge/claims.md`), how sure it is, and what would
change it. This is the version after a separate agent's challenge (`challenge.md`) and after
the second claims review (`3-knowledge/verifier-A.md`), which arrived later. The answers to
both are at the end. The version before the second review is kept as
`judgments-before-reviewer-A.md`.

## J1. The hierarchy is already a context scheme, and three guards make it safer.
Each move up a level is a reduction: data, then organised data, then analysed claims, then a
judgment. A step works on the accepted output of the level below and can reach further down
by reference when its task needs it (a checker must). That keeps rival and outdated versions
out of a window; it does not by itself guarantee that nothing needed was removed (K1).
A reduction is where things get lost (K3) and where an error gets harder to see (K4). Guards:
- Pin: the person's binding words (direction, then frame and criteria, then decision) are
  kept short, travel word for word and sit outside anything that gets summarised (K3, K5).
  Longer background is kept by pointer: the word-for-word result is for one short rule, and
  one vendor warns that long instruction files are followed less (K3 limits).
- Keep the way back: raw data stays untouched and every item points to its sources, so a
  reduction can be re-checked or redone (K2, K4). Tracing shows where to look; repair has to
  go wider than the items built directly on a bad one (K4 limit).
- Gate: a reduction is checked against its source before it is entered as checked, and the
  check can send work back (K4). The earliest gate matters most: in the one study the check
  at the first hand-off, in code and against the source, did nearly all of the work. So the
  data gate does more than check that a source and a date are present: code confirms that
  each item's words and figures are in its stored source. That catches a miscopied or
  invented figure. It cannot catch a source that is itself wrong; only a second, independent
  finding at the knowledge level can.
The workflow also moves down: from a person's judgment to agents' tasks. There the risk is
that intent is lost or bent on the way down (K3, K5). The guard is the pin, and a task form
that states purpose, end state and limits in one place.
Sure: moderately for pin (one measured study by a single author, plus practice) and for the
way back; weak to moderate for the gate (one study that did not separate where the check
sits from its power to correct).
Would change it: a test of process-managed reduction against handing agents everything.
None of the stored sources tests that. One study found that two large models did better
reading everything than managing their own context, which is a warning but a different case.

## J2. In this design a window lasts one step, and nothing is carried in an agent's memory.
What must outlive a step is written to the record. The next step starts fresh from the
pinned brief plus references into the record (K2, K5). A loop back is a fresh start with the
gap written down (K5). What an earlier step saw is not lost: its path stays in the raw log
and can be pulled by reference (K2, K7).
A fresh window is also a hand-off, and hand-offs are where errors enter (K10). The answer
is narrower than "fresh is better": of the twelve hand-offs in the workflow, nine pass
between a person, code and an agent, which cannot share a window anyway. The layer's real
subject is therefore what crosses a hand-off, not whether to have one. Where one agent step
follows another on the same piece of work (generate, then build one option), keeping one
owner is the better default (J6).
Execute is one long run. It is managed, not avoided: notes on file, the brief reread, every
small step tested, and a restart when it goes off course (K5). The restart is from the brief
and the last tested step, not from the run's own notes: errors written to notes are reused
(K4), and no stored source tests what to restart from, so this part is an inference. The
checks must run late in the run as well as early, because in one study the gap that
mattered opened late.
Sure: weak to moderate. The fresh start rests on one measured study in a different setting,
one ablation in a simulated task (emptying the window removed the drift trend) and practice,
and one company argues for a single thread that keeps everything (K10).
Would change it: evidence that hand-offs by record lose decisions that matter for work of
this shape.

## J3. The three points of the diamonds are also the three pins.
Loop 1 said direction comes from the three points where a person judges. Loop 2 adds that
these same texts help hold direction: the pinned brief gains a part at each point
(direction; frame and criteria; decision and task brief) and goes word for word into every
later window, in one place, outside anything that gets summarised (K1, K3, K5). It is kept
short (K3 limits). Where in a window it sits is settled only in part by the sources: rules
held in the system position or pinned outside the summary were kept, and the one placement
result is for a copy of the task at the end of a long context. So a fresh, short window
carries the pin as given, and a long run rereads it, which puts it last. Only the current
version is pinned:
after a reframe the new frame replaces the old one, which is marked as replaced in the
record. Only the person changes a pin (K3 limit).
This is a design choice that the structure of loop 1 makes natural, not a finding.
Restating lowers drift; it does not remove it (K5).
Sure: moderately.
Would change it: evidence that a long pinned text is itself ignored or crowds out the task.

## J4. Gates are the only way into the checked entries, and the record has three parts.
Loop 1's gates checked an output against its level's rule. In the layer a gate also decides
what is entered as checked. It compares against the source, can send work back, and stamps
the entry with level, sources, date, model, who checked it, and status (K4, K6, K12).
"Checked" is a status, not proof (K8). An entry can later be marked replaced or withdrawn,
and what was built on a withdrawn entry is rechecked (K4, K6).
Who runs a gate matters more than how many gates there are (K9). The gates differ in kind:
the two lower ones (data, information) can be run by fixed code, the knowledge gate by a
separate agent with a different window and where possible a different model, the top one by
the person. One round of review, then the person: a second round added false alarms in the
one study that measured it (K9 limit).
The record is three stores outside every window: the pinned brief (word for word, current
version only), the raw log (added to, never edited, paths as well as results) and the
checked entries (typed, entered only through a gate). Work that has not passed a gate
(tasks, options, findings, test results, notes) lives in the raw log; only a gate moves
something into the checked entries. Each store has one way in: the person, appending, or a
gate. That is the owner-or-append-only rule a shared record needs, since the one stored
example of a shared table was damaged by agents overwriting each other (K10).
Sure: weak to moderate for the gate; moderately for the record.

## J5. Chance variation: design variety in, repeat the close calls, never trust one run.
- Diverging halves (Discover, Develop): variety has to be designed. Different briefs,
  sources and where possible models; agents do not see each other's output before they hand
  in (K9, K11). Chance alone gives less variety than a pool of people; more samples add
  breadth too, at volume. Working apart is a default that buys variety and guards against
  conformity; in one vendor's comparison agents who shared found more, and the two set-ups
  found different things (K11 limit). For Collect this is an extension: the studies are about
  generating ideas, not about finding sources.
- Converging halves (Define, Deliver): fixed code gives the same answer every time (K7); code
  written by an agent during the run is itself a draw. A judgment by an agent is repeated
  with the wording or the model varied where the call is close or the stakes are high, and
  the spread is reported; repeats cost money and on easy calls add little, and acting on
  disagreement sends many items back (K8). Where possible the check is against evidence, by
  code or by test; otherwise by a different, equally capable model (K9). Giving the checker
  only the item and its sources, not the author's reasoning, is a cheap precaution: it showed
  no significant gain in the one study. Designed variety is for producing, not for deciding:
  roles lowered accuracy in one study (K9 limit).
- Agreement is a weak warning light, not proof; close calls and dissent are flagged for the
  person (K8, K11).
- Execute: one run is one draw; a restart is a new draw (K5, K7).
- Between runs: every entry carries its date and model; a check set with answers a person
  has confirmed is re-run on a schedule, and also when the model, a prompt or the harness is
  known to change, because a silent change gives no signal. It has to be large enough,
  scored item by item, and re-validated for each model generation (K6).
Sure: fairly on the principles; moderately on the check set; mixed on how much a second
model adds (K9 limits).

## J6. Split only what is independent, and guard the merge.
Collectors, generators and evaluators each get their own window, because their pieces do not
depend on each other and because separation is what gives variety and an honest check
(K9, K10, K11). A builder owns one option from start to finish. Execution is one thread per
piece of work. Where separate outputs are merged (findings into claims, evaluations into a
ranking) the merge is a guarded step: it must carry contradictions and minority findings
forward, and it drops near-duplicates (K1, K11). Whether splitting pays depends on the model,
so it is re-tested when the model changes (K2).
Sure: weak to moderate; the two companies who report on this disagree on the default.

## J7. Every task may hand back a question.
Agents tend to answer or act when they should ask (K13). So every task names what to hand
back when it cannot be done as asked: an open question, a gap, or the assumptions it made.
Questions about facts go back to collection; questions about intent go to the person. The
written gap goes where the loop of loop 1 lands: "ask again" lands on Collect and "test
again" on Build and test, so the gap is the task those agents are given. Loops
are limited by the budget in the brief; when it runs out, the open point goes to the person.
That is what feeds the loops of loop 1. They are the designed outlet, not a failure path.
Sure: moderately that the need is real. The permission is a line in a brief; whether agents
use it is untested, and the measured gain is small.

## J8. The person has a window too.
What reaches the person at each point, and at Assess, is the accepted output of the level
below with its open points: close calls, spread and dissent, in order of how much they could
change the judgment, not one smoothed answer and not everything (K8, K11).
Sure: this is my inference, resting on a design step in K11. No stored source studies what
the person should be shown.

## J9. The same element can guard against more than one thing.
A restart in Execute is a guard against drift and a new draw. A gate run by code guards
against error and against chance. The three themes the person named overlap, and the layer
should let one element carry more than one label rather than force them apart.
Sure: this follows from J2, J4 and J5.

## What happened to the starting frame
1. "The hierarchy is already a context scheme: each level up carries fewer tokens with more
   meaning." Holds with the guards of J1, and corrected: the aim is no rival or outdated
   versions in the window, not fewer tokens.
2. "Variation is useful in the diverging phases and harmful in the converging ones."
   Replaced. Chance variation is too weak and too unstructured to give breadth, so variety
   must be designed. In converging steps variation is also a signal: the spread between
   repeats is a warning light, while agreement proves nothing.
3. "The brief and the frame are the anchors a drifting run is pulled back to." Holds and is
   extended: three pins, carried word for word, current version only; and "pulled back"
   means starting fresh from them, rereading them in a long run, and gating outputs.

## What stays open
The sixteen open points in the claims file. The ones that matter most for the diagram:
no source tests a workflow of this shape; the gate result, and that the first gate matters
most, is one study; the fresh start is thinly supported; what to restart a drifted run from
is untested; word-for-word pinning is measured for one short rule; a second model is only
partly independent.

---

# Frame for the second diamond (the person's gate, filled by the assistant)

Problem frame: show on the loop 1 diagram, for every step, what its window holds, what it
hands on, and what guards it against drift and against chance variation; and show across
steps where a failure would be caught. Do this without redrawing loop 1 and without making
the layer look more certain than its evidence.

Criteria:
1. Pointing test. A reader can point at any step and say what its window holds, what it
   hands on and what guards it, with few jumps of the eye.
2. Trace test. A reader can follow one failure (a wrong figure collected early; a long run
   that goes off course; a model update between two runs) to the place where it is caught,
   or see that it may get through.
3. Every element of the layer traces to a claim, and the diagram shows how strong the
   support is. Weak and inferred parts are marked.
4. The three themes the person named (context management, drift, chance variation) are
   visible, and an element may belong to more than one.
Constraints: loop 1 stays intact and readable; one image, readable at the size of loop 1;
one extra colour.

The layer must carry:
- the window of each step, and that every window starts fresh (J1, J2, J6);
- the three pins, current version only (J3);
- the three stores of the record, and how each level's output travels: pinned, by reference
  as typed entries, or kept in the raw log (J1, J4);
- gates as the way into the checked entries, and who runs each gate (J4);
- designed variety when diverging; repeats and an independent check when converging (J5);
- the long-run rules for Execute and the check set between runs, on a schedule (J2, J5);
- for each guard, when a failure still gets through (criterion 2, second half);
- the right to hand back a question, and loops as fresh starts within a budget (J2, J7);
- what the person is shown (J8);
- how sure each of these is.

---

# The challenge and the answers

The challenger (a different model, fresh window, given only the judgments, the claims and a
text description of the workflow) raised these points. Full text in `challenge.md`.

1. J2 against J6: a fresh window at every step multiplies hand-offs, and hand-offs are where
   errors enter. Accepted in part. Confidence lowered to weak to moderate, and the judgment
   reworded as this design's rule rather than a finding. The answer added to J2: nine of the
   twelve hand-offs cross between person, code and agent, so the choice the layer really
   makes is what crosses a hand-off. The diagram must mark the fresh start as thinly supported.
2. J1 said "safe"; pin confidence too high; the way back cited the wrong claim; a limit on
   repair by tracing was ignored; downward moves were missing; one study was read too kindly.
   All accepted. J1 reworded.
3. J3 against J1: a growing pin with no rule for replacing an old version; nothing on where
   the pin sits; nothing on who may change it. Accepted. J3 now says current version only,
   at the top, changed only by the person.
4. J4 against J5: "verified" overclaims; who runs the gate was not said; no limit on loops;
   "only way into the record" was wrong for the raw log. Accepted. The store is now "checked
   entries", the gates are named by who runs them, one round of review then the person, and
   loops are limited by the budget (J7).
5. Left out: the size of the check set, keeping the path, stale entries, withdrawing a wrong
   entry, the cost of repeats, close calls, code written during the run, the merge as a
   guarded step, routing of questions, the person's limited window. Accepted and added to
   J4 to J8.
6. Frame: add "show strength honestly" and a trace test; do not force the three themes
   apart; make "loop 1 intact" a constraint, not a weight. Accepted. J9 added.
Not taken up: showing cost figures on the diagram (the sources give cost for two cases
only), and a failure mode on every step (the trace test covers the need with less ink).

---

# The second claims review, the third proposal, and what they changed here

Reviewer A's report on the claims arrived after the challenge had been answered and after
three prototypes of the layer had been built. Its corrections were checked against the
stored sources and applied to the claims file first; the judgments above were then revised
before any reader tested a prototype. What changed in the judgments:

1. J1 and J3, the pin: kept short; "at the top" replaced by what the sources support
   (outside anything summarised; reread in a long run).
2. J1 and J4, the gates: the earliest gate matters most, so the data gate compares each item
   with its stored source, in code. A wrong source is a different failure from a miscopied
   figure, and only the knowledge level can catch it.
3. J2, Execute: a restart is from the brief and the last tested step, not from the run's own
   notes. Marked as inference.
4. J5, between runs: the check set runs on a schedule as well as on known change.
5. J5, converging: the order of levers is now evidence by code or test, then a different
   capable model; the separate window for the checker is a cheap precaution.
6. J5, diverging: working apart is a default, not a finding.
7. The frame gained one item: for each guard, say when a failure still gets through.

The third independent design proposal (`5-options/proposal-3-filmstrip.md`) arrived at the
same time and pointed at two things the layer had left open or had wrong:
8. J4: where work that passes no gate is kept (tasks, options). Now stated: in the raw log.
9. J7: the written gap was placed in Plan the search, while the loop of loop 1 lands on
   Collect. Now stated: the gap goes where the loop lands.

Consequence for the build: the three prototypes were built on the earlier wording, so their
content was updated before the reader test. Their arrangement did not change.
