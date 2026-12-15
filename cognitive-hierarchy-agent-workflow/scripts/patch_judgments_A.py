#!/usr/bin/env python3
"""Revise the judgments after the second claims review.
usage: python3 -I patch_judgments_A.py <judgments-before-reviewer-A.md> <judgments.md>
Every replacement must match exactly once, otherwise nothing is written."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
n = 0
def rep(old, new):
    global s, n
    assert s.count(old) == 1, ('not unique or missing', old[:80], s.count(old))
    s = s.replace(old, new); n += 1

rep("""change it. This is the version after a separate agent's challenge (`challenge.md`). The
answers to the challenge are at the end.""",
"""change it. This is the version after a separate agent's challenge (`challenge.md`) and after
the second claims review (`3-knowledge/verifier-A.md`), which arrived later. The answers to
both are at the end. The version before the second review is kept as
`judgments-before-reviewer-A.md`.""")

rep("""- Pin: the person's words (direction, then frame and criteria, then decision) travel word
  for word and sit outside anything that gets summarised (K3, K5).""",
"""- Pin: the person's binding words (direction, then frame and criteria, then decision) are
  kept short, travel word for word and sit outside anything that gets summarised (K3, K5).
  Longer background is kept by pointer: the word-for-word result is for one short rule, and
  one vendor warns that long instruction files are followed less (K3 limits).""")
rep("""- Gate: a reduction is checked against its source before it is entered as checked, and the
  check can send work back (K4).""",
"""- Gate: a reduction is checked against its source before it is entered as checked, and the
  check can send work back (K4). The earliest gate matters most: in the one study the check
  at the first hand-off, in code and against the source, did nearly all of the work. So the
  data gate does more than check that a source and a date are present: code confirms that
  each item's words and figures are in its stored source. That catches a miscopied or
  invented figure. It cannot catch a source that is itself wrong; only a second, independent
  finding at the knowledge level can.""")

rep("""small step tested, and a restart when it goes off course (K5). The checks must run late in
the run as well as early, because in one study the gap that mattered opened late.
Sure: weak to moderate. The fresh start rests on one measured study in a different setting
plus practice, and one company argues for a single thread that keeps everything (K10).""",
"""small step tested, and a restart when it goes off course (K5). The restart is from the brief
and the last tested step, not from the run's own notes: errors written to notes are reused
(K4), and no stored source tests what to restart from, so this part is an inference. The
checks must run late in the run as well as early, because in one study the gap that
mattered opened late.
Sure: weak to moderate. The fresh start rests on one measured study in a different setting,
one ablation in a simulated task (emptying the window removed the drift trend) and practice,
and one company argues for a single thread that keeps everything (K10).""")

rep("""(direction; frame and criteria; decision and task brief) and goes word for word into every
later window, at the top, in one place (K1, K3, K5). Only the current version is pinned:""",
"""(direction; frame and criteria; decision and task brief) and goes word for word into every
later window, in one place, outside anything that gets summarised (K1, K3, K5). It is kept
short (K3 limits). Where in a window it sits is settled only in part by the sources: rules
held in the system position or pinned outside the summary were kept, and the one placement
result is for a copy of the task at the end of a long context. So a fresh, short window
carries the pin as given, and a long run rereads it, which puts it last. Only the current
version is pinned:""")

rep("""The record is three stores outside every window: the pinned brief (word for word, current
version only), the raw log (added to, never edited, paths as well as results) and the
checked entries (typed, entered only through a gate).""",
"""The record is three stores outside every window: the pinned brief (word for word, current
version only), the raw log (added to, never edited, paths as well as results) and the
checked entries (typed, entered only through a gate). Work that has not passed a gate
(tasks, options, findings, test results, notes) lives in the raw log; only a gate moves
something into the checked entries. Each store has one way in: the person, appending, or a
gate. That is the owner-or-append-only rule a shared record needs, since the one stored
example of a shared table was damaged by agents overwriting each other (K10).""")

rep("""  in (K9, K11). Chance alone gives look-alikes and adds breadth only at volume. For Collect
  this is an extension: the studies are about generating ideas, not about finding sources.""",
"""  in (K9, K11). Chance alone gives less variety than a pool of people; more samples add
  breadth too, at volume. Working apart is a default that buys variety and guards against
  conformity; in one vendor's comparison agents who shared found more, and the two set-ups
  found different things (K11 limit). For Collect this is an extension: the studies are about
  generating ideas, not about finding sources.""")
rep("""  the spread is reported; repeats cost money and on easy calls add little (K8). The checker
  sees the item and its sources, not the author's reasoning. Where possible the check is
  against evidence, by code or by test (K9). Designed variety is for producing, not for
  deciding: roles lowered accuracy in one study (K9 limit).
- Agreement is a warning light, not proof; close calls and dissent are flagged for the
  person (K8, K11).""",
"""  the spread is reported; repeats cost money and on easy calls add little, and acting on
  disagreement sends many items back (K8). Where possible the check is against evidence, by
  code or by test; otherwise by a different, equally capable model (K9). Giving the checker
  only the item and its sources, not the author's reasoning, is a cheap precaution: it showed
  no significant gain in the one study. Designed variety is for producing, not for deciding:
  roles lowered accuracy in one study (K9 limit).
- Agreement is a weak warning light, not proof; close calls and dissent are flagged for the
  person (K8, K11).""")
rep("""- Between runs: every entry carries its date and model; a check set with answers a person
  has confirmed is re-run when the model, a prompt or the harness changes. It has to be
  large enough and re-validated for each model generation (K6).""",
"""- Between runs: every entry carries its date and model; a check set with answers a person
  has confirmed is re-run on a schedule, and also when the model, a prompt or the harness is
  known to change, because a silent change gives no signal. It has to be large enough,
  scored item by item, and re-validated for each model generation (K6).""")

rep("""Agents tend to answer or act when they should ask (K13). So every task names what to hand
back when it cannot be done as asked: an open question, a gap, or the assumptions it made.
Questions about facts go back to collection; questions about intent go to the person. Loops""",
"""Agents tend to answer or act when they should ask (K13). So every task names what to hand
back when it cannot be done as asked: an open question, a gap, or the assumptions it made.
Questions about facts go back to collection; questions about intent go to the person. The
written gap goes where the loop of loop 1 lands: "ask again" lands on Collect and "test
again" on Build and test, so the gap is the task those agents are given. Loops""")

rep("""The eleven open points in the claims file. The four that matter most for the diagram:
no source tests a workflow of this shape; the gate result is one study; the fresh start is
one study in a different setting; a second model is only partly independent.""",
"""The sixteen open points in the claims file. The ones that matter most for the diagram:
no source tests a workflow of this shape; the gate result, and that the first gate matters
most, is one study; the fresh start is thinly supported; what to restart a drifted run from
is untested; word-for-word pinning is measured for one short rule; a second model is only
partly independent.""")

rep("""- the long-run rules for Execute and the check set between runs (J2, J5);""",
"""- the long-run rules for Execute and the check set between runs, on a schedule (J2, J5);
- for each guard, when a failure still gets through (criterion 2, second half);""")

rep("""Reviewer A's report on the claims had not arrived when this was written; see the note at the
end of the claims file.""",
"""---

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
content was updated before the reader test. Their arrangement did not change.""")
open(dst, 'w', encoding='utf-8').write(s)
print('judgments: replacements applied', n)
