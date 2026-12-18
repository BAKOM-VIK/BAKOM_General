# Challenge to the loop 2 judgments (J1 to J8) and the frame

Read: `4-understanding/judgments.md`, `3-knowledge/claims.md`. Did not open the PNG; the workflow
description in the brief was enough. No web use.
Markers: **[file]** = stated in the files (quoted where it matters). **[inference]** = my own reasoning.

Housekeeping [file]: judgments.md says "A separate agent's challenge and the answers to it are at the
end" and claims.md says "Reviewer A: see below once received". Neither exists. The claims the judgments
rest on have had only one review.

---

## J1. Hierarchy as context scheme, safe with three guards

**Does it follow?** Partly. The headline goes further than the claims allow.
- "Safe" is too strong. The gate guard rests on K4, whose own strength line says: "Weak to moderate
  on where to check: one study ... it did not separate the position of the check from its power to
  correct" [file]. Open point 2 says the same. One weak guard out of three can't make the scheme "safe".
- "Pin ... fairly ... (several independent sources)" overstates. Pinning as a remedy is measured in
  one place only: 2606.22528, marked "single author; scenarios built for the benchmark" [file]. The
  other K3 sources show that loss happens; they don't test pinning. K3's strength line is "moderate.
  Each kind of loss rests on one measured study plus practitioner reports" [file].
- "Keep the way back" cites K12, but K12 is about typed records, not reversibility. The reversibility
  evidence (2609.26121) carries the limit "For the other models results are more mixed" [file].
- A K4 limit cuts directly against the way back being a repair route: 2608.10502, "tracing what was
  built on a bad item and redoing only that left more errors than a broader repair" [file]. J1 and K4's
  design consequence both assume that tracing provenance supports repair. This source says targeted
  repair through provenance did worse. It isn't mentioned.
- "A window with little competing material by construction (K1)". K1 also says "Cutting the evidence
  itself also hurts", with PMC12478432: "smaller gold contexts consistently degrade" [file]. A
  reduction up a level is, by definition, removing material. Whether what gets removed is *rival*
  material or *evidence* is exactly what decides which side of K1 applies, and J1 asserts the good
  side "by construction" [inference]. The verifier in "Analyse and verify" has to compare against
  sources, so its window holds lower-level material anyway. The window is "level below plus
  references down", not "only the level below".
- J1 covers only half of the moves. The workflow also goes *down*: Set direction (U) to Plan (K) to
  Collect (D), and Decide (U) to Execute. Those are expansions, not reductions, and the risk there is
  intent getting lost on the way down ("doesn't always pass perfectly clear instructions to the next
  agent", loop1, K3) [file + inference]. J1 says nothing about downward hand-offs.
- The "would change it" note reinterprets 2611.00244 (full book beat self-managed context) as being
  about rival versions. That study compared full context with *the agent managing its own* context
  [file]. The workflow manages context through the process, not the agent. No source tests
  process-managed reduction (open point 11) [inference].

**Strongest objection.** The hierarchy reduces evidence, and K1 says thinning evidence hurts. J1's
"less competing material" framing is an aim, not something the structure guarantees.

**"How sure" honest?** No. The pin should be "moderate (one measured study, single author)", not
"fairly". Replace "safe" with "safer".

## J2. A window lasts one step; nothing travels in agent memory

**Does it follow?** The strength is overstated. K5 says "weak to moderate on the fresh start, which
rests on one measured study (simulated users, instructions given piece by piece)" [file]. J2 says
"moderately". Open point 4: "Other work recovers the loss without a restart" (2605.26788, "telling the
model which past turns matter is sufficient") [file]. K2's best averaged method, "keep-latest
(w/ sum.)", is in-window management, not a fresh start [file].

**Strongest objection.** Every fresh start is a hand-off, and K10 says hand-offs are where errors
enter: 2510.07593, "error propagation at inter-agent message handoffs"; Cognition, "Share context,
and share full agent traces" [file]. J2's answer to Cognition points to J6 ("work whose pieces depend
on each other is not split"). J6 is about *parallel* splitting. The workflow's sequential steps
(Analyse, then Frame, then Generate, then Build, then Evaluate) do depend on each other, and J2
splits them all into separate windows anyway. The objection is not answered for sequential hand-offs
[inference].

**Also.** "Nothing travels in an agent's memory" is absolute, but the evidence is a single study. For
Execute, J2 says "restart when it goes off course". K5 notes that the 2602.19008 restart "is a new
draw of the same task, not a new brief", and that "the gap that mattered opened late" [file]. That
means checks have to run late in the run too, not only early.

**"How sure" honest?** It should read "weak to moderate".

## J3. The three diamond points are the three pins

**Does it follow?** The mapping is a design choice that the loop 1 structure makes reasonable. It is
not a finding. K5: restating "lowers the level but does not remove it" [file]. So "holds direction"
overclaims. The pins reduce drift; they don't hold it.

**Strongest objection: tension with K1/J1.** The pinned brief "grows at each point" and is carried
"word for word into every later window". But K1's design consequence is "give each step what its task
needs, and keep rival, outdated ... versions out of its window" [file].
- After a "reframe" loop, the old frame is an outdated version, and under J3 it is still pinned word
  for word. J3 has no rule for superseding a pin [inference].
- A collector or builder may not need the full decision text.
- 2506.00069 shows that *where* the task description sits changes accuracy "by as much as a factor of
  3.5" [file]. J3 says what is pinned, not where in the window it goes.

**Security limit omitted.** 2606.22528: "the model cannot reliably tell a genuine operator update from
an attacker impersonating one" [file]. Pins need a rule that only the person changes them, and a way
to recognise the authentic text.

**"How sure" honest?** "Fairly" with no "would change it" line. It should be "moderate; design choice
resting on K3/K5". Add what would change it.

## J4. Gates are write gates; three-store record

**Does it follow?** Only partly.
- The gate result is one study with a lopsided comparison: correcting gates versus an end check that
  "could only detect"; "strictly linear 4-agent topology"; injected errors of 15 to 40% [file].
- 2607.13918, cited inside K9: "The practical lever is decorrelation ... not adding gates" (single
  author, theory) [file]. That stands directly against a design with a gate on every move, and J4
  doesn't mention it.

**Internal inconsistency.** "They are also the only way into the record", yet the raw log is "added
to, never edited" with no gate, and the pinned brief comes from the person. Reword it: gates are the
only way into the *verified items*.

**Strongest objection: who runs the gate?** The gate is an agent judgment, so K8 and K9 apply.
- Same-model checks share errors.
- Open point 3: "fresh-window review by the same model was not significantly better than same-window
  review".
- 2610.01471: "a second round decreased performance, with false positives increasing by 62%" [file].

A gate that can "send work back" can also loop on false positives. No judgment sets a limit on loops
[inference].

**Naming problem.** J4 calls the store "verified items". J5 says agreement is "a warning light, not
proof". A gate pass is one checker's agreement, so the status name overclaims. Something like
"checked against source by X on date Y" fits better [inference].

**"How sure" honest?** "Moderately" is about right for the record. For the gate it should be "weak to
moderate", matching K4.

## J5. Chance variation

**Does it follow?** The principles mostly do. Several qualifications from the claims were dropped.
- **Check set.** K6's design consequence says the set "has to be large enough and re-validated for
  each model generation, because a small one can pass while real performance falls". Its limits
  include 2606.26185: "a harness cannot inherit its calibration set" [file]. J5 drops this. It just
  says "a check set with confirmed answers is re-run". That has to be restored.
- **Keep the path.** K7's design consequence says "keep the path as well as the result" [file]. J5
  omits it.
- **Cost and weak payoff of repeats are not mentioned.** K8 limits: "majority voting ... only improved
  F1 by 0.005, at 5 times the inference cost"; agreement AUROC "about 0.61 and 0.68"; "11 repeated
  trials are needed" [file]. On some tasks "run more than once and report the spread" buys little.
- **Designed variety has a cost too.** K9 limits: "Persona prompting reduces accuracy"; "mixed-model
  teams lose to majority votes over their own rosters" [file]. That matters for evaluators and
  generators with "different briefs".
- **"Code gives the same answer every time".** That is true only if the code is fixed. If agents
  write the processing code during a run, it is itself a draw [inference]. K7 limit (Thinking
  Machines): variation "can be removed on servers you control" [file]. That option isn't mentioned.
- **Diverging-step evidence.** K9's diversity evidence is about *idea generation*. Applying it to
  *Collect* (finding sources) is an extrapolation [inference].
- **Close calls.** Evaluate produces a ranking. K7/K8 (2609.33044): "the aggregate ranking is stable"
  while flip rates reach "about 40% on the close-call items" [file]. The ranking needs close calls
  flagged. J5 and J8 both miss this specific point.

**"How sure" honest?** It is honest on the second model. Split the rest: "fairly" for the principles,
"moderate" for the check set (K6: "moderate on how to catch it").

## J6. Split only what is independent

**Does it follow?** K10's strength line is "weak to moderate" [file]. J6 says "moderately", one notch
high. 2606.29718: isolation was "the worst for GLM-4.7" [file]. So whether splitting pays depends on
the model, and that should go into the check set's scope: re-test the context method when the model
changes (K2's design consequence) [file].

**Strongest objection.** Evaluators are not independent in the sense J6 needs. A ranking compares
options against each other, so separate evaluators have to be merged, and K11 says the merge step is
where minority findings get dropped [file + inference]. The same goes for collectors: they share one
plan, produce overlaps, and K1 says near-duplicates should be kept out of later windows [file +
inference]. J6 should name the merge as a guarded step.

**"How sure" honest?** It should read "weak to moderate".

## J7. Every task may hand back a question

**Does it follow?** Yes, at moderate strength. The measured effect is small: "up to 4.69%" [file].

**Strongest objection.** K13 says agents are *trained* toward not asking: 2601.15330, "discouraging
the model from seeking clarification" [file]. A line in the brief that permits a question is
untested against that tendency [inference]. Two things are missing [inference]:
- A check that catches ambiguity which was silently resolved.
- A routing rule: which questions go to the lead agent and which to the person, and how many loops
  are allowed.

**"How sure" honest?** Roughly. Add "the permission is a prompt; whether agents use it is untested".

## J8. The person has a window

**"How sure" honest?** Yes. It is correctly labelled as inference. It does rest on K11's design
consequence ("the person is shown the spread and the dissent"), which is itself a design step and not
a finding. Say that.

**Strongest objection.** J5 (spread), J7 (questions) and J8 (open points and dissent) all send more to
the person. Nothing limits or orders what reaches the person, so the same context logic J1 applies to
agents is not applied to the person [inference]. Also, Assess involves a person ("person with
agents"), but J8 covers only "each point" of the three.

---

## 4. What the claims support and the judgments leave out

1. **The record itself drifts and goes stale.** K6: 2608.21867, "long-running banks accumulate
   duplicate, stale, and conflicting records" [file]. Add K1's rule to keep outdated versions out of
   windows. The record needs a "superseded" status, and windows must load only current items. No
   judgment says this, and it is the main source of drift *across loops*.
2. **Keep the path** (K7).
3. **Check-set size and re-validation per model generation** (K6).
4. **Placement of the task statement** (K1, 2506.00069).
5. **Loop and repeat budgets.** Several sources point to a cost or termination problem:
   - K2 limit: compaction "significantly increases tool calls and unfinished cases".
   - K8: 5x cost for 0.005 F1.
   - K9: a second review round raised false positives by 62% [file].

   No judgment gives loops a stop rule.
6. **Errors persist in memory.** K4: 2609.17320, "Detection did not ensure containment ... acting on
   it up to 46 hours later" [file]. A wrong item that got through a gate keeps being reused. That
   needs a retraction path from the record, not only a gate on the way in.
7. **Most failures are in recovery, not first mistakes.** K4 limit 2610.32060: "failures are dominated
   by recovery/correction and consensus/decision problems" [file]. The send-back path needs as much
   design as the gate.
8. **Downward hand-offs**, as described under J1.
9. **The window holds more than content.** The first-hand observation says loaded tool definitions
   and files read earlier did not survive compaction [file]. A step's window includes its tools and
   instructions, and they have to be re-loaded at a fresh start.

## 5. Judgments that pull against each other

- **J2 vs J6/K10.** Fresh start at every step multiplies sequential hand-offs. J6's answer covers only
  parallel splits.
- **J3 vs J1/K1.** A growing, all-pins-in-every-window brief, with no supersede rule after a reframe,
  conflicts with "what the task needs" and "no outdated versions".
- **J4 vs J5.** A gate stamps items "verified" on one checker's agreement. J5 says agreement is not
  proof. Every gate is also an agent judgment and should fall under J5's repeat rule, but J4 doesn't
  apply it.
- **J4 vs 2607.13918 (in K9).** Gates everywhere versus "decorrelation, not adding gates".
- **J5 + J7 + J8 vs the person's capacity.** Everything uncertain flows to the person, and nothing
  limits it.
- **J1 ("safe") vs "What stays open".** That section admits the gate result is one study and that no
  source tests this workflow shape.

## 6. The frame and its criteria

- **Missing criterion: show strength honestly.** The diagram must not look more certain than the
  claims are. Weak elements, such as the gate (K4), the fresh start (K5), splitting (K10) and the
  person's window (J8, inference), should be marked visibly. Criterion 3 ("traces to a claim") is not
  enough, because tracing to a weak claim looks the same as tracing to a strong one.
- **Pointing test (weight 1) is biased toward per-step facts.** Drift and run-to-run variation are
  mostly *across* steps (error propagation up levels, drift inside Execute, stale record across loops)
  and *between runs* (model updates). A per-step "point and say three things" test can be passed by a
  diagram that never shows where drift enters or how far it travels. Add a criterion: a reader can
  trace one failure (for example, a wrong claim admitted at a gate) to where it is caught or where it
  escapes.
- **The frame's three things leave out the failure mode.** Each step shows what its window holds,
  what it hands on and what guards it, but not what goes wrong there. For a reader who wants to see
  drift, the failure mode is the point.
- **Weighting.** "Few new marks inside the grid" (2) ranks above traceability (3). A clean diagram
  that can't be traced is worse than a busy one that can. Make 2 a constraint to satisfy, not
  something that can outweigh 3.
- **Cost and budget** don't appear in the frame. Repeats, loops and gates all cost something, and the
  claims quantify some of it (5x cost; extra tool calls).
- **Separate named parts** for the three themes may misrepresent them. A restart in Execute is both a
  drift guard and a new random draw (K5/K7). If the themes overlap, the diagram should let one element
  carry two labels, rather than force a separation the claims don't support [inference].
