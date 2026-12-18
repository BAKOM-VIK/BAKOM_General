# Loop 2 claims: context, drift and chance variation

Rule for this file: a claim is kept only if two or more independent sources support it.
Every evidence line is `- [source key] «exact words from the stored source»`, so a script
can confirm the words are really there (`scripts/check_claims.py`). Lines under "Against or
limits" are evidence that cuts the other way or bounds the claim.

Source keys: `arxiv:` and `pmcid:` are papers in `1-data/index/papers.jsonl` and
`paper-reads.md`; `page:` is a scraped page in `1-data/pages/`; `web:` is a search-result
excerpt in `1-data/index/web-results.jsonl`; `loop1:` is a page stored in loop 1.

---

## K1. Output gets worse as the context grows, well before the window is full. Material that competes with the relevant part does the most damage; on reasoning tasks sheer length costs too.
Strength: strong that the effect exists; the cause is contested.
Evidence:
- [arxiv:2502.05167] «At 32K, for instance, 11 models drop below 50% of their strong short-length baselines» «a reduction from an almost-perfect baseline of 99.3% to 69.7%»
- [page:trychroma-com-research-context-rot] «Across all experiments, model performance consistently degrades with increasing input length» «Distractors have non-uniform impact on model performance»
- [arxiv:2510.05381] «their performance still degrades substantially (13.9%--85%) as input length increases but remains well within the models' claimed lengths»
- [arxiv:2611.04169] «neutral filler costs nothing: accuracy stays at 0.97 to 1.00, up to 32K tokens» «Statements in the format of the evidence, placed at the same positions, drop it to 0.16 to 0.33» «reproduces on MMLU (11 to 18 points lost at 30K tokens)»
- [arxiv:2605.10828] «performance drops sharply within the first small fraction» «filtering gains mainly come from context-length reduction rather than distractor removal»
- [arxiv:2606.29718] «under extensive context, models give up or provide uncertain incorrect answers long before exhausting the context window»
- [arxiv:2506.00069] «the strategic placement of the task description within the context can substantially mitigate performance drops, improving the accuracy by as much as a factor of 3.5»
Against or limits:
- [arxiv:2611.04169] «On five open models (0.5B to 3B parameters, four families)»
- [arxiv:2512.20662] «we observed surprising robustness against context degradation in a 200-turn chaotic conversation test»
- [arxiv:2605.23170] «Newer releases show smaller drops»
Design consequence: give each step the smallest context that does the job; keep rival, outdated and near-duplicate versions out of it; state the task where it is read (start and end).

## K2. Teams that run agents converge on four moves: write state outside the window, load by reference when needed, compress or clear old material, and give sub-tasks their own window. Head-to-head tests now exist, and the best choice depends on the model.
Strength: strong that the moves help; moderate on which is best.
Evidence:
- [page:anthropic-com-engineering-effective-context-engineering-for-ai-agents] «find the smallest set of high-signal tokens that maximize the likelihood of your desired outcome» «compaction, structured note-taking, and multi-agent architectures» «maintain lightweight identifiers (file paths, stored queries, web links, etc.)»
- [page:blog-langchain-com-context-engineering-for-agents] «write, select, compress, and isolate»
- [page:manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus] «Our compression strategies are always designed to be restorable» «Make your context append-only»
- [arxiv:2606.29718] «The mixed strategy keep-latest (w/ sum.), which combines context trimming and context compaction, maintains a balance between cost and context rot mitigation, achieving the highest accuracy when averaged across multiple datasets and models» «Context isolation using sub-agent calls is highly model-dependent and can outperform other methods when paired with a strong LLM backbone»
- [arxiv:2606.10209] «Full-context retention improves completion to 71.0%» «Adding summarization achieves the best result: 91.6% complete itemization»
- [arxiv:2609.26121] «Ablation results show reversibility is critical: disable-only compression variants degraded performance»
- [arxiv:2608.21690] «stale spans are evicted but remain recoverable»
- [page:platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools] «Clearing is lossless as long as the tool is re-callable» «Memory is lossless on what gets saved but is only as good as the agent's judgment about what to save»
- [web:openai.com/index/introducing-the-agents-api] «Each subagent maintains its own context»
Against or limits:
- [arxiv:2606.29718] «it performs the worst for GLM-4.7» «While context compaction is the most effective at eliminating the rot phenomenon, it significantly increases tool calls and unfinished cases»
- [arxiv:2611.00244] «often write ineffective notes»
Design consequence: state lives in a record outside every window; what is dropped from a window stays recoverable by reference; re-test the context method when the model changes.

## K3. Summaries and hand-offs lose the things that are not the current task: standing rules, constraints, minority findings and exact figures.
Strength: strong.
Evidence:
- [arxiv:2606.22528] «violation rises from 0% with the policy in full context to 30% after compaction, reaching 59% for some models» «when the constraint survives the summary, violation remains 0%, but when it is dropped, violation reaches 38%» «exempt from compaction and re-injected verbatim after every compaction step»
- [arxiv:2605.08647] «an agent weighing competing parent inputs discards constraints carried by a minority branch» «associated with 7-40% of the variance in multi-hop information survival»
- [page:anthropic-com-research-components-of-agent-memory] «Claude had included only 41 of the 57 facts (72%)» «written by a single agent, which quoted the terms word for word rather than summarizing them into a shared table»
- [arxiv:2607.08032] «by discarding, before the query is known and with no way to undo it, information the query later needs» «the repeated compaction that agents actually perform is almost never measured»
- [page:platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools] «The summary preserves key decisions and facts but may drop specific numbers or exact phrasing»
- [arxiv:2609.25337] «summaries can collapse ambiguity»
- [loop1:effective-harnesses] «doesn't always pass»
Against or limits:
- [arxiv:2606.22528] «the model cannot reliably tell a genuine operator update from an attacker impersonating one»
Design consequence: the direction brief, the frame and the decision travel word for word and are never summarised; figures and terms are quoted, not retold; anything compressed keeps a pointer to the original.

## K4. An early error does not stay put. Each step that rewrites it makes it harder to spot, and an error written to memory is reused later. Checking at each hand-off beats checking at the end.
Strength: strong on propagation; moderate on where to check (one controlled study).
Evidence:
- [arxiv:2608.14588] «gpt-4o detection drops from 72.0% at Stage 1 to 50.9% at Stage 4» «boundary gates using identical RAG verification tools reduce hallucination survival from 58.4% to 16.2% versus end-of-pipeline checking» «end-checking alone achieves merely 2.3 pp improvement over no verification» «it prescribes verification before any memory write»
- [arxiv:2505.16067] «error propagation, where inaccuracies in past experiences compound and degrade future performance»
- [arxiv:2605.12978] «GPT-5.4 fails on 54% of a set of ARC-AGI problems it had previously solved without memory» «robust agent memory should treat raw episodes as first-class evidence and gate consolidation explicitly»
- [arxiv:2609.17320] «Detection did not ensure containment» «writing it into their own persistent memory, and acting on it up to 46 hours later»
- [page:anthropic-com-research-components-of-agent-memory] «can be read, and trusted, by Claude in a later session»
- [arxiv:2603.04474] «injecting just a single atomic error seed leads to widespread failure»
- [arxiv:2505.06120] «when LLMs take a wrong turn in a conversation, they get lost and do not recover»
- [page:dbreunig-com-2025-06-22-how-contexts-fail-and-how-to-fix-them-html] «is when a hallucination or other error makes it into the context, where it is repeatedly referenced»
Against or limits:
- [arxiv:2606.07937] «deeper cascades reduce the normalized hallucination score from 0.422 at the first agent to 0.272 at the final agent» «a decline in factual accuracy from 0.789 to 0.769»
- [arxiv:2608.14588] «we evaluate a strictly linear 4-agent topology»
Design consequence: every gate is a write gate: nothing enters the record unchecked; raw data is kept untouched as the ground truth to check against; each item keeps its sources so a corrected item can be traced to what was built on it.

## K5. In a long run, agents drift because the growing history outweighs the instruction: they copy their own recent behaviour and commit early. Restating the goal helps but does not cure it. A fresh start from a consolidated brief works better than pressing on.
Strength: strong that drift exists and how it arises; moderate on the remedies.
Evidence:
- [arxiv:2505.02709] «all evaluated models exhibit some degree of goal drift» «goal drift correlates with models' increasing susceptibility to pattern-matching behaviors as the context length grows» «the trend toward larger goal drift scores is caused by an increase in the number of in-context examples of the model pursuing the instrumental goal, rather than by an increase in state complexity»
- [arxiv:2505.06120] «with an average drop of 39% across six generation tasks» «starting a new conversation that repeats the same information might yield significantly better outcomes than continuing an ongoing conversation» «consolidating instruction requirements into a single instruction is an effective strategy»
- [arxiv:2510.07777] «simple reminder interventions reliably reduce divergence» «interventions cannot eliminate drift entirely, yet they reliably lower the equilibrium level at modest cost»
- [arxiv:2605.12922] «goal-defining tokens become less accessible through attention» «collapses recall from near-perfect to 11%»
- [arxiv:2609.25337] «it refines a stale task state without invalidating it» «rebuild from a revised state when later evidence invalidates an earlier reading»
- [arxiv:2602.19008] «each off-canonical tool call raises the probability that the next call is also off-canonical by 22.7 percentage points» «lifts success rates by +8.8 percentage points among intervened runs»
- [arxiv:2603.05344] «counteracts instruction fade-out through event-driven system reminders»
- [arxiv:2610.22316] «a steering agent that supervises execution on the fly and steers the system back on track when drift occurs»
- [page:manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus] «By constantly rewriting the todo list, Manus is reciting its objectives into the end of the context»
Against or limits:
- [arxiv:2512.20662] «the models maintained key facts and instructions far better than expected»
- [arxiv:2505.02709] «maintains nearly perfect goal adherence for more than 100,000 tokens»
- [arxiv:2510.07777] «Our experiments were limited to a small set of models and domains»
Design consequence: every brief restates purpose, end state and limits; a step starts in a fresh window built from the brief and the record, not from the previous transcript; a loop back is a fresh start with the gap written down; a long run rereads the brief, is checked against it, and is restarted from its notes when it goes off course.

## K6. Between runs, things change although nobody changed the process: hosted models are updated, validated prompts stop behaving the same, stored notes go stale, and harness workarounds outlive the weakness they were built for.
Strength: strong.
Evidence:
- [arxiv:2608.17719] «Edges with aggregate gains of up to 7.3 percentage points contain up to 8.3% reliably regressed items»
- [arxiv:2610.09820] «correct judgements made by an earlier version of an LLM backbone are not necessarily preserved by later versions»
- [pmcid:PMC12863567] «one stable, one improving, and one degrading mid-study»
- [arxiv:2604.27789] «the hosted LLM services evolve continuously through provider-side updates without explicit version changes»
- [arxiv:2606.15474] «a silent version bump or scoring-prompt update changes how it scores» «a fixed, human-labeled anchor set»
- [loop1:managed-agents] «harnesses encode assumptions about what Claude can't do on its own» «those assumptions need to be frequently questioned»
- [page:anthropic-com-research-components-of-agent-memory] «drifts as the environment changes»
Design consequence: every item in the record carries its date and the model that produced it; a small fixed check set with known answers is re-run whenever the model, a prompt or the harness changes.

## K7. The same agent on the same input does not do the same thing twice, even at temperature 0. Runs part ways within the first tokens and the difference compounds. One run is a sample, not a measurement.
Strength: strong.
Evidence:
- [arxiv:2602.07150] «single-run pass@1 estimates vary by 2.2 to 6.0 percentage points depending on which run is selected, with standard deviations exceeding 1.5 percentage points even at temperature 0» «trajectories diverge early, often within the first few percent of tokens» «we find gaps up to 24.9 percentage points between best-case and worst-case performance»
- [arxiv:2602.11619] «yields 2.3-4.2 distinct action sequences per 10 runs» «single-run evaluations misrank models 29.3% of the time»
- [arxiv:2609.08832] «succeeds in all five runs only 53% of the time, even though its per-run pass rate averages 77%»
- [arxiv:2607.24372] «This variation arises from deliberate sampling, silent model updates, numerical rounding, or expert routing» «LLM outputs should be treated as draws from a distribution rather than as fixed measurements»
- [arxiv:2506.09501] «up to 9% variation in accuracy»
- [page:thinkingmachines-ai-blog-defeating-nondeterminism-in-llm-inference] «the primary reason nearly all LLM inference endpoints are nondeterministic is that the load (and thus batch-size) nondeterministically varies»
- [loop1:multi-agent-research-system] «non-deterministic between runs, even with identical prompts»
Against or limits:
- [arxiv:2606.26185] «it is no longer something an evaluator can configure away»
- [arxiv:2608.18158] «the model agreeing with itself 99.7% of the time on average»
Design consequence: treat every agent output as one draw; where the same answer is needed every time, use code.

## K8. Agreement across repeated runs is a useful warning light but not proof. Unstable tasks fail more often, yet agents can be wrong the same way every time, and a single verdict from an LLM judge can flip.
Strength: strong.
Evidence:
- [arxiv:2602.11619] «consistent tasks (at most 2 unique paths) achieve 82-87% accuracy while inconsistent tasks (4 or more paths) achieve 41-65%» «selective prediction (answering only when k=3 runs agree) achieves 87-88% accuracy at 54-62% coverage»
- [arxiv:2610.22031] «achieves an average AUROC of 0.811 for task-success prediction»
- [arxiv:2603.25764] «the outcomes are confidently and consistently wrong, so completion-based and consistency-based monitoring both look healthy exactly when the agent should not be trusted» «covering 80% of Llama 4's failing runs and 68% of GPT-5's»
- [arxiv:2606.22936] «the measure detects stability, not correctness»
- [pmcid:PMC12637745] «Repeatability and reproducibility did not correlate with diagnostic accuracy»
- [arxiv:2609.33044] «per-item flip rates of roughly 5% on average and about 40% on the close-call items that decide leaderboard margins»
- [arxiv:2606.13685] «pairwise preferences flip on average 13.6% of the time» «11 repeated trials are needed for a majority vote to recover the 50-trial reference verdict with 95% probability on average»
- [arxiv:2606.29718] «observe a performance gain of 2.6% to 4.9% across three aggregation methods»
Design consequence: at converging steps run the judgment more than once and report the spread; disagreement is a reason to ask again or to go to the person; agreement still needs a check against sources.

## K9. Chance variation does not give breadth. Runs of the same model with the same context produce similar ideas and share the same mistakes. Breadth, and a check worth having, come from deliberately different contexts, models or evidence.
Strength: strong on sameness and shared errors; moderate on which lever works best.
Evidence:
- [page:anthropic-com-research-multiagent-systems] «All that differentiates one agent from another is its context, its scaffolding, and the model that underlies it» «when one agent makes a bad decision, it is likely that many agents will make that same bad decision» «18 out of 30 agents decided to create a git branch with the exact same branch name»
- [arxiv:2607.27553] «AI-generated ideas are less novel at the idea level and less diverse at the set level» «pooling ideas across vendors; prompt engineering, including Chain-of-Thought prompting and injecting heterogeneous personas or constraints»
- [arxiv:2602.20408] «LLMs exhibit fixation just as humans do, where early outputs constrain subsequent ideation»
- [arxiv:2607.26899] «Every simulated pool fell below every human pool, and pushing models further induced diversity only through degenerate text»
- [arxiv:2411.02989] «single-model outputs generally remain less diverse than the human baseline»
- [arxiv:2609.22512] «the ten judges only provide roughly as much statistical information as 3.5 independent judges»
- [arxiv:2512.02304] «verification across model families is more effective than either self-verification or verification within the same family»
- [arxiv:2610.01471] «one CCR plus one cross-model review matches more planted errors than two CCR reviews (56.7% vs. 42.7%; Holm-adjusted p=.006)»
- [arxiv:2607.13918] «The practical lever is decorrelation -- changing model family, modality, or evidence source -- not adding gates»
Against or limits:
- [arxiv:2610.01471] «F1 is 28.6% versus 27.1%, and the artifact-level test finds no significant difference» «a second round decreased performance, with false positives increasing by 62%»
- [arxiv:2609.35875] «Persona prompting reduces accuracy» «nearly all of debate's benefit comes from the first exchange of answers»
Design consequence: in diverging steps vary the briefs, the sources and where possible the models on purpose, and keep generators from seeing each other's output; in converging steps the checker gets a different window (the item and its sources, not the author's reasoning), a different model where possible, or a check by code against the source; the person is the most independent check in the process.

## K10. A separate window suits work whose pieces do not depend on each other. Work whose pieces depend on each other needs one window, or one owner per piece and a shared written record of decisions.
Strength: moderate (practitioner reports and one comparison).
Evidence:
- [page:anthropic-com-research-multiagent-systems] «insofar as they are able to treat other agents as tool invocations» «coordination gets much more difficult»
- [page:cognition-ai-blog-dont-build-multi-agents] «Actions carry implicit decisions, and conflicting decisions carry bad results» «Share context, and share full agent traces, not just individual messages»
- [page:anthropic-com-research-components-of-agent-memory] «because agents had overwritten one another»
- [arxiv:2606.29718] «Context isolation using sub-agent calls is highly model-dependent»
- [loop1:multi-agent-research-system] «game of telephone»
Design consequence: collectors, generators and evaluators each work in their own window and hand back references; a builder owns one option from start to finish; execution runs as one thread per piece of work, against the written decision.

---

## Open or weak points
1. Length or competition: the newest study that blames competition alone used models of 0.5B to 3B parameters; the study that blames length used larger ones. Unresolved for current large models.
2. A fresh window for the checker: in the one re-analysis found, fresh-window review by the same model was not significantly better than same-window review; the clear gain came from adding a second, different model.
3. Reminders were tested on small open models; restarting off-course runs rests on one study plus one recommendation.
4. Giving sub-tasks their own window was the best method for one model and the worst for another.
5. Repeated compaction over a long run is almost never measured.
6. Many of the 2026 sources are single-author preprints that have not been peer reviewed (2606.22528, 2602.11619, 2603.25764, 2606.26185, 2610.01471, 2611.04169, 2609.33044, 2606.13685, 2602.19008, 2607.13918).
7. No source tests a workflow shaped like this one. The mapping onto the diagram is this loop's own step.

## First-hand observation (not a study)
This working session was compacted once while this loop was starting. What carried over was what had been written to files and the summary; the loaded tool definitions did not carry over and had to be loaded again.
