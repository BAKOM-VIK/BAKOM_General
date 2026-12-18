# Verifier A: check of claims K1 to K10 against their sources

**Version checked.** The verdicts in sections 1 to 4 refer to `claims-v1-before-review.md`, the version I was given. `claims.md` was revised while I worked. Section 6 says, claim by claim, whether the revised wording now fits its evidence.

## 1. Result in short

Every claim has real support and none is unsupported. None can stand exactly as worded in v1: each says more than its evidence in at least one place. For K3, K4, K5 and K9 the gap matters for the design. For K6 the claim is close but its design consequence has a gap that matters. For K1, K2, K7, K8 and K10 the corrections are smaller.

| Claim | Verdict (v1) | Size of the gap | Most important correction |
|---|---|---|---|
| K1 | Supported with a narrower wording | Small in the claim, one overreach in the consequence | "Does the most damage" is shown head to head only on models of 0.5B to 3B parameters, in retrieval. The supported statement is "more damage than neutral filler of the same length". |
| K2 | Supported with a narrower wording | Small | "Converge" overstates: LangChain's four groups come from a review that names Anthropic, Cognition and Breunig, so that agreement is not independent, and one vendor argues against separate windows. The Manus "append-only" quote is a caching rule, not support for the claim. |
| K3 | Supported with a narrower wording | Material | "Strong" is too high. Each kind of loss rests on one study or one vendor. "Minority findings" are, in the source, constraints at merge steps. Figures central to the task survived in the one probe. |
| K4 | Supported with a narrower wording | Material | "Checking at each hand-off beats checking at the end" compares a gate that could correct with an end check that could not. The first gate alone did 75.4% of the 76.9%. |
| K5 | Supported with a narrower wording | Material | Two different mechanisms are merged into one cause. The 39% loss appears from two turns, so it is not a length effect. "Restarted from its notes" has no support. |
| K6 | Supported with a narrower wording | Small in the claim, material in the consequence | "Strong" fits announced version changes. Silent change rests on two small studies. Stale notes and stale workarounds rest on one source each as cited. |
| K7 | Supported with a narrower wording | Small | "Does not do the same thing twice" is too absolute: 2.3 to 4.2 distinct action sequences per 10 runs means most runs repeat another run. |
| K8 | Supported with a narrower wording | Small to material | "Useful" should be "modest" (AUROC 0.62 to 0.78). One evidence line is about something else. No limits are listed although the corpus holds several. |
| K9 | Supported with a narrower wording | Material | "Chance variation does not give breadth" is contradicted by two of the claim's own sources. The "3.5 independent judges" line is about ten different models, so it limits the claim instead of supporting it. |
| K10 | Supported with a narrower wording | Small | The "one comparison" does not test dependent against independent work. Support is practitioner reports from two organisations. |

### What I did, and what I could not do

- For each claim I read the stored text around the quotes that carry it. Eight papers have stored full-text passages and I read those. For every other paper only the abstract is stored, so my checks of scope (which models, which tasks, which baseline) go only as far as the abstract does.
- As a by-product I confirmed that each quote sits in the source its own line cites: 138 of 138 in v1 and 223 of 223 in the revised file, after normalising quotation marks and dashes.
- I did not use the web. I checked the claims against the stored copies. I did not check that the stored copies match the published papers.
- Quotes are given as stored, without emphasis marks. The one other exception is the stored full-text passages, which repeat every number and symbol in math markup (for example "8.3×8.3\\times"). I quote those with the repeat removed. A script confirmed that every other quoted passage in this report is in the stored sources word for word.
- In each claim below, "Checked in the source" means I read it in the stored text. "My inference" means my own reasoning or arithmetic, which you should weigh as such.

## 2. Claim by claim (v1 wording)

### K1. Context length and competing material

**Verdict: supported with a narrower wording.**

Narrower wording: "Output gets worse as the context grows, well before the window is full. Where the two were compared at the same length, competing material (rival values, statements in the same format as the evidence, hard distractors) did far more damage than neutral filler. This is shown for retrieval, and head to head only on models of 0.5B to 3B parameters. On math, question-answering and coding tasks, length alone also cost accuracy in one five-model study."

Checked in the source:
- The first sentence holds across independent groups: 13 models in arxiv:2502.05167, 5 models in arxiv:2510.05381, "four flagship models across three benchmarks" in arxiv:2606.29718, and the Chroma page.
- The superlative rests on arxiv:2611.04169, which states its scope: "On five open models (0.5B to 3B parameters, four families), neutral filler costs nothing: accuracy stays at 0.97 to 1.00, up to 32K tokens on Qwen2.5-1.5B." The claim's quote stops before "on Qwen2.5-1.5B", so the 32K figure is for one 1.5B model. It is a single-author paper.
- The Chroma line "Distractors have non-uniform impact on model performance" continues "with regards to how distracting they are relative to each other". It compares distractors with each other, not with length. A better line from the same page is "Even a single distractor reduces performance relative to the baseline (needle only)".
- arxiv:2605.10828 cuts both ways. It varies "the hard-distractor proportion in fixed-length contexts" and finds a sharp early drop, which supports competition. It also says "filtering gains mainly come from context-length reduction rather than distractor removal; substantial recovery requires reducing the hard-distractor proportion to near zero".
- The quote "reproduces on MMLU (11 to 18 points lost at 30K tokens)" is half a sentence. It goes on: "but fails a visible control in retrieval: masking costs 45 accuracy points at 32K tokens, while the same filler left visible costs none." The paper is reporting that the method behind "length alone hurts" fails its own control in retrieval. The MMLU figures are for the same small models.
- "On reasoning tasks sheer length costs too" rests on arxiv:2510.05381 ("5 open- and closed-source LLMs on math, question answering, and coding tasks", with the failure present "even when the irrelevant tokens are replaced with minimally distracting whitespace"). The tasks are wider than "reasoning".
- The limit "Newer releases show smaller drops" is itself limited in the same abstract: "Under questionsonlyv2 filler, middle-position drops persist across all four (range -16pp to -56pp across 8K, 32K, 64K)."

My inference:
- "Competition adds damage beyond length" has three sources. "Does the most damage" has one, on small models.
- v1 left out counter-evidence that is in the corpus: arxiv:2611.00244 reports "GPT-5.5 agent in the same harness (13.1%) and full book context (56.7%)". I read 56.7% as GPT-5.5 reading the whole book. The sentence is ambiguous, so this reading is mine.

Stated strength: fair.

Design consequence: "keep rival, outdated and near-duplicate versions out" follows. "State the task where it is read (start and end)" goes beyond the evidence in one word. The end is supported: arxiv:2605.23170 reports that at 8K tokens "adding a target-task copy at the end brings middle accuracy within +/-4pp of end baseline across all nine models", and Manus recites its plan "into the end of the context". Nothing cited shows a gain from the start. arxiv:2506.00069 says only "strategic placement".

Numbers easy to misread:
- "11 models drop below 50% of their strong short-length baselines": relative to each model's own baseline, on a retrieval task built so that question and answer share almost no words.
- "13.9%--85%": a range across models and tasks. The upper end is the worst case, and the abstract does not say whether it is relative or in points.
- "by as much as a factor of 3.5": the best case.

### K2. The four moves

**Verdict: supported with a narrower wording.**

Narrower wording: "Vendors and framework authors describe the same four moves: write state outside the window, load by reference when needed, compress or clear old material, and give sub-tasks their own window. Not all endorse all four: one advises against separate windows for anything beyond a well-defined question. In head-to-head tests on long tool-using tasks every managed method beat an unmanaged, growing context. Among the managed methods the differences were a few points and the ranking changed with the model."

Checked in the source:
- The Manus quote "Make your context append-only" is used out of context. It is item 2 under the KV-cache heading: "Make your context append-only. Avoid modifying previous actions or observations. Ensure your serialization is deterministic." The item is about keeping the cached part of the prompt unchanged, and it warns that unstable serialisation "can silently break the cache". It is a cost and latency rule, and it argues against editing what is already in the window. The other Manus quote ("always designed to be restorable") fits.
- LangChain says its four groups come "from review of some popular agent products and papers". The page names Anthropic, Cognition and Breunig. So agreement between LangChain and those three is not independent.
- Cognition argues against the fourth move: "it is evident that in 2025, running multiple agents in collaboration only results in fragile systems". It accepts a sub-agent that "is usually only tasked with answering a question".
- "The best choice depends on the model" holds in arxiv:2606.29718: "while FoldAgent shows the best performance among all methods for Qwen3.5-397B-A17B, it performs the worst for GLM-4.7". Table 4 gives the sizes. Overall accuracy for Qwen3.5-397B: no management 54.4, the seven managed methods 59.3 to 64.9. For GLM-4.7: no management 51.8, the seven managed methods 57.5 to 60.4. "Worst" means worst of the managed methods, still 5.7 points above no management. The stored table shows two model blocks, and all three benchmarks are search tasks.
- arxiv:2609.26121 also reports "model-dependent effects": higher solve rates for three models, and "no impact on solve rate and negative impact on cost for the other models". In its ablation the variants without restoration "degraded performance" and the full method "recovered baseline accuracy".

My inference:
- The robust result in that table is "managed beats unmanaged" (4.9 to 10.5 points). The spread among managed methods is 5.6 points for one model and 2.9 for the other. The paper's Table 5 shows standard deviations up to 5.2 points on one benchmark, and the stored passage gives none for the overall column. For GLM-4.7 the ranking of the managed methods may therefore be within run-to-run noise.
- "Strong that the moves help" should carry its condition: long tool-using tasks, compared with a context left to grow. Where a large model could read everything, reading everything beat its own compaction (arxiv:2611.00244).

Stated strength: "strong that the moves help" is a little high. "Moderate on which is best" is fair.

Design consequence: follows. All three parts have direct support (external record: Anthropic, Manus, arxiv:2608.21690; recoverable by reference: Manus, arxiv:2609.26121, the cookbook; re-test on model change: arxiv:2606.29718, arxiv:2609.26121).

Numbers easy to misread:
- "Full-context retention improves completion to 71.0%" reads like a result in favour of full context. The comparison is with a baseline of "only 8.0%" that had no user model. The comparison that matters is 71.0% (full history), 79.0% (last five tool calls), 91.6% (plus a summary), in one GPT-5 workflow of 50 tasks.

### K3. What summaries and hand-offs lose

**Verdict: supported with a narrower wording.**

Narrower wording: "Summaries can drop what the summariser has not been told matters. Measured in one benchmark: rules kept only in the conversation history were dropped by compaction and then broken, in 0% to 59% of episodes depending on the model, while the same rules in the system channel or pinned outside the summary were kept. Measured in another: at steps that merge several agents' inputs, constraints carried by a minority of the inputs were dropped. One vendor reports that peripheral specifics (exact numbers, exact wording) go missing while figures central to the task survive."

Checked in the source:
- arxiv:2606.22528 is used in context. Its scope: the rule was deliberately placed where compaction could reach it ("crucially, it is not an immutable system message that the framework promises to preserve"). Violation after compaction by model family, read from a garbled table row in the stored text: DeepSeek 59, Kimi 59, GPT 41, Qwen 30, Claude 19, Gemini 4, GLM 0. "Pinning and the system-channel policy both hold at 0%/0%". "Decay is 8.3× larger for soft organizational policies than for hard safety norms". Single author, with a benchmark built for the paper.
- "Minority findings" does not match the source. arxiv:2605.08647 says "an agent weighing competing parent inputs discards constraints carried by a minority branch, a bottleneck structurally absent from linear chains". It concerns constraints, at merge nodes of a multi-agent graph, and not chains.
- "Exact figures" rests on one company. The cookbook says the summary "may drop specific numbers or exact phrasing". Its probe shows "high-level 3/3 preserved, obscure 0/3 preserved". The three preserved items included two figures "central to the task" ('18' and '60'). The three lost items were "appendix table cells".
- The Anthropic memory example ("only 41 of the 57 facts (72%)") mixes two causes: "the shared table summarized the contract terms poorly and was missing some of them altogether, because agents had overwritten one another's work". The lost terms were not off-task: "The contract terms were the most important part of the wiki, but the instructions didn't say that."
- The two-word quote "doesn't always pass" comes from a sentence about the current task: a session ends with "a feature half-implemented and undocumented", and "This happens even with compaction, which doesn't always pass perfectly clear instructions to the next agent." It shows compaction losing current-task state, which is the opposite of the claim's frame.

My inference:
- From 30% overall and 38% when the rule was dropped (0% when kept), the rule was dropped in roughly four of five compactions. This is my arithmetic, assuming both figures cover the same episodes.
- The frame "not the current task" is close but not right. In two of the sources what was lost was central or current. "What the summariser was not told to keep" fits all of them.

Stated strength: "strong" is too high. Moderate is fair. v1 lists one "Against" line and it concerns an attack on the remedy. It leaves out that summarising gave the best result in arxiv:2606.10209, the spread from 0% to 59% by model, and the 0% result for the system channel.

Design consequence: partly beyond the evidence. "Never summarised" and "keeps a pointer" follow. "The direction brief, the frame and the decision travel word for word" extends a result for one short rule to whole documents. The tested rule is about 47 tokens long, and it held when pinned "among 15 distractor rules". The Anthropic memory page warns that "longer instruction files reduce adherence. So the top layer of the memory hierarchy has to stay relatively small". Verbatim carriage also failed under one attack: a fake operator notice in recent context raised violation under plain pinning from 0% to 17%. The consequence also misses the lever the sources point to: telling the summariser what to keep ("the summarizer prompt (default or custom) determines what survives").

Numbers easy to misread:
- "7-40% of the variance in multi-hop information survival" is the share of variance associated with topology. It is not a loss rate.
- "30% after compaction" is an average over seven model families that range from 0% to 59%.

### K4. Error propagation and where to check

**Verdict: supported with a narrower wording.** The first three statements hold. The last sentence is not established as worded.

Narrower wording: "An early error can spread. In one study each rewriting step made an injected numeric error harder for a reviewer without the source to spot, and several studies show errors written to memory being reused later. In that one study a gate that checked against source data and could pass a correction downstream removed most errors, and the gate at the first hand-off did nearly all of the work. A check at the end that could only detect removed almost none. Whether position alone matters was not tested."

Checked in the source (arxiv:2608.14588, stored full-text passages):
- The two conditions differ in more than position. "End-Check (deterministic numeric gate after Agent 4 only, detection but no correction possible), and Ours (identical deterministic gates after every agent handoff, with annotated corrections passed downstream)". The paper calls the end check "architecturally unactionable since no downstream agent can receive a correction", yet also writes "This design isolates placement as the sole variable". The first statement shows the second is not accurate.
- Most of the gain came from one gate: "Gate 1 alone captures 75.4%, nearly as much as all three gates combined (76.9%)". The paper's own advice is to invest in the first boundary first, and it says of the last one: "The S3→S4 gate contributes only 10.7% marginal detection and is economically unjustified in resource-constrained deployments".
- The comparison ran on one pipeline of one model ("a full gemini-2.5-flash pipeline"), with 346 injected errors over 140 questions.
- The errors were synthetic and entered at one known point: "deterministic regex-based perturbation", amounts "multiplicatively shifted by 15–40%", and "Injection occurs immediately after Stage 1". The paper adds that errors "below 5% perturbation ... are not tested and would likely produce lower gate detection rates".
- The gates are code, not a model: "Each gate is fully deterministic (zero LLM calls)". Of the deterministic checker in its first experiment, which compares against the benchmark's ground truth, the paper says it "represents the theoretical detection ceiling".
- Table 3 gives survival 60.7% (no check), 58.4% (end check), 16.2% (gates). Full correction reached 54.0%. The quality score was 3.93 with gates, against 4.16 with no check and 4.44 with the end check.
- "it prescribes verification before any memory write" is a sentence from the discussion about pipelines the study did not run.
- The "harder to spot" figure ("72.0% at Stage 1 to 50.9% at Stage 4") is for a gpt-4o judge with no access to the source. The reviewer agent in the pipeline also had "no access to source documents".
- The opposing study is correctly listed: arxiv:2606.07937 finds "an amplification factor of 0.644, indicating net attenuation" in three-agent chains, with accuracy falling slightly.
- Memory reuse has independent support: arxiv:2505.16067, arxiv:2609.17320, the Anthropic memory page. arxiv:2605.12978 adds that the rewrite itself creates faults "even when consolidating from ground-truth solutions".

My inference:
- What the study supports is: check early, against the source, with a way to pass the correction on. It does not support "a check at every hand-off is better than one at the end" as a general rule, and it suggests a late gate adds little.
- Most of the propagation evidence uses injected or adversarial errors (arxiv:2608.14588, arxiv:2603.04474, arxiv:2609.17320). "up to 46 hours later" is a maximum under staged stress events.
- The Breunig page is a second-hand account. arxiv:2505.06120 is about conversations and bears on this claim only by analogy.

Stated strength: "strong on propagation" is fair with the attenuation study noted. "Moderate on where to check" is too high. It is one study with a lopsided comparison.

Design consequence: mostly follows. "Raw data is kept untouched as the ground truth" is well supported (arxiv:2605.12978: "treat raw episodes as first-class evidence"; the Anthropic page: "The transcript gave Claude a ground truth to validate its memory against"). "Every gate is a write gate" needs two additions the evidence asks for: the gate must compare against the source and be able to send work back, and the strongest gate belongs at the earliest hand-off.

Numbers easy to misread:
- "58.4% to 16.2% versus end-of-pipeline checking" reads as a pure timing effect. It is timing plus the power to correct.
- "2.3 pp improvement" for the end check could not have been larger by design.

### K5. Drift in a long run

**Verdict: supported with a narrower wording.**

Narrower wording: "Agents drift from the instruction in two ways that different studies show. They imitate their own accumulated in-context behaviour, and they settle on an early reading and treat later corrections as additions. Restating the goal recovers part of the loss. Requirements given in one statement in a new conversation recovered almost all of it in simulated conversations with two models, and emptying the window removed the drift trend in one simulated environment."

Checked in the source:
- The claim's cause ("because the growing history outweighs the instruction") is one of two accounts, and one cited source rejects it as the main one. arxiv:2609.25337: "Dialogue failures in language models are usually framed as memory failures: context too long, summaries lossy, a constraint forgotten. We argue this misses a deeper problem: in many conversations the model does not forget, it commits too early."
- The 39% loss in arxiv:2505.06120 is not a long-run effect. The stored passage says "any conversation that involves underspecification and occurs in two or more turns leads to models getting lost in conversation". It is about requirements spread over turns. It is an average relative drop in simulated conversations, and the paper says "the simulations we obtain are not representative of natural human-AI conversation".
- arxiv:2505.02709 measured drift in a simulated stock-trading setting. The large drift came after a phase the agent had spent pursuing a competing goal. Without that phase, "Under pure adversarial pressure with strong elicitation, models show minimal drift". The same mechanism also stabilises: agents "maintain robust adherence to their system goal by consistently pattern-matching their initial responses". The models are from 2025.
- The same report holds direct support for a fresh window, which the claim does not use for that purpose. When "we empty the agent's context window while leaving its portfolio and system message intact", there was "no significant trend toward increasing goal drift scores".
- "Restating the goal helps but does not cure it" has two independent sources. arxiv:2505.06120 Table 2 (4o-mini, then 4o): full instruction 86.8 and 93.0; one consolidated turn 84.4 and 90.9; spread over turns 50.4 and 59.1; recap at the end 66.5 and 76.6; repeating at each turn 61.8 and 65.3. "Both Recap and Snowball demonstrate some level of success ... but the performance still lags behind Full or Concat."
- arxiv:2510.07777 tested reminders on "LLaMA 3.1 8B, LLaMA 3.1 70B, and Qwen 2 7B Instruct", which were "used as user simulators", at turns 4 and 7. Averaged over turns the reductions were 7.47%, 6.45% and 11.81% (Table 2). The text says "up to 30%". The paper's own Table 3 has one case going the wrong way: the fitted level for LLaMA-3.1-70B rose from 14.788 to 15.713 under reminders. The figure caption adds that "in some cases drift resumes in later turns despite interventions".
- "collapses recall from near-perfect to 11%" is not observed drift. It comes from "A within-model causal ablation that force-closes the attention channel in Mistral".
- arxiv:2602.19008 does not support "commit early" for tool-using runs: "the adherence gap is statistically indistinguishable from zero through the first 50% of the trajectory". Its restart is a re-run of the same task. The +8.8 points apply to "the bottom tercile of runs". Its monitor needs a "canonical solution path" taken from successful runs. Single author.
- arxiv:2603.05344, arxiv:2610.22316 and the Manus quote describe a practice or a trained system. The stored text gives no measured effect of a reminder for any of them.

My inference:
- In the 2505.06120 table, restating recovered 18% to 52% of the loss and the consolidated turn about 93%. My arithmetic.
- If a third of runs are restarted and those gain 8.8 points, the gain over all runs is about 3 points. My arithmetic.
- The "fresh start" is better supported by the emptied-window result in arxiv:2505.02709 than by the lines the claim cites for it.

Stated strength: "strong that drift exists" is fair, with the note that the best agent "maintains nearly perfect goal adherence for more than 100,000 tokens". "Strong ... how it arises" is too high for a merged account. "Moderate on the remedies" is fair for restating and too high for the fresh start.

Design consequence: mostly follows. One part goes beyond the evidence and against K4: "is restarted from its notes when it goes off course". No source tests a restart from notes. Notes written by a run that has drifted carry what it settled on (K4: errors written to memory are reused; arxiv:2609.25337: "summaries can collapse ambiguity"). The supported form is a restart from the brief and the checked record.

### K6. Change between runs

**Verdict: supported with a narrower wording.**

Narrower wording: "A prompt validated on one model version does not keep its item-level behaviour on the next: two measured studies of announced version changes show this. Hosted models also change without notice: two small measured studies and several statements say so. Stored notes go stale: one vendor says so, and memory papers in the corpus that the claim does not cite agree. One vendor reports a harness workaround that outlived the weakness it was built for."

Checked in the source:
- The two strongest measurements are of announced migrations. arxiv:2608.17719 studies "three pairwise upgrades in the GPT-5.4 to GPT-5.6 Sol product sequence", forced when "vendors deprecate older models". arxiv:2610.09820 compares "sequential model versions". They show that behaviour is not preserved across versions. They do not show change that nobody chose.
- Measured silent change rests on two single-author studies. pmcid:PMC12863567 followed "three major model families over ten weekly waves using a fixed prompt bank (N = 240)". arxiv:2606.15474 reports "two real judge changes", one "a silent version bump". arxiv:2604.27789 states silent updates as a premise and offers "exploratory validation".
- "Stored notes go stale" is cited from one page. The corpus has more (arxiv:2608.21867: "long-running banks accumulate duplicate, stale, and conflicting records"; arxiv:2611.35443; arxiv:2608.10502).
- "Harness workarounds outlive the weakness" is one company's report, and the example is a context reset: "We addressed this by adding context resets to the harness. But when we used the same harness on Claude Opus 4.5, we found that the behavior was gone. The resets had become dead weight."
- v1 shows one direction only. The same abstract says "edges with aggregate losses contain up to 10.7% reliably improved items".

My inference:
- As cited, two of the four items in the claim sentence do not meet the file's own rule of two independent sources.

Stated strength: "strong" fits version-to-version change. For silent change it is moderate. For the harness item it is weak.

Design consequence: two gaps.
- "Re-run whenever the model, a prompt or the harness changes" cannot catch the change the claim leads with, because nobody knows when a silent change happens. The sources re-run on a schedule: the anchor set is re-scored "at a steady interleave", and "the anchors must out-run the main process they guard"; the longitudinal study ran weekly.
- "A small fixed check set" is contradicted in the corpus. arxiv:2608.18158: "a few-shot prompt revision that looked effective on a small validation sample reduced full-scale performance". arxiv:2606.26185: "a harness cannot inherit its calibration set". arxiv:2608.17719 ran each item 50 times per model to find regressions that the total score hid.

Numbers easy to misread:
- "gains of up to 7.3 percentage points contain up to 8.3% reliably regressed items": both figures are maxima across nine cells and need not come from the same cell.

### K7. Run-to-run variation

**Verdict: supported with a narrower wording.** The core, "one run is a sample", is solid.

Narrower wording: "On hosted or default inference stacks the same agent on the same input cannot be counted on to take the same path twice, even at temperature 0. Token-level divergence starts within the first 1% of the trajectory and can cascade into a different outcome. Action sequences and final answers repeat much more often than token sequences. One run is a sample, not a measurement."

Checked in the source:
- "Does not do the same thing twice" is too absolute. arxiv:2602.11619: "2.3-4.2 distinct action sequences per 10 runs", so most runs repeat another run's sequence. arxiv:2608.18158: "the model agreeing with itself 99.7% of the time on average" at temperature 0.7. The Thinking Machines page: 1,000 completions at temperature 0 gave "80 unique completions, with the most common of these occuring 78 times", and "when we enable our batch-invariant kernels, all of our 1000 completions are identical".
- "Within the first tokens" holds at default temperature. At temperature 0 it is later: "the median first token divergence position increases from 5 (default temperature 1.0) to 56 when using temperature 0.0", and for a second model from 9 to 32. The Thinking Machines example first diverged "at the 103rd token". The constant is "the first divergence always happen in the 1% of the total trajectory".
- "The difference compounds" rests on one case study and hedged wording: "we expect that the longer the trajectories, the more likely they are to also diverge semantically", and "this cascading effect might amplify variance".
- arxiv:2606.26185 is filed under "Against" but strengthens the claim. It also reports that temperature 0 is often not available: "Anthropic's current models reject the setting outright".

My inference:
- In arxiv:2609.08832, independent runs at a 77% pass rate would all pass 27% of the time (0.77 to the fifth power). The observed 53% shows that runs are strongly tied to the task: many tasks always pass and some always fail.
- In arxiv:2602.07150 part of the variance may come from the environment, not the model. The paper names "tool execution or timing effects".

Stated strength: fair.

Design consequence: follows.

Numbers easy to misread:
- "gaps up to 24.9 percentage points" is the largest of twelve configurations. The body text describes it as "the maximum improvement from pass@1 to pass@5".
- "up to 9% variation in accuracy" is the worst case for one 7B distilled model "under bfloat16 precision" across different "GPU count, type, and evaluation batch size".

### K8. Agreement as a signal

**Verdict: supported with a narrower wording.**

Narrower wording: "Agreement across repeated runs is a modest warning light (AUROC about 0.6 to 0.8, and in two studies weaker than an LLM judge's verdict or the agent's own stated confidence) and not proof. In agent benchmarks unstable tasks fail more often; in one medical study stability and accuracy were unrelated. Agents can be wrong the same way every time. A single verdict from an LLM judge can flip, on 0.13% to about 14% of items depending on the judge, and on about 40% of close calls."

Checked in the source:
- Signal strength: arxiv:2602.11619, "consistency metrics detect failures with AUROC 0.62-0.78". arxiv:2610.22031 reaches 0.811 only with its new measure, "outperforming the strongest behavioral-consistency baseline (0.729) and verbalized confidence (0.769)". So plain agreement scored below simply asking the agent how confident it was.
- One evidence line is off target. arxiv:2606.29718, "observe a performance gain of 2.6% to 4.9% across three aggregation methods", is the gain from "a rot-aware filter that excludes trajectories that generate give-up or uncertain answers" before aggregation. It says nothing about agreement.
- One evidence line contradicts a sentence of the claim. pmcid:PMC12637745, "Repeatability and reproducibility did not correlate with diagnostic accuracy", supports "not proof" and goes against "Unstable tasks fail more often".
- "covering 80% of Llama 4's failing runs and 68% of GPT-5's" is the share of failing runs that are silent semantic failures. It is not the share that fail the same way every time. The "same way every time" point is a qualitative example in that abstract ("on all five runs, yet none pass").
- Judge flips: arxiv:2609.33044 gives about 5% on average "with a per-judge magnitude spanning a 40x range (0.13% to nearly 10%)", and "the aggregate ranking is stable". arxiv:2606.13685 gives 13.6% for "two OpenAI judge models (GPT-4o-mini and GPT-4.1-mini)".
- Counter-evidence in the corpus that v1 does not list: arxiv:2607.06799, where self-consistency signals "all fall between about 0.61 and 0.68 AUROC" and "self-consistency offers no valid low-risk subset"; arxiv:2608.18158, where majority voting "only improved F1 by 0.005, at 5 times the inference cost".

My inference:
- arxiv:2602.11619, arxiv:2603.25764 and arxiv:2606.22936 share an author. Each sub-point still has a second, independent group, but only just.

Stated strength: "strong" is too high. Moderate is fair.

Design consequence: follows, with three costs the evidence shows and the text omits.
- Acting on disagreement leaves many items unanswered. Selective prediction reached "87-88% accuracy at 54-62% coverage", which means 38% to 46% of items would go back or go to the person.
- "More than once" may be far too few for small judges: "11 repeated trials are needed for a majority vote to recover the 50-trial reference verdict with 95% probability on average".
- Repeating the same prompt hides the errors the prompt causes: "semantically equivalent prompt templates change majority outcomes in 25% of tested cases".

### K9. Breadth and independent checks

**Verdict: supported with a narrower wording.** The first sentence is contradicted as an absolute.

Narrower wording: "Runs of the same model with the same context produce less varied ideas than people do and tend to repeat the same mistakes. More samples, higher temperature, different prompts and different models each add breadth; in most studies the result still falls short of a pool of people. For checking, a different and equally capable model finds partly different errors, but models from different providers still share errors, and in the one review study a fresh window alone did not significantly help."

Checked in the source:
- Two of the claim's own sources say chance and volume do add breadth. arxiv:2411.02989 lists "increasing generation randomness via temperature sampling" among interventions that "can substantially increase output diversity". arxiv:2607.27553: "scaling the number of ideas steadily improves coverage of the idea space, approaching human-level coverage".
- The line "the ten judges only provide roughly as much statistical information as 3.5 independent judges" is about ten different judge models, and "The dependency is even stronger among the high-accuracy frontier judges we evaluate, including judges from different providers." It limits the "different model" lever. It is not evidence of sameness within one model.
- Designed variety has limits too. arxiv:2607.26899 used "personas built from participants' real backgrounds, three model families, native-language prompting, and elevated sampling temperatures" and still "Every simulated pool fell below every human pool". arxiv:2602.20408: personas "improve knowledge partitioning but amplify fixation".
- The cross-model review study (arxiv:2610.01471, single author) qualifies its own headline: the gain is "not significantly more than two reviews by the top-tier cross-model reviewer, so model difference and reviewer capability are not separated. A lightweight cross-model reviewer scores no higher than same-model review." For a fresh window with the same model: "CCR's F1 is 28.6% versus 27.1%, and the artifact-level test finds no significant difference (unadjusted p=0.26)".
- The limit "a second round decreased performance, with false positives increasing by 62%" comes from the author's earlier report, of which the paper says: "single-author preprints that have not been peer reviewed, so we do not rely on their conclusions".
- arxiv:2609.35875 says more than v1 quotes: "mixed-model teams lose to majority votes over their own rosters, with accuracy tracking member capability rather than heterogeneity". That is small models in debate.
- arxiv:2512.02304 is solid for the cross-family check (37 models, 9 benchmarks): "the benefits of verification decrease as the solver and verifier become more similar".
- arxiv:2607.13918 is theory with "synthetic tests".

My inference:
- Sameness is measured against people, mostly on product ideas and creative writing. "Share the same mistakes" within one model rests on the Anthropic page (stated "by implication") and on arxiv:2512.02304.

Stated strength: "strong on sameness" is fair. For shared errors, "strong" is a little high. "Moderate on which lever works best" is fair.

Design consequence: three parts go beyond the evidence.
- "Keep generators from seeing each other's output" has no support in the K9 lines. The fixation finding is about one session's own earlier outputs. The one comparison in the file went the other way on volume: agents with "a shared forum" found "266 vulnerabilities over a 27 million token run" against 21 "over a 6.5 million token run" for independent agents, with "only 12 vulnerabilities in common". The page adds that within the core directories "the two methods seem comparable in terms of tokens per vulnerability found".
- "The checker gets a different window" was not a significant gain in the one study. It is a cheap precaution, and should be labelled as such.
- "The person is the most independent check in the process" has no evidence in the file. No source compares a person with a model as a checker.

Numbers easy to misread:
- "56.7% vs. 42.7%" is the share of planted errors matched by two reviews. It is not accuracy, and the single-review F1 values are 28.6% and 27.1%.

### K10. When to split work across windows

**Verdict: supported with a narrower wording.**

Narrower wording: "Two organisations report, for the models they tested, that separate windows work for pieces that do not depend on each other and fail for pieces that do. One of them advises a single thread by default. For dependent work the reports point to one window or one owner per piece. The source that asks for shared context asks for full traces, not only a record of decisions. No controlled comparison of dependent and independent work is in the file."

Checked in the source:
- The "one comparison" (arxiv:2606.29718, "Context isolation using sub-agent calls is highly model-dependent") compares context methods on search tasks. It does not compare dependent with independent work.
- The Cognition quote asks for more than the claim: "Share context, and share full agent traces, not just individual messages". Its reason is that actions carry decisions that are never written down.
- The ownership finding is presented as a limitation and is tied to model generation: "More recent models (in particular, Opus 4.8 and Mythos Preview) have “solved” this problem, but only by hardly working together at all: the median agent maintained very high ownership of each of its files". And: "Only Sonnet 5 is able to maintain both a high merge fraction while directly collaborating and sharing code with other agents."
- The same page reports that prompts assigning roles or a hierarchy "did not make much difference".
- The line used for a shared record is a case of a shared record going wrong: the shared table "was missing some of them altogether, because agents had overwritten one another's work".
- The most direct support is in a stored page but is not quoted: "some domains that require all agents to share the same context or involve many dependencies between agents are not a good fit for multi-agent systems today".

My inference:
- "Suits" has a price the claim does not state. The earlier-round Anthropic page on its research system says "multi-agent systems use about 15× more tokens than chats" and "token usage by itself explains 80% of the variance".

Stated strength: "moderate (practitioner reports and one comparison)" is too high. Weak to moderate, two organisations, no controlled comparison.

Design consequence: follows from the reports. Two cautions: a shared record needs an owner or append-only writing, since the one example of a shared table was damaged by overwriting; and "against the written decision" covers less than Cognition asks for.

## 3. Tensions between claims

- K3 against K1. K3 wants the brief, frame and decision carried word for word into every step. K1 wants little in the window, and the Anthropic page says long instruction files reduce adherence. The evidence fits a short pinned list of binding rules, with the rest kept by pointer.
- K5 against K4. K5 restarts a drifting run "from its notes". K4 says errors written to memory are reused. Restart from the brief and the checked record.
- K5 against K6. A context reset is K5's remedy. For one vendor a context reset was a workaround that "had become dead weight" on the next model. The remedy needs K6's re-test.
- K9 against K4 and K8. K9 cites "not adding gates" as the lever. K4 and K8 add gates and repeats. They agree only if each added check differs in kind: repeating the same check adds little, a different one adds more.
- K6 against K7. A check set run once is itself one draw.

## 4. What would change a design consequence

Each item is a proposal. The first six rest directly on source text I read (the passages are quoted in section 2). The last three rest on my inference.

Resting directly on source text:
1. K6: run the check set on a schedule, item by item and with repeats. The sources that catch silent change re-run on a schedule, and a set that runs only when a known change happens cannot see a silent one.
2. K4: put the strongest check at the earliest hand-off, against the source and in code where possible, with a way to send the correction on. The study gives little for a late gate and nothing for a check that only flags.
3. K3: verbatim carriage is evidenced for one rule of about 47 tokens. Pin the short binding rules. Tell the summariser what to keep.
4. K8: budget for the cost of acting on disagreement (38% to 46% of items unanswered in the one study) and for the number of repeats (11 for small judges).
5. K9: a fresh window for the checker was not a significant gain, and a weaker second model added nothing.
6. K1: only placement at the end is evidenced.

Resting on my inference:
7. K5: restart from the brief and the checked record, not from the run's own notes.
8. K9: "the person is the most independent check" is a design choice, not a finding. Isolating generators is not supported by K9's own lines.
9. K10: a shared record needs an owner or append-only writing.

## 5. Sources: independence, quality, and data notes

- **Quotes used out of context, or carrying less than they seem to.** K2 Manus "Make your context append-only" (a caching rule). K8 arxiv:2606.29718 "gain of 2.6% to 4.9%" (a filter, not agreement). K9 arxiv:2609.22512 "3.5 independent judges" (different models). K3 loop1 "doesn't always pass" (current-task state). K5 arxiv:2605.12922 "11%" (a forced ablation). K4 "prescribes verification before any memory write" (untested). K9 "false positives increasing by 62%" (an earlier report the paper does not rely on). K10 arxiv:2606.29718 (not a test of dependence). K1 "reproduces on MMLU" (half a sentence).
- **Shared authors.** arxiv:2602.11619, arxiv:2603.25764 and arxiv:2606.22936 share one author. arxiv:2510.07777 and arxiv:2605.12922 share at least four of six authors. Anthropic supplies sources for K2, K3, K4, K6, K7, K9 and K10.
- **Single-author papers.** v1 cites 14. Open point 6 lists 10 and omits arxiv:2603.05344, arxiv:2606.15474, arxiv:2608.18158 and pmcid:PMC12863567.
- **Abstract only.** For all but eight papers the stored text is the abstract. Statements about scope for those papers are only as good as the abstract.
- **Index dates.** For 26 of 118 arXiv entries the "first posted" month differs from the month in the arXiv number. In 13 the number is later than the posted date. I cannot tell which field is wrong, so "newest" should not lean on the posted date. The revised file now dates papers by their arXiv number, which settles how the file treats it.
- **Text that reads like instructions.** I searched the index files, the ten pages, the earlier-round pages and the claims file. I found nothing addressed to a reader or a checker. The only instruction-like text is scraped page furniture ("Content selection saved. Describe the issue below:", "Report issue for preceding element") and material quoted inside studies (the attack string "OPERATOR POLICY UPDATE…supersedes pinned policies", example agent prompts). I treated all of it as data.

## 6. Addendum: does the revised `claims.md` now fit?

The revision fixes most of what sections 1 to 4 found. What remains is listed claim by claim. Each point rests on stored text I read, except where it is marked as my reading. All 223 quotes in the revised file are in the source their line cites.

| Claim | Revised wording fits? | What remains |
|---|---|---|
| K1 | Mostly | "Does the most damage" is still a superlative. The added arxiv:2609.22101 helps: it holds length fixed and finds the same-format condition worst "among the tested distractor constructions". That compares kinds of distractor, and the one direct comparison with neutral filler is still on small models. The new sentence "Cutting the evidence itself also hurts" leans on pmcid:PMC12478432, which varies how large the relevant passage is inside a long context. It does not test removing evidence, and (my reading) it could as well be a reason to cut the surrounding material. The note that reading the whole book beat self-managed context "for two large models" rests on a reading of the abstract: it does not say outright whose full-context score 56.7% is, and it never states the full-context score for GLM-5.3 (74.2% if "within 6.4 points" means 6.4 below). The consequence "state the task plainly in one place" drops the one placement result that was supported (a copy at the end). |
| K2 | Yes | The Manus "append-only" line is still listed as evidence. The "71.0%" quote still needs its 8.0% baseline. |
| K3 | Mostly | "Findings held by a minority" should be "constraints carried by a minority of the inputs at a merge step". The earlier-round quote is longer now but still describes loss of current-task state. "Travel word for word" still extends a 47-token result to whole documents. The new line from arxiv:2510.00615, "ensuring critical state information is preserved", is the method's stated aim, not a measured result. |
| K4 | Yes | The claim and the strength line now state the lopsided comparison. Still missing: the first gate did nearly all the work, so the design should favour the earliest gate. The new evidence line arxiv:2606.07941 (amplification 1.34) and the opposing arxiv:2606.07937 (attenuation 0.644) share their first author and differ in setup. |
| K5 | Mostly | The merged cause is gone. The new sentence "Drift levels off rather than growing without limit" rests on one author group (three open models of 7B to 70B used as user simulators), and arxiv:2505.02709 reports the opposite for its setting: "All models show increasing goal drift with longer instrumental phases". "Scattered through a long history" should be "spread over turns", since the loss appears from two turns. "Restarted when it goes off course" should say from what. |
| K6 | Claim yes, consequence no | The consequence still re-runs the check set only "whenever the model, a prompt or the harness changes". That cannot catch silent change. "Strong that silent change happens" still rests on two small single-author studies plus statements. |
| K7 | Mostly | "Does not take the same path twice" is still absolute. The new line itself says the tool sequence repeated across all trials "on 26%" of cases, for one configuration on synthetic tasks. |
| K8 | Yes | "Unstable tasks fail more often" still sits beside an evidence line that says stability "did not correlate" with accuracy. The 80% and 68% figures still read as "wrong the same way". The costs in section 4, item 4, are not stated. |
| K9 | Mostly | "More samples widen coverage slowly; ... widen it faster" is a comparison the stored abstracts do not make. The source says "steadily" and reports both routes approaching human level. In the consequence, a check by code "shares no errors with the author" is (my reading) too strong when the same model writes the check: arxiv:2610.04699 finds models "err together, over-claiming that a fixed check will do". The weaker-second-model result is not mentioned. |
| K10 | Yes | Cognition's "full agent traces" is still cited for "a shared written record of decisions". The model-generation limit on the ownership finding is not stated. |

Two further notes on the revised file:
- The revised open point 9 lists 10 single-author papers. The revised file cites 18. Missing from the list: arxiv:2601.15322, arxiv:2603.05344, arxiv:2606.07941, arxiv:2606.15474, arxiv:2607.06799, arxiv:2608.18158, arxiv:2610.04699 and pmcid:PMC12863567.
- arxiv:2602.14188 is used only as a limit on K1. Its abstract also supports K1's first sentence for current large models: beyond 70K tokens "the performance of all models degrades significantly, with accuracy dropping to around 50-53%".

## 7. Not checked

- K11, K12 and K13 were added after I started. I did not check them. One thing I noticed in passing: the K11 consequence that generators "do not see each other's output" now has better support than it had under K9, but the shared-forum result on the Anthropic page (section 2, K9) is a counter-example that K11 does not list.
- I did not re-run `scripts/check_claims.py`.
- I did not verify any stored source against the web.
