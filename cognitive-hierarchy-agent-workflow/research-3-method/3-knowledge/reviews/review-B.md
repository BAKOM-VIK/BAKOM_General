# Review B: the case against K1 to K13


## 1. Finds rated against or mixed: uses that are not fair
- **Q3c-02, K7 (arxiv:2610.13303).** Header says criteria "make judges agree more". Source title: "Increases LLM-Judge Consensus but Not Agreement with Humans"; abstract: "the added consensus did not bring the judges closer to human annotators". The limit sits in the quote, not in the header or grade.
- **Q2-03, K2 (arxiv:2606.09863).** Used for "fixed checks beat a model reading the trace". The source's winner is a trained detector: "Lightweight TF-IDF detectors achieve task-disjoint AUROC 0.83 on tau2-bench and 0.95 on AppWorld". That is not a fixed check of required steps. Part (b) was rated mixed, and the claim shows only the judge failure.
- **K2 (arxiv:2608.02464).** The "monitor" it beats is "a one-class echo-state-network ensemble with CUSUM alarms", not a model reading the trace. The header's "model reading the trace" has no head-to-head here. One author, own method.
- **Q5-02, Q5-07, Q5-03, K10.** Header: "Checking a change before it is stored works better than cleaning up afterwards". Only arxiv:2608.05810 compares the two. Three of K10's own sources show after-the-fact removal working: arxiv:2610.02994 "removing them from an evolving playbook improves performance"; arxiv:2608.07429, whose title is "Revoking Stale Memories" and which reports "TEPA 0.950" against append-only 0.210; arxiv:2610.25561, where pruning helped on average. K10 files these as support or as a minor exception. They contradict the header.
- **Q1-05, K3 (arxiv:2607.11346).** Header: scaffolding "adds little once the model is strong". Source: "Two strong models independently show positive seven-domain PG contrasts … whereas weak models are harmed." That runs the other way. K3 lists it as a condition, and the header was not changed.
- **Q4-07, K9 (arxiv:2605.24117).** Listed as support for curated beating self-made. It compares raw trajectories with distilled skills: "Raw-trajectory reuse frequently outperforms distilled skills". Neither is a person-written procedure. The limit is not stated.
- **K9 (arxiv:2511.07568).** Counted as support. The abstract also says "LLM-created HTNs improve overall performance, though less so." Self-made procedures helped.
- **Q3b-10, K5 (arxiv:2401.11022).** The header says seeing examples lowered variety. The source splits: "contextualized examples were associated with using examples to formulate a model of the problem space to guide exploration."
- **Q6-09, K11 (arxiv:0810.4431).** The header lists "crossing lines" as a cause of hard reading. The source: "crossings have little impact on node locating tasks".

## 2. Papers never used (abstracts not shown in claims.md)
- **arxiv:2604.04323 (K3, K9):** "the benefits of skills are fragile: performance gains degrade consistently as settings become more realistic, with pass rates approaching no-skill baselines in the most challenging scenarios".
- **arxiv:2610.22289 (K3):** "Supplied procedures still matter for the models tested here." Against the "adds little once strong" clause.
- **arxiv:2509.03581 (K3):** "always planning is computationally expensive and degrades performance on long-horizon tasks".
- **arxiv:2602.12670 (K9, floor plus adapted part):** "Focused Skills with at most three modules outperform larger or exhaustive bundles". A size limit.
- **arxiv:2410.21819 (K8):** "regardless of whether the outputs were self-generated". Bias tied to familiarity, not to who wrote the text.
- **arxiv:2603.09022 (K4):** "Run-to-run variance also drops, giving more stable rankings across prompt variations." K4 says one study only; this is a second. Context is memory, not a written procedure.
- **pmid:39103662 (K2, people):** "Performance on the checklist was associated with lower mortality (OR, 0.96; 95% CI, 0.94-0.98; P < 0.05)". K2 says the human record "points the same way" and omits this.
- **pmid:24909527 (K10, people):** "However, evidence for its effectiveness remains unclear." K10 shows only the 20-25% retelling.
- **arxiv:2605.01771 (K1):** "removing delegation tools raises compliance to 75%". The gap is partly set by the environment, which weakens "Not found: … without an added control".

## 3. Independence for the six "well supported" claims
No two cited sources in K1, K2, K3, K7, K9 or K10 share an author (checked in code on papers.jsonl). Each has its own data. The problems are different.
- **K1:** survives. Five datasets. arxiv:2610.07817 shows baseline adherence of 76-95%, so "often do not follow" is true by share of correct answers, not in general.
- **K2:** the first half survives (outcome check misses process faults: arxiv:2610.25954, 2606.09863, 2610.29609). The clause "fixed checks do this better" rests on one author's own method, and K2 itself says no miss rate was found. Grade "supported" for that clause.
- **K3:** "raises results" has four sources. "A poor one is worse than none" rests on arxiv:2604.12147 alone. "Adds little once strong" rests on one ML-engineering study plus two papers showing a shrinking gap, and arxiv:2610.22289 contradicts it.
- **K7:** the three clauses have one source each (agreement: arxiv:2610.13303 plus abstract-only items; not fixable beforehand: arxiv:2404.12272 with nine practitioners; version-dependence: arxiv:2612.16742). "Well supported" holds for none as a whole.
- **K9:** does not survive. The curated-against-self comparison is arxiv:2608.18099 (one domain, investment, whose authors call the self-made condition "intentionally strict") plus arxiv:2511.07568 (self-made also helped). The other four sources are about search, distilling or no-procedure baselines. arxiv:2409.07429 shows agent-made workflows helping a lot. Grade: supported at most, with arxiv:2604.04323 as a counter.
- **K10:** the six agent studies are independent. The header's "better than cleaning up" is one study (see 1). K3 and K9 reuse the same two sources, so the graded claims are not independent of each other.

## 4. Headers that say more than the evidence
- **K2:** "Checks of what was actually done find what the outcome check and the agent's report miss." Narrower: "In four agent studies, checks of the trace found faults that the outcome check and the agent's own report missed; one study compared a rule check with a model monitor."
- **K3:** "A written procedure helped in four agent studies when it was curated or hand-coded; a plan of poor quality did worse than none in one; whether strong models still need it is contested."
- **K7:** "Stated criteria raised agreement between judges in the studies found, not agreement with people; one small study found they could not be fully set before seeing outputs."
- **K9:** "In one investment benchmark, curated skills beat agent-written ones; the other sources do not test that comparison."
- **K10:** "Unchecked additions made agents worse in several studies; one study found a pre-store check beat later rollback, and three found later removal helped."

## 5. Least trusted
1. **K10.** The header's main contrast is contradicted by its own sources (arxiv:2610.02994, 2608.07429, 2610.25561), and "well supported" does not fit it.
2. **K9.** The grade rests on one single-domain benchmark. Two sources count against the header (arxiv:2511.07568, 2409.07429). A source that cuts the other way (arxiv:2604.04323) was left out.
3. **K2.** The fixed-check clause rests on an own-method comparison against a non-LLM monitor, and the human half omits pmid:39103662.
