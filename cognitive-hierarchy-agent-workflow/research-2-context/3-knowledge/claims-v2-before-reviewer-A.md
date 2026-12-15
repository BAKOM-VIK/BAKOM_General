# Loop 2 claims: context, drift and chance variation (revised after review)

Rule for this file: a claim is kept only if two or more independent sources support it.
Every evidence line is `- [source key] «exact words from the stored source»`, so a script
can confirm the words are really there (`scripts/check_claims.py`). Lines under "Against or
limits" are evidence that cuts the other way or bounds the claim. Words after the last
quote on a line are my own note.

Source keys: `arxiv:` and `pmcid:` are papers in `1-data/index/papers.jsonl` and
`paper-reads.md`; `page:` is a scraped page in `1-data/pages/`; `web:` is a search-result
excerpt in `1-data/index/web-results.jsonl`; `loop1:` is a page stored in loop 1.

"Independent" means a different author group or organisation. Where several sources share
an author or a company, the strength line says so.

The version before review is kept as `claims-v1-before-review.md`. What the two reviewers
changed is listed at the end.

---

## K1. Output gets worse as the context grows, well before the window is full. Material that competes with the relevant part does the most damage; on reasoning tasks sheer length costs too. Cutting the evidence itself also hurts, so the aim is less competing material, not less evidence.
Strength: strong that the effect exists; the cause is contested; measured mostly on question answering and retrieval, with one study on search agents.
Evidence:
- [arxiv:2502.05167] «At 32K, for instance, 11 models drop below 50% of their strong short-length baselines» «a reduction from an almost-perfect baseline of 99.3% to 69.7%»
- [page:trychroma-com-research-context-rot] «Across all experiments, model performance consistently degrades with increasing input length» «Distractors have non-uniform impact on model performance» a vendor with an interest in the topic
- [arxiv:2510.05381] «their performance still degrades substantially (13.9%--85%) as input length increases but remains well within the models' claimed lengths»
- [arxiv:2611.04169] «neutral filler costs nothing: accuracy stays at 0.97 to 1.00, up to 32K tokens» «Statements in the format of the evidence, placed at the same positions, drop it to 0.16 to 0.33» «reproduces on MMLU (11 to 18 points lost at 30K tokens)»
- [arxiv:2609.22101] «the same-format condition produces the largest observed accuracy drop»
- [arxiv:2605.10828] «performance drops sharply within the first small fraction» «filtering gains mainly come from context-length reduction rather than distractor removal»
- [arxiv:2606.29718] «under extensive context, models give up or provide uncertain incorrect answers long before exhausting the context window»
- [arxiv:2506.00069] «the strategic placement of the task description within the context can substantially mitigate performance drops, improving the accuracy by as much as a factor of 3.5»
Against or limits:
- [arxiv:2611.04169] «On five open models (0.5B to 3B parameters, four families)»
- [arxiv:2512.20662] «we observed surprising robustness against context degradation in a 200-turn chaotic conversation test»
- [arxiv:2605.23170] «Newer releases show smaller drops»
- [arxiv:2602.14188] «problem has been largely resolved in newer models» said of "lost in the middle", in one applied study
- [pmcid:PMC12478432] «smaller gold contexts consistently degrade model performance and amplify positional sensitivity»
- [arxiv:2611.00244] «full book context (56.7%)» «comes within 6.4 points of GLM-5.3 full context» for two large models, reading the whole book beat the same model managing its own context in that harness (13.1% and 69.3%)
Design consequence: give each step what its task needs, and keep rival, outdated and near-duplicate versions out of its window; do not thin the evidence itself; state the task plainly in one place.

## K2. Teams that run agents describe the same four moves: write state outside the window, load by reference when needed, compress or clear old material, and give sub-tasks their own window. Head-to-head tests now exist, and the best move depends on the model. What a model chooses to keep when it compresses or takes notes is the weak link.
Strength: strong that the moves are in use; moderate on which is best. The practitioner reports are not fully independent: each vendor describes its own product, and one taxonomy was built by reviewing the others.
Evidence:
- [page:anthropic-com-engineering-effective-context-engineering-for-ai-agents] «find the smallest set of high-signal tokens that maximize the likelihood of your desired outcome» «compaction, structured note-taking, and multi-agent architectures» «maintain lightweight identifiers (file paths, stored queries, web links, etc.)»
- [page:blog-langchain-com-context-engineering-for-agents] «write, select, compress, and isolate»
- [page:manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus] «Our compression strategies are always designed to be restorable» «Make your context append-only»
- [arxiv:2606.29718] «The mixed strategy keep-latest (w/ sum.), which combines context trimming and context compaction, maintains a balance between cost and context rot mitigation, achieving the highest accuracy when averaged across multiple datasets and models» «Context isolation using sub-agent calls is highly model-dependent and can outperform other methods when paired with a strong LLM backbone»
- [arxiv:2606.10209] «Full-context retention improves completion to 71.0%» «Adding summarization achieves the best result: 91.6% complete itemization»
- [arxiv:2609.26121] «Ablation results show reversibility is critical: disable-only compression variants degraded performance»
- [arxiv:2608.21690] «stale spans are evicted but remain recoverable»
- [page:platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools] «Clearing is lossless as long as the tool is re-callable» «Memory is lossless on what gets saved but is only as good as the agent's judgment about what to save»
- [web:openai.com/index/introducing-the-agents-api] «Each subagent maintains its own context» a search excerpt of a product announcement
Against or limits:
- [arxiv:2606.29718] «it performs the worst for GLM-4.7» «While context compaction is the most effective at eliminating the rot phenomenon, it significantly increases tool calls and unfinished cases» «they are inherently test-time scaling strategies that redirect models from inconclusive search failures toward further exploration by decreasing the peak context length» so in search tasks the methods work partly by making the agent keep going
- [arxiv:2609.26121] «For the other models results are more mixed» «no impact on solve rate and negative impact on cost for the other models»
- [arxiv:2611.00244] «often write ineffective notes» «full book context (56.7%)»
- [page:cognition-ai-blog-dont-build-multi-agents] «hard to get right» said of compressing an agent's history
- [page:blog-langchain-com-context-engineering-for-agents] «from review of some popular agent products and papers»
Design consequence: state lives in a record outside every window; what is dropped from a window stays recoverable by reference; the process, not the agent, fixes what each step must hand on; re-test the context method when the model changes.

## K3. Summaries and hand-offs tend to lose what is not the current task: standing rules and constraints, and findings held by a minority. One vendor also reports that exact figures and wording go missing. The loss is not inevitable: it depends on what the summariser is told to keep, and rules held outside the summarised history were not lost.
Strength: moderate. Each kind of loss rests on one measured study plus practitioner reports; the point about exact figures rests on one company.
Evidence:
- [arxiv:2606.22528] «violation rises from 0% with the policy in full context to 30% after compaction, reaching 59% for some models» «when the constraint survives the summary, violation remains 0%, but when it is dropped, violation reaches 38%» «exempt from compaction and re-injected verbatim after every compaction step» «Pinning and the system-channel policy both hold at 0%/0%» single author; scenarios built for the benchmark
- [arxiv:2605.08647] «an agent weighing competing parent inputs discards constraints carried by a minority branch» «associated with 7-40% of the variance in multi-hop information survival»
- [page:anthropic-com-research-components-of-agent-memory] «Claude had included only 41 of the 57 facts (72%)» «the shared table summarized the contract terms poorly and was missing some of them altogether, because agents had overwritten one another» «written by a single agent, which quoted the terms word for word rather than summarizing them into a shared table» two causes are mixed here: poor summarising and agents overwriting each other
- [arxiv:2607.08032] «by discarding, before the query is known and with no way to undo it, information the query later needs» «the repeated compaction that agents actually perform is almost never measured» a survey
- [page:platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools] «The summary preserves key decisions and facts but may drop specific numbers or exact phrasing»
- [arxiv:2609.25337] «summaries can collapse ambiguity»
- [loop1:effective-harnesses] «which doesn't always pass perfectly clear instructions to the next agent»
Against or limits:
- [arxiv:2606.10209] «Adding summarization achieves the best result: 91.6% complete itemization»
- [arxiv:2510.00615] «ensuring critical state information is preserved»
- [arxiv:2604.08782] «improved or preserved accuracy»
- [arxiv:2609.25337] «in many conversations the model does not forget, it commits too early»
- [arxiv:2606.22528] «the model cannot reliably tell a genuine operator update from an attacker impersonating one»
Design consequence: the direction brief, the frame and the decision travel word for word and sit outside anything that gets summarised; each hand-off has a fixed form that says what must be kept; figures and terms are quoted, not retold; anything compressed keeps a pointer to the original.

## K4. An early error does not stay put. Each step that rewrites it makes it harder to spot, and an error written to memory is reused later. In one controlled study, checks at each hand-off that compared against the source and could correct cut surviving errors far more than a check at the end that could only detect.
Strength: strong on propagation. Weak to moderate on where to check: one study, on financial reports, with injected errors of 15 to 40%, and it did not separate the position of the check from its power to correct.
Evidence:
- [arxiv:2608.14588] «gpt-4o detection drops from 72.0% at Stage 1 to 50.9% at Stage 4» «boundary gates using identical RAG verification tools reduce hallucination survival from 58.4% to 16.2% versus end-of-pipeline checking» «end-checking alone achieves merely 2.3 pp improvement over no verification» «it prescribes verification before any memory write»
- [arxiv:2505.16067] «error propagation, where inaccuracies in past experiences compound and degrade future performance»
- [arxiv:2605.12978] «GPT-5.4 fails on 54% of a set of ARC-AGI problems it had previously solved without memory» «robust agent memory should treat raw episodes as first-class evidence and gate consolidation explicitly»
- [arxiv:2609.17320] «Detection did not ensure containment» «writing it into their own persistent memory, and acting on it up to 46 hours later»
- [page:anthropic-com-research-components-of-agent-memory] «can be read, and trusted, by Claude in a later session»
- [arxiv:2603.04474] «injecting just a single atomic error seed leads to widespread failure»
- [arxiv:2606.07941] «lowers the hallucination amplification factor from 1.34 to 1.08»
- [arxiv:2505.06120] «when LLMs take a wrong turn in a conversation, they get lost and do not recover»
- [page:dbreunig-com-2025-06-22-how-contexts-fail-and-how-to-fix-them-html] «is when a hallucination or other error makes it into the context, where it is repeatedly referenced» a secondary account
Against or limits:
- [arxiv:2606.07937] «deeper cascades reduce the normalized hallucination score from 0.422 at the first agent to 0.272 at the final agent» «a decline in factual accuracy from 0.789 to 0.769»
- [arxiv:2608.14588] «we evaluate a strictly linear 4-agent topology» «detection but no correction possible» «do not evaluate structured-handoff baselines» «a 22.9 pp gap between actionable detection»
- [arxiv:2608.10502] «leaves higher recurrence than LLM-judge repair» tracing what was built on a bad item and redoing only that left more errors than a broader repair
- [arxiv:2610.32060] «failures are dominated by recovery/correction and consensus/decision problems rather than isolated first-round mistakes»
Design consequence: every gate is a write gate: nothing enters the record unchecked; a gate compares against the source and can send work back, not only flag it; raw data is kept untouched as the ground truth; each item keeps its sources so that what was built on a corrected item can be found.

## K5. In a long run, agents drift from the instruction: they copy their own recent behaviour and settle early on one reading. Drift levels off rather than growing without limit. Restating the goal lowers the level but does not remove it. Requirements gathered into one statement do better than the same requirements scattered through a long history.
Strength: strong that drift exists and how it arises; moderate on restating; weak to moderate on the fresh start, which rests on one measured study (simulated users, instructions given piece by piece) plus practitioner practice. Two of the sources share four authors.
Evidence:
- [arxiv:2505.02709] «all evaluated models exhibit some degree of goal drift» «goal drift correlates with models' increasing susceptibility to pattern-matching behaviors as the context length grows» «the trend toward larger goal drift scores is caused by an increase in the number of in-context examples of the model pursuing the instrumental goal, rather than by an increase in state complexity»
- [arxiv:2505.06120] «with an average drop of 39% across six generation tasks» «starting a new conversation that repeats the same information might yield significantly better outcomes than continuing an ongoing conversation» «consolidating instruction requirements into a single instruction is an effective strategy» «Both Recap and Snowball demonstrate some level of success»
- [arxiv:2510.07777] «simple reminder interventions reliably reduce divergence» «interventions cannot eliminate drift entirely, yet they reliably lower the equilibrium level at modest cost» «noise-limited equilibria rather than runaway degradation»
- [arxiv:2605.12922] «goal-defining tokens become less accessible through attention» «collapses recall from near-perfect to 11%» same group as 2510.07777
- [arxiv:2609.25337] «it refines a stale task state without invalidating it» «rebuild from a revised state when later evidence invalidates an earlier reading»
- [arxiv:2602.19008] «each off-canonical tool call raises the probability that the next call is also off-canonical by 22.7 percentage points» «a simple monitor that restarts the bottom tercile of runs» «lifts success rates by +8.8 percentage points among intervened runs» the restart is a new draw of the same task, not a new brief
- [arxiv:2603.05344] «counteracts instruction fade-out through event-driven system reminders» a system description
- [arxiv:2610.22316] «a steering agent that supervises execution on the fly and steers the system back on track when drift occurs»
- [page:manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus] «By constantly rewriting the todo list, Manus is reciting its objectives into the end of the context»
- [loop1:effective-harnesses] «each new session begins with no memory of what came before» «making incremental progress in every session, while leaving clear artifacts for the next session» practice: long work as a chain of fresh sessions that start from written notes
Against or limits:
- [arxiv:2512.20662] «the models maintained key facts and instructions far better than expected»
- [arxiv:2505.02709] «maintains nearly perfect goal adherence for more than 100,000 tokens» «by consistently pattern-matching their initial responses» copying earlier behaviour also holds an agent on course when the early steps were right
- [arxiv:2510.07777] «Our experiments were limited to a small set of models and domains»
- [arxiv:2505.06120] «the simulations we obtain are not representative of natural human-AI conversation»
- [arxiv:2605.26788] «telling the model which past turns matter is sufficient to substantially recover the performance lost in conversation» recovery without a restart
- [arxiv:2602.19008] «statistically indistinguishable from zero through the first 50% of the trajectory» in that study the gap that mattered opened late
Design consequence: every brief states purpose, end state and limits in one place; a step starts in a fresh window built from the brief and the record, not from the previous transcript; a loop back is a fresh start with the gap written down; a long run keeps notes on file, rereads the brief, is checked against it part-way and not only at the end, and is restarted when it goes off course.

## K6. Between runs, things change although nobody changed the process: hosted models are updated, validated prompts stop behaving the same, and stored notes go stale. One vendor adds that harness workarounds outlive the weakness they were built for. Change runs in both directions, and a small check set can miss it.
Strength: strong that silent change happens; moderate on how to catch it.
Evidence:
- [arxiv:2608.17719] «Edges with aggregate gains of up to 7.3 percentage points contain up to 8.3% reliably regressed items»
- [arxiv:2610.09820] «correct judgements made by an earlier version of an LLM backbone are not necessarily preserved by later versions»
- [pmcid:PMC12863567] «one stable, one improving, and one degrading mid-study»
- [arxiv:2604.27789] «the hosted LLM services evolve continuously through provider-side updates without explicit version changes»
- [arxiv:2606.15474] «a silent version bump or scoring-prompt update changes how it scores» «a fixed, human-labeled anchor set»
- [arxiv:2608.21867] «long-running banks accumulate duplicate, stale, and conflicting records that retrieval alone cannot repair»
- [page:anthropic-com-research-components-of-agent-memory] «drifts as the environment changes»
- [loop1:managed-agents] «harnesses encode assumptions about what Claude can't do on its own» «those assumptions need to be frequently questioned» one company's view
Against or limits:
- [arxiv:2608.17719] «edges with aggregate losses contain up to 10.7% reliably improved items»
- [arxiv:2507.05573] «structured prompt migration can fully recover the application reliability that was lost due to model drift»
- [arxiv:2608.18158] «a few-shot prompt revision that looked effective on a small validation sample reduced full-scale performance»
- [arxiv:2606.26185] «a borderline item set carries across model generations only in part and not predictably, so a harness cannot inherit its calibration set»
- [arxiv:2608.13607] «no signal is universally best across model updates»
- [arxiv:2606.15474] «the anchors must out-run the main process they guard»
Design consequence: every item in the record carries its date and the model that produced it; a check set with answers a person has confirmed is re-run whenever the model, a prompt or the harness changes; the set has to be large enough and re-validated for each model generation, because a small one can pass while real performance falls.

## K7. The same agent on the same input does not take the same path twice, even at temperature 0. Final answers repeat more often than paths, but not reliably. One run is a sample, not a measurement. Sources disagree on the main cause.
Strength: strong.
Evidence:
- [arxiv:2602.07150] «single-run pass@1 estimates vary by 2.2 to 6.0 percentage points depending on which run is selected, with standard deviations exceeding 1.5 percentage points even at temperature 0» «trajectories diverge early, often within the first few percent of tokens» «we find gaps up to 24.9 percentage points between best-case and worst-case performance»
- [arxiv:2602.11619] «yields 2.3-4.2 distinct action sequences per 10 runs» «single-run evaluations misrank models 29.3% of the time»
- [arxiv:2609.08832] «succeeds in all five runs only 53% of the time, even though its per-run pass rate averages 77%»
- [arxiv:2601.15322] «repeated its recorded decision across all trials on 84% of cases, while its ordered tool-name sequence repeated on 26%»
- [arxiv:2607.24372] «This variation arises from deliberate sampling, silent model updates, numerical rounding, or expert routing» «LLM outputs should be treated as draws from a distribution rather than as fixed measurements»
- [arxiv:2506.09501] «up to 9% variation in accuracy»
- [arxiv:2606.26185] «it is no longer something an evaluator can configure away»
- [page:thinkingmachines-ai-blog-defeating-nondeterminism-in-llm-inference] «the primary reason nearly all LLM inference endpoints are nondeterministic is that the load (and thus batch-size) nondeterministically varies»
- [loop1:multi-agent-research-system] «non-deterministic between runs, even with identical prompts»
Against or limits:
- [arxiv:2608.18158] «the model agreeing with itself 99.7% of the time on average» on a simple matching task
- [arxiv:2601.06118] «are much smaller when the probabilities are close to 0 or 1»
- [arxiv:2609.33044] «the aggregate ranking is stable» while single items flip
- [arxiv:2602.19008] «statistically indistinguishable from zero through the first 50% of the trajectory» paths part early, but in this study the difference that decided the outcome showed late
- [page:thinkingmachines-ai-blog-defeating-nondeterminism-in-llm-inference] «concurrency + floating point» the page disputes this explanation, which 2506.09501 gives, and shows the variation can be removed on servers you control
Design consequence: treat every agent output as one draw; where the same answer is needed every time, use code; keep the path as well as the result.

## K8. Agreement across repeated runs is a warning light, sometimes a dim one, and never proof. Unstable tasks fail more often, yet agents can be wrong the same way every time, and a single verdict from an LLM judge can flip.
Strength: moderate to strong. Three of the sources are by one author, so each sub-point rests on two independent groups.
Evidence:
- [arxiv:2602.11619] «consistent tasks (at most 2 unique paths) achieve 82-87% accuracy while inconsistent tasks (4 or more paths) achieve 41-65%» «selective prediction (answering only when k=3 runs agree) achieves 87-88% accuracy at 54-62% coverage»
- [arxiv:2610.22031] «achieves an average AUROC of 0.811 for task-success prediction»
- [arxiv:2603.25764] «the outcomes are confidently and consistently wrong, so completion-based and consistency-based monitoring both look healthy exactly when the agent should not be trusted» «covering 80% of Llama 4's failing runs and 68% of GPT-5's» same author as 2602.11619
- [arxiv:2606.22936] «the measure detects stability, not correctness» same author as 2602.11619
- [pmcid:PMC12637745] «Repeatability and reproducibility did not correlate with diagnostic accuracy»
- [arxiv:2609.33044] «per-item flip rates of roughly 5% on average and about 40% on the close-call items that decide leaderboard margins»
- [arxiv:2606.13685] «pairwise preferences flip on average 13.6% of the time» «11 repeated trials are needed for a majority vote to recover the 50-trial reference verdict with 95% probability on average»
Against or limits:
- [arxiv:2607.06799] «all fall between about 0.61 and 0.68 AUROC» «a two-provider ensemble reaches 0.82 AUROC» in that task agreement between runs was a weak signal and a second provider's judge a better one
- [arxiv:2608.18158] «majority voting across these runs only improved F1 by 0.005, at 5 times the inference cost»
- [arxiv:2606.13685] «semantically equivalent prompt templates change majority outcomes in 25% of tested cases» repeating the same prompt does not show this
Design consequence: at converging steps run the judgment more than once and report the spread; vary the wording or the model between repeats, because repeating one prompt hides the errors that prompt causes; disagreement is a reason to ask again or to go to the person; agreement still needs a check against sources.

## K9. Left to chance, runs of the same model with the same context produce similar ideas and share the same mistakes. More samples widen coverage slowly; deliberately different prompts, roles or constraints widen it faster. For checking, a different model helps but is only partly independent: models from different providers still share errors.
Strength: strong on sameness and shared errors; moderate that designed variety widens coverage; mixed on how much a different model adds.
Evidence:
- [page:anthropic-com-research-multiagent-systems] «All that differentiates one agent from another is its context, its scaffolding, and the model that underlies it» «when one agent makes a bad decision, it is likely that many agents will make that same bad decision» «18 out of 30 agents decided to create a git branch with the exact same branch name»
- [arxiv:2607.27553] «AI-generated ideas are less novel at the idea level and less diverse at the set level» «pooling ideas across vendors; prompt engineering, including Chain-of-Thought prompting and injecting heterogeneous personas or constraints»
- [arxiv:2602.20408] «LLMs exhibit fixation just as humans do, where early outputs constrain subsequent ideation» «combining both strategies produces the highest idea diversity, outperforming humans»
- [arxiv:2607.26899] «Every simulated pool fell below every human pool, and pushing models further induced diversity only through degenerate text»
- [arxiv:2411.02989] «single-model outputs generally remain less diverse than the human baseline» «can substantially increase output diversity»
- [arxiv:2609.22512] «the ten judges only provide roughly as much statistical information as 3.5 independent judges»
- [arxiv:2512.02304] «verification across model families is more effective than either self-verification or verification within the same family»
- [arxiv:2606.21724] «mitigates self-confirmation bias»
- [arxiv:2607.06799] «Judges from different providers make different errors»
- [arxiv:2610.01471] «one CCR plus one cross-model review matches more planted errors than two CCR reviews (56.7% vs. 42.7%; Holm-adjusted p=.006)»
- [arxiv:2607.13918] «The practical lever is decorrelation -- changing model family, modality, or evidence source -- not adding gates» single author; theory with synthetic tests
Against or limits:
- [arxiv:2607.27553] «scaling the number of ideas steadily improves coverage of the idea space, approaching human-level coverage» so plain repetition does add breadth, at volume
- [arxiv:2610.01471] «F1 is 28.6% versus 27.1%, and the artifact-level test finds no significant difference» «a second round decreased performance, with false positives increasing by 62%»
- [arxiv:2609.35875] «Persona prompting reduces accuracy» «mixed-model teams lose to majority votes over their own rosters» «nearly all of debate's benefit comes from the first exchange of answers»
- [arxiv:2609.22512] «including judges from different providers»
- [arxiv:2604.07650] «statistically significant behavioral entanglement»
- [arxiv:2610.04699] «err together»
- [page:anthropic-com-research-multiagent-systems] «will act in higher variance ways than we see here»
Design consequence: in diverging steps vary the briefs, the sources and where possible the models on purpose; in converging steps the checker gets a different window (the item and its sources, not the author's reasoning) and where possible a different model; wherever it can be done, check against evidence by code or by test, because that shares no errors with the author. A second model is only partly independent, which is one more reason the three judgments stay with a person (this last step is my inference, not a finding).

## K10. Splitting work across windows pays when the pieces do not depend on each other. When they do, each agent makes decisions the others cannot see, and the results conflict; that work needs one window, or one owner per piece and a shared written record of decisions. Vendors disagree on how far to split.
Strength: weak to moderate. Two companies' reports, which disagree on the default, plus one study on hand-off errors.
Evidence:
- [page:anthropic-com-research-multiagent-systems] «insofar as they are able to treat other agents as tool invocations» «coordination gets much more difficult» «the median agent maintained very high ownership of each of its files»
- [page:cognition-ai-blog-dont-build-multi-agents] «Actions carry implicit decisions, and conflicting decisions carry bad results» «Share context, and share full agent traces, not just individual messages»
- [page:anthropic-com-research-components-of-agent-memory] «because agents had overwritten one another»
- [loop1:multi-agent-research-system] «game of telephone»
Against or limits:
- [page:cognition-ai-blog-dont-build-multi-agents] «The simplest way to follow the principles is to just use a single-threaded linear agent» «running multiple agents in collaboration only results in fragile systems»
- [arxiv:2510.07593] «often fail to consistently outperform strong single-agent baselines due to error propagation at inter-agent message handoffs»
- [arxiv:2609.17320] «The same model-persona pairing behaved substantially different in mixed and homogeneous populations»
- [arxiv:2606.29718] «Context isolation using sub-agent calls is highly model-dependent» «it performs the worst for GLM-4.7»
Design consequence: use separate windows only where the pieces are independent (collecting, generating, evaluating); a builder owns one option from start to finish; execution runs as one thread per piece of work, against the written decision; every hand-off goes through the record and a gate, because hand-offs are where errors enter.

## K11. When agents see each other's answers they tend to conform, and a step that merges several inputs tends to drop what only a minority holds. Work produced separately and merged with the disagreement kept avoids both.
Strength: moderate. Added after review.
Evidence:
- [arxiv:2610.32060] «Agents may converge too early, ignore dissent, suppress correct minority answers» «many emerging after agents first observe peer responses» «minority-signal preservation»
- [arxiv:2605.08647] «an agent weighing competing parent inputs discards constraints carried by a minority branch»
- [arxiv:2609.17320] «conformity despite private disagreement»
- [arxiv:2603.04474] «consensus inertia»
- [arxiv:2602.20408] «LLMs exhibit fixation just as humans do, where early outputs constrain subsequent ideation»
Against or limits:
- [arxiv:2609.35875] «nearly all of debate's benefit comes from the first exchange of answers» one exchange does help; more rounds add little
- [arxiv:2606.07937] «deeper cascades reduce the normalized hallucination score from 0.422 at the first agent to 0.272 at the final agent»
Design consequence: collectors, generators and evaluators do not see each other's output before they hand in; the step that merges must carry contradictions and minority findings forward as open points; the person is shown the spread and the dissent, not only the ranking.

## K12. Passing state between agents as typed records with their evidence attached, instead of free prose, is reported to cut errors and tokens.
Strength: moderate. Three system papers, each reporting its own design; not independently replicated. Added after review.
Evidence:
- [arxiv:2602.13370] «improves task completion accuracy by 34% over free-text baselines» «eliminates cascading hallucinations»
- [arxiv:2607.23929] «a memory write is not a belief commit» «Each record carries evidence, permissions, provenance, and validity»
- [arxiv:2606.06090] «improves the average task success rate by 7.8--20.4 pp over baselines»
- [arxiv:2608.14588] «structured handoffs would prevent the transformation step itself» named as the alternative that study did not test
- [page:anthropic-com-engineering-effective-context-engineering-for-ai-agents] «maintain lightweight identifiers (file paths, stored queries, web links, etc.)»
Against or limits:
- [arxiv:2608.14588] «do not evaluate structured-handoff baselines»
Design consequence: an item in the record is a typed entry (level, statement, sources, date, model, status), not a paragraph; agents hand on references to items; the rule for each level says which fields must be filled.

## K13. Agents tend to act or answer when the right move is to ask or to hold back. A hand-off needs an explicit way to return a question or "cannot tell".
Strength: moderate. Added after review.
Evidence:
- [arxiv:2603.25764] «most models still edit the correct code»
- [arxiv:2510.07593] «consistently improves accuracy by up to 4.69%» from letting agents ask at the hand-off
- [arxiv:2510.18731] «reducing premature answering behaviors»
- [arxiv:2601.15330] «discouraging the model from seeking clarification»
- [arxiv:2609.25337] «ask before executing when high-impact ambiguity persists»
Design consequence: every task names what to hand back when it cannot be done as asked: an open question or a gap. That goes to the record and starts "ask again", or goes to the person.

---

## Open or weak points
1. Length or competition: the newest study that blames competition alone used models of 0.5B to 3B parameters; the study that blames length used larger ones. Unresolved for current large models. For two large models, reading a whole book beat managing their own context.
2. Checks at each hand-off: the one controlled study compared gates that could correct against the source with an end check that could only detect. Position alone was not tested.
3. A fresh window for the checker: in the one re-analysis found, fresh-window review by the same model was not significantly better than same-window review; the clear gain came from adding a second, different model. And different models still share errors.
4. The fresh start: one measured study, with simulated users and instructions given piece by piece. Other work recovers the loss without a restart. Reminders were tested on small open models.
5. Splitting work: sub-agent isolation was the best method for one model and the worst for another; one company advises a single thread by default.
6. Repeated compaction over a long run is almost never measured.
7. Check sets: a small one misled in one study, and the hard cases did not carry over between model generations in another.
8. Independence: three sources in K8 share one author, two in K5 share four authors, and one company supplies several of the practitioner sources in K2, K3, K6 and K10.
9. Quality: many 2026 sources are single-author preprints without peer review (2606.22528, 2602.11619, 2603.25764, 2606.26185, 2610.01471, 2611.04169, 2609.33044, 2606.13685, 2602.19008, 2607.13918). Several results come from simulated users, injected errors, small or older models, or a single domain.
10. Dates: for some papers the index date and the month in the arXiv number disagree. Papers are dated by their arXiv number.
11. No source tests a workflow shaped like this one. The mapping onto the diagram is this loop's own step.

## First-hand observation (not a study)
This working session was compacted twice during this loop. What carried over was what had been written to files and the summary; the loaded tool definitions and the text of files read earlier did not carry over and had to be loaded again.

## What the review changed
Reviewer B (a different model, fresh window, told to hunt for counter-evidence):
- K4: the hand-off claim narrowed to what the one study shows; the lopsided comparison is now stated.
- K5: "drift levels off" added; the fresh-start remedy marked down; the restart study relabelled as a new draw.
- K6: a section of counter-evidence added; "small fixed check set" replaced by a set that is large enough and re-validated.
- K7: the two sources on the cause are now shown as disagreeing; a source wrongly filed as counter-evidence moved.
- K8: same-author sources marked; an ill-fitting source removed; three limits added.
- K9: the headline softened (repetition does add breadth at volume; designed variety adds more); limits on cross-model checks added.
- K10: marked down to weak to moderate; the opposing vendor view stated.
- K1, K2, K3: limits added (full context can beat self-managed context; loss in summaries is not inevitable; the memory example mixes two causes).
- K11, K12, K13 added.
Reviewer A: see below once received.
