# Sheet Q3c

### Searches and reads run
1. firecrawl_research_search_papers (k 8, from 2024-01-01) | LLM-as-a-judge: effect of explicit rubrics, criteria and reference answers on agreement with human judgments | opening | 4
2. firecrawl_research_search_papers (k 8, from 2024-01-01) | position bias and self-preference of LLM judges: size of the effect and mitigations | opening | 3
3. firecrawl_research_search_papers (k 8, from 2024-01-01) | evaluation criteria that change while grading LLM outputs: criteria drift and its consequences for fixing criteria in advance | opening | 3
4. firecrawl_research_search_papers (k 8, no from) | analysis of competing hypotheses: experimental tests of its effect on judgment accuracy | opening | 2
5. firecrawl_research_search_papers (k 8, no from) | weighted multi-criteria decision matrices: sensitivity of the ranking to weights, rank reversal, and handling of close scores | opening | 0 (results are applied MCDM case studies using sensitivity checks on their own examples; no study of rank flips as such)
6. firecrawl_search (limit 6) | course of action comparison in planning doctrine: evaluation criteria, weighting and the decision matrix | opening | 2 (credits 2)
7. firecrawl_search (limit 6) | structured analytic techniques: reviews of the evidence for their effectiveness | opening | 0 (credits 2)
8. firecrawl_research_read_paper (k 4) | arxiv:2404.12272 | own | 1
9. firecrawl_research_read_paper (k 4) | pmcid:PMC11169332 | own | 1
10. firecrawl_research_read_paper (k 4) | arxiv:2610.13303 | own | 1
11. firecrawl_scrape (markdown, onlyMainContent) | https://www.tandfonline.com/doi/abs/10.1080/08850607.2016.1230706 | own | 0 (page gave only metadata, full text behind paywall; credits 1)

Counts: 5 paper-index searches, 2 web searches, 1 page read, 3 full-text reads. Credits used per tool results: 5.

### Finds

- id: arxiv:2404.12272
- title: Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences
- year: 2024
- kind: study
- design: qualitative study with nine industry practitioners using an evaluation-assistant tool; plus an offline comparison of its algorithm with a baseline
- reports: Participants kept refining criteria while grading, even after grading first and going back to change earlier grades; the authors conclude criteria cannot be completely set before judging outputs. The authors also say criteria did not "settle" and depended on the outputs being graded.
- part (a): against, graders found their criteria while grading (criteria drift), so full fixing in advance was not possible in this study
- part (b): n/a, does not compare authors with other evaluators
- quote: «users need criteria to grade outputs, but grading outputs helps users define criteria. What is more, some criteria appears dependent on the specific LLM outputs observed (rather than independent criteria that can be defined a priori)»
- read as: passages

- id: arxiv:2610.13303
- title: Agreement Without Alignment: Label-Free Rubric Clarification Increases LLM-Judge Consensus but Not Agreement with Humans
- year: 2026
- kind: study
- design: six rubric conditions, panel of five LLM judges from three providers, three human-labelled benchmarks (SummEval, HealthBench, USR Topical-Chat), 129,770 judge requests, preregistered, matched random-clause control
- reports: Clarifying the contested rubric clauses raised inter-judge Krippendorff's alpha by 0.069 (95% CI 0.046 to 0.092) on SummEval over the original rubric; agreement with expert ratings showed no detectable change (Kendall tau difference -0.007).
- part (a): mixed, better-specified criteria make judges agree with each other more but not with humans
- part (b): n/a, no author-versus-other comparison
- quote: «Selecting clauses by disagreement makes judges agree with each other more than editing arbitrary clauses does, but in our setting the added consensus did not bring the judges closer to human annotators.»
- read as: passages

- id: pmcid:PMC11169332
- title: Effects of task structure and confirmation bias in alternative hypotheses evaluation
- year: 2024
- kind: study
- design: Study 1: 161 individuals, hypotheses-in-columns ACH-style matrix vs hypotheses-in-rows matrix vs paragraph text; Study 2: 62 Dutch military analysts
- reports: The ACH-style matrix was not less biased than text; only the rows-by-hypothesis layout reduced confirmation bias. Reviews in the paper report a randomized trial of 50 analysts where ACH-trained analysts "did not demonstrate greater judgmental accuracy". The authors state they are not directly testing ACH's effectiveness.
- part (a): n/a, tests a structured technique, not criteria fixed before scoring
- part (b): n/a, no author-versus-other comparison
- quote: «the ACH-style matrix did not confer any benefits over the other two ways of structuring task information in terms of increasing individuals’ sensitivity to evidence credibility.»
- read as: passages

- id: arxiv:2612.16742
- title: When the Gain Is in the Ruler: Criteria, Sampling, and Models: Quantifying Measurement Sensitivity in Post-Training and Agent Evaluation
- year: 2026
- kind: practice
- design: audit of a production multi-document audit agent evaluation; e.g. 213 tool-calling items, 760 paired votes, 396-item matched subset
- reports: Relaxing strictness from L0 to L3 raises base-model hits from 127 to 168 and reorders top checkpoints; revising the adjudication rubric flips 46.8% of 760 paired votes.
- part (a): mixed, results show the criterion version drives the outcome, so which criteria are fixed matters; it does not test fixing before scoring versus not
- part (b): n/a, no author-versus-other comparison
- quote: «revising the adjudication rubric flips 46.8% of 760 paired votes, 89.6% in one direction, and reverses majority alignment on contested items from 17.6% to 70.0%»
- read as: abstract only

- id: arxiv:2511.04964
- title: Scientific judgment drifts over time in AI ideation
- year: 2025
- kind: study
- design: two-wave study, 63 researchers, 7,938 ratings, repeated rating of a constant control idea
- reports: Test-retest reliability of overall quality was only moderate (ICC 0.59-0.74); the relative importance placed on criteria (originality, feasibility, clarity) stayed stable.
- part (a): mixed, criteria weights were stable across waves while overall ratings drifted
- part (b): n/a, no author-versus-other comparison
- quote: «test-retest reliability of overall quality is only moderate (ICC 0.59-0.74), indicating substantial within-participant variability even for identical ideas. Yet the internal structure of judgment remained stable»
- read as: abstract only

- id: arxiv:2601.08654
- title: From Rubrics to Reliable Scores: Evidence-Grounded Text Evaluation with LLM Judges
- year: 2026
- kind: study
- design: Rulers (locked rubric, evidence-grounded judgments, calibration) vs prompt-level scoring; four rubric-governed benchmarks, multiple frozen backbone models
- reports: Rulers gives stronger agreement with human scores in most evaluated settings and is more stable under equivalent rubric rewordings; ablations point to the combination of fixed criteria, evidence and calibration. No numbers in abstract.
- part (a): for, locked rubric component is part of a combination that improved agreement (not isolated alone)
- part (b): n/a, no author-versus-other comparison
- quote: «gains cannot be attributed to post-hoc alignment alone, but depend on the combination of fixed criteria, traceable evidence, and calibrated score interpretation»
- read as: abstract only

- id: arxiv:2506.13639
- title: An Empirical Study of LLM-as-a-Judge: How Design Choices Impact Evaluation Reliability
- year: 2025
- kind: study
- design: design-choice comparison on BIGGENBench and EvalBiasBench (criteria, decoding, chain-of-thought)
- reports: Evaluation criteria are critical for reliability; chain-of-thought gives minimal gains when clear criteria are present.
- part (a): for, clear criteria mattered most for reliability and human alignment in their comparison
- part (b): n/a, no author-versus-other comparison
- quote: «evaluation criteria are critical for reliability, non-deterministic sampling improves alignment with human preferences over deterministic evaluation, and CoT reasoning offers minimal gains when clear evaluation criteria are present»
- read as: abstract only

- id: arxiv:2512.16041
- title: Are We on the Right Way to Assessing LLM-as-a-Judge?
- year: 2025
- kind: study
- design: Sage suite, 650 questions; measures pairwise self-consistency and transitivity of LLM judges; also compares to human judgment
- reports: Top models (Gemini-2.5-Pro, GPT-5) fail to keep consistent preferences in nearly a quarter of difficult cases; explicit rubrics or criteria help judging consistency; substantial inconsistency also found in human judgments.
- part (a): for, explicit rubrics or criteria help consistency (attributed by authors, not isolated in abstract)
- part (b): n/a, no author-versus-other comparison
- quote: «situational preference, which explains why explicit rubrics or criteria can help the model judge consistently across answer pairs»
- read as: abstract only

- id: arxiv:2604.22891
- title: Quantifying and Mitigating Self-Preference Bias of LLM Judges
- year: 2026
- kind: study
- design: equal-quality response pairs, 20 LLMs as judges; mitigation by structured multi-dimensional evaluation
- reports: Capability is often uncorrelated or negatively correlated with low self-preference bias; a structured multi-dimensional strategy reduces it by 31.5% on average.
- part (a): n/a, mitigation is structured dimensions but not a fixed-in-advance test
- part (b): for, judges show a directional bias toward their own outputs, so a separate evaluator avoids it
- quote: «Empirical analysis across 20 mainstream LLMs reveals that advanced capabilities are often uncorrelated, or even negatively correlated, with low SPB.»
- read as: abstract only

- id: arxiv:2504.03846
- title: Do LLM Evaluators Prefer Themselves for a Reason?
- year: 2025
- kind: study
- design: verifiable benchmarks (math, facts, code) across 7 model families, plus LMArena
- reports: Stronger models prefer themselves more, but much of that aligns with objectively better answers; harmful self-preference persists when the evaluator erred as generator; long chain-of-thought reduces it.
- part (a): n/a, not about criteria
- part (b): mixed, own-output preference is mostly legitimate when the model's answer is right, harmful when it is wrong
- quote: «much of this preference aligns with objectively superior performance, indicating stronger models prefer themselves mostly legitimately»
- read as: abstract only

- id: arxiv:2608.18091
- title: Self- and Other-Labels Induce Bidirectional Bias in LLM Judges
- year: 2026
- kind: study
- design: ten LLMs judging narrative-constraint sets from a shared pool; blind condition vs matched quality with self/other labels
- reports: Under blind evaluation self-preference disappears (a small opposite-direction effect remains); labelling a selection as self or other shifts scores in both directions.
- part (a): n/a, not about criteria
- part (b): mixed, no self-preference when blind; attribution labels alone create bias
- quote: «Under blind evaluation, self-preference disappears, with a small effect remaining in the opposite direction once selection quality and judge severity are controlled.»
- read as: abstract only

- id: pmcid:PMC6309046
- title: Correcting Judgment Correctives in National Security Intelligence
- year: 2018
- kind: secondary
- design: -
- reports: Review and hypotheses paper; states tradecraft techniques including ACH were never subjected to experimental tests of whether they improve judgment.
- part (a): n/a, not about criteria fixed before scoring
- part (b): n/a, no author-versus-other comparison
- quote: «the prevailing tradecraft norms of best practice are only loosely grounded in the science of judgment and decision-making»
- read as: abstract only

- id: https://www.doctrine.af.mil/Portals/61/documents/AFDP_5-0/AFDP5-0Planning.pdf
- title: AFDP 5-0, Planning (US Air Force doctrine)
- year: unknown (not in tool result)
- kind: origin
- design: -
- reports: Evaluation criteria and weighting are set at mission analysis and confirmed before COA comparison; each COA is first assessed independently against criteria, then compared; a weighted-total matrix is shown (example totals 23, 31, 18, COA2 rated most appropriate).
- part (a): prescribes, criteria and weights defined before COAs are compared
- part (b): n/a, text seen does not say who evaluates
- quote: «COAs are not initially evaluated against other COAs. Rather, each COA is assessed independently against COA evaluation criteria, and selection criteria related to the commander’s intent»
- read as: passages (web search excerpt only)

- id: https://api.army.mil/e2/c/downloads/2023/11/17/f7177a3c/23-07-594-military-decision-making-process-nov-23-public.pdf
- title: Military Decision-Making Process (Center for Army Lessons Learned handbook, Nov 2023)
- year: 2023
- kind: secondary
- design: -
- reports: Retells Army MDMP: criteria approved at mission analysis, decision matrix with weights, weighted and unweighted totals, lowest total preferred in its example; states ranking and weighting may be highly subjective and that changing weights can change the most preferred COA.
- part (a): prescribes, matrix uses criteria developed before the war game and approved by the commander
- part (b): n/a, text seen does not address author versus independent evaluator
- quote: «Comparing and evaluating COAs change with regard to the relative weighting of criteria during close analysis of COAs, which will change weighted rank totals and possibly the most preferred COA.»
- read as: passages (web search excerpt only)

### Not found
- Evidence against, point 1 (criteria cannot be fixed in advance): found, arxiv:2404.12272 (criteria drift), partly arxiv:2511.04964.
- Evidence against, point 2 (weighted matrices flipping with small weight changes, false precision): no measuring study found. Search 5 returned applied MCDM case studies that run their own sensitivity checks (one hospital study reports Spearman values 0.8328 to 0.9952, high stability). Only doctrine text (CALL) says weight changes may change the preferred COA, without numbers.
- Evidence against, point 3 (SATs not improving accuracy): found, pmcid:PMC11169332 reports an ACH randomized trial (retold) with no accuracy gain; I did not read the original trial. The pmid:32065440 (Karvetski, Mandel, Irwin) abstract appeared with no full text licensed; not read.
- Part (b) as stated (evaluators who did not make the options judge them better): no study found that measures this directly with a human or agent author versus independent evaluator; only self-preference studies on LLM judges (some for, some mixed).
- Reference answers: no result of its own measured the effect of reference answers; arxiv:2606.01629 abstract says "rubrics or references are helpful but not always sufficient" (not on Finds, not read).
- Pages refused: tandfonline Coulthart 2017 gave only the metadata page, full text not accessible; not retried. RAND RR1408 and other PDFs not read (credit and PDF limits).

### Anything odd
- No instructions found inside any page or paper.
- Several 2026 arXiv items (e.g. arxiv:2611.37292, arxiv:2612.16742) have dates close to today; taken as shown by the tool.
- Both doctrine items (AFDP, CALL) are read only from search-result excerpts, which are fragmentary; the AFDP excerpt carries no publication year.
- arxiv:2610.19992 (SoK on grading legal answers) says a task-written rubric is the strongest lever for judge-human agreement; seen in abstract only, not listed under Finds because of the 14-source limit and its status as a review.
- arxiv:2604.22891 and arxiv:2504.03846 disagree in tone: one shows bias independent of capability, the other that self-preference is mostly legitimate for strong models.
