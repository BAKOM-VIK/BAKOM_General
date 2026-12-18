# Review A: does each claim follow from its sources

No stored text read contained instructions to the reviewer.

## K1. CHANGE
Checked: all six quotes.
- The 31-49% figure is one domain of thirteen; the same sentence gives the overall rate: [arxiv:2610.07817] «process adherence rises significantly (76-95% to 95-99%)».
- "Own reports do not show the gap" rests on 2609.20812 alone; 2603.03116 is about the benchmark: «27-78% of benchmark reported successes are corrupt successes».
New: "Agents given a procedure often skip parts of it; in one study their reports hid the gap in most incomplete runs." Well supported (skipping); thin (hidden gap) unless 2606.09863 moves here.

## K2. CHANGE
Checked: all quotes.
- In 2608.02464 the loser is a statistical monitor, not a model reading the trace: [arxiv:2608.02464] «a one-class echo-state-network ensemble with CUSUM alarms». In 2606.09863 the winner is trained: «Lightweight TF-IDF detectors achieve task-disjoint AUROC 0.83». 2610.25954's process grader contains a model: «A hybrid grader combines deterministic checks for ordering and authority with an LLM judge».
- PMC4943979 (checklist outcomes) and PMC4238192 (feedback) do not bear on reported versus actual compliance.
New: drop "fixed checks do this better than a model reading the trace", or grade it thin.

## K3. CHANGE
Checked: all quotes.
- "Adds little once the model is strong" is reversed by its own conditions: [arxiv:2607.11346] «Two strong models independently show positive seven-domain PG contrasts (58:19 and 75:31 discordant pairs), whereas weak models are harmed.»; [arxiv:2605.05716] «at 70B, combinations that hurt at 8B provide gains».
- [arxiv:2604.12147] «Devstral-small and GPT-5 mini ... show only minor drops when the plan is removed.»
- 2611.10884 tests enforcement, not text: «an executable finite-state machine (FSM)».
New: "A good, fitting procedure raises results and a poor one lowers them below none; general scaffolding often adds little for strong models on coding tasks, while enforced procedures helped strong models more than weak ones in two studies." Well supported (direction); mixed (model strength).

## K4. HOLDS
Checked: 2608.26197, building-effective-agents. Note says three of four cells; full text: [arxiv:2608.26197] «closes this gap completely, achieving perfect or near-perfect reproducibility and task success across all four cells». The harness is an execution layer, not a written procedure. Thin is right.

## K5. CHANGE
Checked: all quotes.
- A structured method narrowed variety in a supporting study: [arxiv:2607.27553] «the "Bold Ideas" agent, which iteratively refined ideas to make them bolder, greatly reduced diversity». 2608.01995 too. The header omits both.
- For agents, interaction raised variety: [arxiv:2507.08350] «deepening the interaction depth». 2611.37216 measures stances, not ideas.
New: "Planning the spread of options raised variety; fixation on examples, one idea per separate session, iterative refinement and commit-or-discard rules lowered it; interaction lowered it for people but raised it for agents in one study." Supported.

## K6. CHANGE
Checked: all quotes.
- "Plans made without a check" is not in PMC6466507; it does not say whether the strategies were reviewed.
- Small yield: [pmid:30408843] «only a small proportion of these records (4%) represented included studies».
- [page:fm34-2] «you may speed up the process by not actually constructing asset evaluation worksheets» qualifies «always conduct every step».
New ending: "...most published search strategies contained errors; peer review found extra records but few extra included studies." Grade unchanged.

## K7. CHANGE
Checked: all quotes.
- The one preregistered judge-agreement test held on one dataset of three: [arxiv:2610.13303] «On HealthBench and USR, neither inter-judge agreement nor human agreement met the preregistered effect criteria.»
- 2506.13639 and 2601.08654 measure agreement with humans; 2512.16041 explains («which explains why»); 2511.04964 finds criteria weights stable: «the internal structure of judgment remained stable».
- "Cannot be fixed in advance" rests on nine people (2404.12272).
New: "Changing the criteria changes verdicts substantially; raised judge-judge agreement was shown in one dataset of three; one small study found people refine criteria after seeing outputs." Supported (version effect); thin (rest).

## K8. CHANGE
Checked: all quotes.
- Blinding rests on one abstract about constraint sets: [arxiv:2608.18091] «ten LLMs assess sets of narrative constraints». 2604.22891 says nothing about blinding.
- [arxiv:2504.03846] «stronger models display more pronounced harmful self-preference bias when they do err».
Thin for blinding; supported for separate checker.

## K9. CHANGE
Checked: all quotes.
- Self-induced procedures helped: [arxiv:2409.07429] «from test queries on the fly» and «online AWM robustly generalizes in cross-task, website, and domain evaluations».
- Automatic search is mixed: [arxiv:2607.12227] «task-specific harness evolution improves over the search baseline by 80% on ARC-AGI-3»; [arxiv:2508.08053] «allows AdaptFlow to generalize effectively to unseen tasks».
- Only 2608.18099 and 2511.07568 compare curated with self-made.
Supported (curated over self-made within a task); mixed (automatic search).

## K10. CHANGE
Checked: all quotes.
- Only 2608.05810 compares checking before with cleanup after. Cleanup worked elsewhere: [arxiv:2610.02994] «removing them from an evolving playbook improves performance»; 2608.07429 revocation «TEPA 0.950»; its harm holds «during full reversal». 2608.11095 measures no results.
Well supported (harm of unchecked growth); thin (before beats after).

## K11. CHANGE
Checked: all quotes.
- Crossings: one 16-person preliminary study: [arxiv:0810.4431] «crossings have little impact on node locating tasks».
- Text: 2510.08332 measures perceived complexity; moderate text lowers it.
- Emphasis: one 355-character abstract (27500810).
- [pmcid:PMC11048660] «The results revealed similar cognitive load, comprehensibility, and performance effects».
Supported for size; thin for crossings, text, emphasis.

## K12. CHANGE
Checked: Q6 quotes, PMC11142986, own scores and test record.
- Quotes 2 and 3 are the same study (Petrusel et al. 2016): one diagram study plus one text study.
- [own:research-2-context/6-test/test-record] «the test shows that the content is present and unambiguous, not how fast a person finds it»; readers were models; no time or effort measured.
Thin; drop "our own test showed the same".

## K13. CHANGE
Checked: search-plan, direction-brief, gate-report.
- [own:research-3-method/1-data/gate-report] «Run after all eight collectors had finished.» Not before the work.
- More than one check was wrong: [own:research-3-method/1-data/search-plan] «The gate failed the sheet on 2 numbers. Both were number words in the source»; [own:research-3-method/0-direction/direction-brief] «the challenger read the pinned words as dropped from the brief».
- "Would not have shown" is an unrecorded counterfactual.
New: "In one run, checks before and after the work found faults in the plan, brief and storage; at least three verdicts were wrong and had to be traced." Observation.

## Most important
1. K3: "adds little once the model is strong" is reversed by 2607.11346 and 2605.05716.
2. K2: no source compares fixed checks with an LLM reading the trace.
3. K7: judge-agreement gain held in one dataset of three; regrade.
4. K12: one study counted twice; own test measured neither time nor effort.
5. K9/K10: grades too high (2409.07429; 2610.02994, 2608.07429).
