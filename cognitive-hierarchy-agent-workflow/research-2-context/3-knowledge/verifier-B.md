# Verifier B: counter-evidence, independence, quality, gaps

Scope: I checked claims.md against all 122 stored abstracts (papers.jsonl), the evidence table, the 8 full-text reads (paper-reads.md), the page passages (2-information/page-*.txt) and, for the `loop1:` quotes, the loop-1 pages in `../research/1-data/`. No web use. I edited no file other than this one.

Notation: **[read]** means it is stated in a stored file (quoted). **[inferred]** means it is my judgement or arithmetic.

Injected instructions: I scanned pages, abstracts, full-text passages and web results for text that tries to direct the reader (e.g. "ignore previous", role prompts). **None found.**

---

## 0. The five most important problems (summary)

1. **K4's "check at every hand-off beats checking at the end" is one study, and that study's comparison is lopsided.** [read] In 2608.14588 the end check is "deterministic numeric gate after Agent 4 only, detection but no correction possible", while the hand-off gates "annotate refuted values and instruct downstream agents to use corrected figures". The gates also compared numbers against FinanceBench ground truth, while the pipeline's own Reviewer "performs internal consistency checking only, with no access to source documents". [inferred] So what the study shows is that "a check that can correct, made early, with access to the source" beats "a check that can only detect, made at the end". It does not show that position alone matters. The authors also say they "do not evaluate structured-handoff baselines (typed JSON fields, citation passing, or provenance-preserving programmatic state)". The claim needs this condition, and the headline needs to say "one study".
2. **Independence is overstated in K8, K10 and K3.** [read, author lists] Three of K8's sources (2602.11619, 2603.25764, 2606.22936) are by the same author, Aman Mehta. K10 rests on Anthropic three times (two pages plus loop1) and on Cognition. The academic source in K10 (2606.29718) says nothing about whether the pieces of work depend on each other. K3's "exact figures" point rests only on Anthropic, and the Anthropic memory example has a confound: facts were lost "because agents had overwritten one another's work", not because of a summary hand-off. K5 counts the Dongre/Adobe group twice (2510.07777 and 2605.12922 share four authors).
3. **K9's headline that "chance variation does not give breadth" is contradicted by one of its own sources, and the cross-model lever has stored counter-evidence that the claim leaves out.** [read] 2607.27553: "scaling the number of ideas steadily improves coverage of the idea space, approaching human-level coverage". 2609.35875: "mixed-model teams lose to majority votes over their own rosters, with accuracy tracking member capability rather than heterogeneity". 2609.22512: "The dependency is even stronger among the high-accuracy frontier judges we evaluate, including judges from different providers."
4. **K5's remedy ("a fresh start from a consolidated brief works better") is supported by one measured source, and that source studies a different situation.** [read] Lost in Conversation (2505.06120) studies instructions that are underspecified and revealed shard by shard, with simulated users ("the simulations we obtain are not representative of natural human-AI conversation"). [inferred] An agent that gets a complete brief up front is not in that situation. Other stored work recovers the lost performance without a restart: SeDT annotates the full history, FiC and RLAAR use training, and a Mediator rewrites the intent.
5. **K6's design consequence ("a small fixed check set") has direct counter-evidence, and K6 has no "Against" section at all.** [read] 2608.18158: "a few-shot prompt revision that looked effective on a small validation sample reduced full-scale performance". 2606.26185: "a borderline item set carries across model generations only in part and not predictably, so a harness cannot inherit its calibration set".

---

## 1. Counter-evidence and limits not listed under "Against or limits"

### K1 (context length and competing material)
- **Full context beat agent-managed compaction for strong models.** 2611.00244 [read]: "It outperforms GPT-5.5 agent in the same harness (13.1%) and full book context (56.7%)… comes within 6.4 points of GLM-5.3 full context". [inferred] GLM-5.3 with full context therefore scores about 74.2%, against 69.3% for the GLM-5.3 agent. For an off-the-shelf frontier model, managing its own small context did worse than handing it the whole book. This bounds both "smallest context" (K1) and the compaction moves (K2).
- **Lost-in-the-middle may be largely fixed in newer models.** 2602.14188 [read]: "the 'lost in the middle' problem has been largely resolved in newer models." This weakens the "start and end" part of the design consequence for current models. (2605.23170 partly agrees; the claims file already lists it.)
- **Cutting evidence down too far hurts.** PMC12478432 [read]: "smaller gold contexts consistently degrade model performance and amplify positional sensitivity". [inferred] "Smallest context" should mean less competing material, not shorter evidence.
- **Supports competition, but is not cited.** 2609.22101: "the same-format condition produces the largest observed accuracy drop… at fixed context length".
- [inferred] Most of the evidence for K1 comes from retrieval or QA benchmarks with synthetic filler. The only agentic source is 2606.29718 (search).

### K2 (four moves; the best one depends on the model)
- **DTOC helps only some models.** 2609.26121 [read]: "For the other models results are more mixed… no impact on solve rate and negative impact on cost for the other models." Only the ablation on reversibility is cited.
- **Off-the-shelf models compact poorly.** 2611.00244: GPT-5.5 as a compacting agent scored 13.1% against 56.7% with full context (see K1). The claims file cites only "often write ineffective notes".
- **Compaction and isolation work by a different mechanism than the claim implies.** 2606.29718 [read]: the methods "are inherently test-time scaling strategies that redirect models from inconclusive search failures toward further exploration by decreasing the peak context length." [inferred] They work by pushing the agent to keep going rather than by preserving information. That matters when choosing a method for non-search work.
- **One counter-voice is missing.** Cognition page [read]: compressing history "is _hard to get right._ It takes investment…", and it recommends "a single-threaded linear agent".
- **"Teams converge" is partly circular.** LangChain page [read]: its four buckets come "by reviewing various popular agent products and papers", including "Anthropic's multi-agent researcher". The Anthropic, Manus and LangChain sources each describe the vendor's own product.

### K3 (summaries lose rules, minority findings and figures)
- **Well-designed compression measurably preserves what the task needs.** 2606.10209 [read]: "Adding summarization achieves the best result: 91.6% complete itemization and 99.64% average amount itemized". ACON 2510.00615: "ensuring critical state information is preserved… improving task success". MT-OSC 2604.08782: "improved or preserved accuracy". [inferred] Loss is not inevitable. It depends on what the summariser is told to keep.
- **2606.22528 only shows the effect for constraints placed in history that can be compacted.** [read] "Pinning and the system-channel policy both hold at 0%/0%". The paper says the rule lives in runtime memory and "is not an immutable system message". [inferred] A brief placed in the preserved system channel was not at risk.
- **The paper K3 cites for "summaries collapse ambiguity" frames the problem differently.** 2609.25337 [read]: "in many conversations the model does not forget, it commits too early." Its claim is that loss is not the main mechanism.
- **The Anthropic memory example is confounded** (see section 0, point 2): the 41/57 loss was caused by agents writing over each other on one shared page.
- **The `loop1:effective-harnesses` quote is cut too short.** The full sentence [read] is "This happens even with compaction, which doesn't always pass perfectly clear instructions to the next agent." It supports the claim, but the three-word fragment cannot be checked for meaning. Quote the clause.

### K4 (errors propagate; check at each hand-off)
- **The 2608.14588 comparison is lopsided** (see section 0, point 1). Further limits [read]: "a 22.9 pp gap between actionable detection (76.9%) and full correction (54.0%)"; it is restricted to the financial domain ("the specific rates are not" domain-agnostic); injected perturbations are 15–40% ("Subtle hallucinations below 5%… are not tested"); the agents are gpt-4o-mini.
- **Errors can shrink as well as grow.** 2606.07937 (listed). A second paper with an author in common, 2606.07941 [read], finds amplification "1.34" with no defence. [inferred] Whether errors grow depends on the setup.
- **The design consequence "trace a corrected item to what was built on it" has limits.** 2608.10502 [read]: "Selective replay, however, leaves higher recurrence than LLM-judge repair (26.6% vs. 12.1%)". 2611.35443 [read]: LLM support provenance "reaches 95-100% of stale state despite covering only about half of structural descendants". [inferred] Full lineage is not required, and targeted repair alone leaves errors that come back.
- **Many failures start at the interaction, not at an early error.** 2610.32060 [read]: "failures are dominated by recovery/correction and consensus/decision problems rather than isolated first-round mistakes, with many emerging after agents first observe peer responses."
- **Structured hand-offs are an alternative the claim does not mention.** G2CP 2602.13370 [read]: "eliminates cascading hallucinations" by exchanging graph operations instead of free text (2 authors, industrial domain).

### K5 (drift from history; restate; fresh start)
- **Drift levels off.** 2510.07777 [read]: "stable, noise-limited equilibria rather than runaway degradation"; "divergence does not grow unbounded with t… in some cases, even decreases slightly." [inferred] This contradicts the picture of a growing history steadily outweighing the instruction. The claims file cites the paper for reminders but leaves out this finding.
- **Copying one's own earlier behaviour can also hold an agent on course.** 2505.02709 full text [read]: "Goal drift occurs primarily in situations where the agent needs to display behavioral flexibility… Under adversarial pressure only, agents can maintain robust adherence to their system goal by consistently pattern-matching their initial responses". Also: "Claude 3.5 Sonnet never displays a non-zero GD_actions score across 240 evaluation runs". This is a single synthetic environment (emissions against profit).
- **The lost performance is recoverable without a fresh start.** SeDT 2605.26788 [read]: "telling the model which past turns matter is sufficient to substantially recover the performance lost in conversation", "without discarding context". FiC 2605.24432: "attains 92-100% of single-turn performance" (3B–14B, trained). RLAAR 2510.18731: "62.6% to 75.1%". Intent Mismatch 2602.07338: the root cause "lies in an intent alignment gap rather than intrinsic capability deficits".
- **A recap helps but falls short of a consolidated brief.** 2505.06120 full text [read]: "Both Recap and Snowball demonstrate some level of success… but the performance still lags behind Full or Concat." This supports "restating helps but does not cure", in GPT-4o and 4o-mini only. Their limitation is also missing from the claims file: "the simulations we obtain are not representative of natural human-AI conversation."
- **The restart in 2602.19008 is not a restart from a brief.** [read] "a simple monitor that restarts the bottom tercile of runs". [inferred] This is a fresh random draw of the same task, so it is evidence for K7/K8 (resampling) more than for "consolidated brief".
- **Outcome-relevant divergence is late, not early.** 2602.19008 [read]: "the adherence gap is statistically indistinguishable from zero through the first 50% of the trajectory". (This is also relevant to K7's "within the first tokens".)

### K6 (change between runs) — no "Against" section in the file
- **Change runs in both directions.** 2608.17719 [read]: "edges with aggregate losses contain up to 10.7% reliably improved items."
- **Some services were stable.** PMC12863567 [read]: "one stable" out of three, across ten weekly waves.
- **Regressions can be fixed.** 2507.05573 [read]: "structured prompt migration can fully recover the application reliability that was lost due to model drift."
- **Small fixed check sets can mislead.** 2608.18158 [read]: "a few-shot prompt revision that looked effective on a small validation sample reduced full-scale performance to F1=0.914." 2606.26185 [read]: "a borderline item set carries across model generations only in part and not predictably, so a harness cannot inherit its calibration set." 2608.13607 [read]: "no signal is universally best across model updates."
- **The anchor set has its own requirements.** 2606.15474 [read]: "the anchors must out-run the main process they guard". [inferred] A check set must be human-labelled, sampled often enough, and large enough. "Small" is risky.

### K7 (runs differ even at temperature 0)
- **The nondeterminism is a property of the serving stack, not of the model.** Thinking Machines page [read]: "the primary reason… is that the load (and thus batch-size) nondeterministically varies", and the page builds "batch-invariant" kernels. It explicitly disputes the cause given in 2506.09501 ("concurrency + floating point"). [inferred] K7 cites both as if they agreed. The two sources contradict each other on the cause.
- **What you compare changes the answer.** 2601.15322 [read]: "One data-operations configuration repeated its recorded decision across all trials on 84% of cases, while its ordered tool-name sequence repeated on 26%." [inferred] "Does not do the same thing twice" is true of paths more than of final decisions.
- **Confident outputs are stable.** 2601.06118 [read]: effects "are much smaller when the probabilities are close to 0 or 1".
- **Aggregates can be stable while items flip.** 2609.33044 [read]: "For the principal judge the aggregate ranking is stable (0% top-K instability, 0% pooled winner flip)".
- **2606.26185 is listed under "Against" but supports K7.** [inferred] It is evidence that temperature 0 is no longer even available, so it belongs under Evidence.

### K8 (agreement is a warning light, not proof)
- **Self-consistency is a weak signal in some tasks.** 2607.06799 [read]: self-consistency signals "all fall between about 0.61 and 0.68 AUROC"; "self-consistency offers no valid low-risk subset", while "a two-provider ensemble reaches 0.82 AUROC". [inferred] The warning light can be dim, and a cross-provider check beats repeated runs.
- **Repeated runs can add almost nothing.** 2608.18158 [read]: "majority voting across these runs only improved F1 by 0.005, at 5 times the inference cost."
- **The verdict depends on the prompt template.** 2606.13685 [read]: "semantically equivalent prompt templates change majority outcomes in 25% of tested cases". [inferred] Repeating the same prompt does not cover this.
- **One stored paper proposes a cheaper signal than repeated runs.** 2601.06118 [read]: "we may be able to estimate the impact of nondeterminism by running a single inference and analyzing the token level probabilities".
- **2606.29718's +2.6–4.9% does not fit this claim.** [read] It comes from filtering out "give-up or uncertain answers" before aggregating, not from agreement between runs.

### K9 (no breadth from chance; decorrelate)
- **Sampling at scale does add breadth.** 2607.27553 [read]: "scaling the number of ideas steadily improves coverage of the idea space, approaching human-level coverage"; "more recent models generate more diverse ideas". 2411.02989 [read]: temperature sampling is one of the interventions that "can substantially increase output diversity".
- **Varied prompts on one model can exceed humans.** 2602.20408 [read]: "combining both strategies produces the highest idea diversity, outperforming humans." This conflicts with 2607.26899's "Every simulated pool fell below every human pool".
- **Mixed models did not help in debate.** 2609.35875 [read]: "mixed-model teams lose to majority votes over their own rosters, with accuracy tracking member capability rather than heterogeneity". The claims file lists only the persona and first-exchange points from this paper.
- **Different providers are not independent.** 2609.22512 [read]: "The dependency is even stronger among the high-accuracy frontier judges… including judges from different providers." 2604.07650 [read]: "statistically significant behavioral entanglement" across 18 LLMs from six families. 2610.04699 [read]: on the deployed rule-set, four models from three labs "err together".
- **The Anthropic page itself bounds the claim.** [read] ¶35: "agents coordinating in the wild will act in higher variance ways than we see here, because they'll have different backgrounds and therefore different contexts."
- **Supports the claim but is not cited:** 2606.21724, "cross-model role allocation… mitigates self-confirmation bias"; 2607.06799, "Judges from different providers make different errors".

### K10 (separate windows for independent work)
- **Cognition argues against multi-agent setups in general,** not only for dependent work. [read] "The simplest way to follow the principles is to just use a single-threaded linear agent"; "running multiple agents in collaboration only results in fragile systems." [inferred] This cuts against the design consequence that collectors, generators and evaluators each get their own window.
- **Multi-agent setups often do no better than one agent.** AgentAsk 2510.07593 [read]: MAS "often fail to consistently outperform strong single-agent baselines due to error propagation at inter-agent message handoffs."
- **Composition changes behaviour.** 2609.17320 [read]: "The same model-persona pairing behaved substantially different in mixed and homogeneous populations."
- **Supports "one owner per piece".** Anthropic multiagent ¶29 [read]: recent models "'solved' this problem… only by hardly working together at all: the median agent maintained very high ownership of each of its files". (The claims file does not use this.)

---

## 2. Independence per claim

Method: distinct author groups, from the author lists in papers.jsonl. Pages are counted by organisation. A vendor describing its own product counts as weak but independent of other vendors.

| Claim | Sources cited | Overlaps found | Truly independent groups | Meets "≥2 independent"? |
|---|---|---|---|---|
| K1 | 7 | NoLiMa (2502.05167) shares Adobe authors (Rossi, Bui, Yoon) with K5's Dongre papers, which is harmless here. Chroma is a vendor with an interest in "context rot". | 7 | Yes. "Length alone costs on reasoning": 3 (2510.05381, 2611.04169 MMLU result, 2605.10828). |
| K2 | 9 | Anthropic is counted twice (context-engineering page plus cookbook). LangChain draws partly on Anthropic. Manus, Anthropic, LangChain and OpenAI each describe their own product. The OpenAI source is a search snippet. | 4 academic + 4 vendors | Yes. "Best method depends on the model": 2 (2606.29718, 2609.26121). |
| K3 | 7 | Anthropic is counted three times (memory page, cookbook, loop1 harnesses). 2607.08032 is a survey with no measurement. | 4 (3 measured) | Yes overall. **Per item, no:** rules = 1 measured source (2606.22528, single author); minority findings = 1 (2605.08647); exact figures = Anthropic only, and confounded. |
| K4 | 8 | Breunig is secondary (it relays the Gemini report). Anthropic is counted once. | 7 | Yes for propagation. **No for "hand-off gates beat end checks": 1 study.** |
| K5 | 9 | 2510.07777 and 2605.12922 come from the same group (Dongre, Lai, Yoon, Bui, Hakkani-Tür). 2603.05344 and Manus are descriptions, not measurements. | 7 (5 measured) | Yes for drift. Restating helps: 2 (Dongre group, Laban). **Fresh start from a brief: 1 measured (Laban), in a different setting.** |
| K6 | 7 | Anthropic is counted twice. | 6 | Yes for model updates. **No for "harness workarounds outlive…" (Anthropic opinion only) or "stored notes go stale" (Anthropic only, though MemGuard 2608.21867 and 2611.35443 could be added).** |
| K7 | 7 | No author overlap. Thinking Machines and 2506.09501 disagree on the cause. | 7 | Yes. "Diverge within first tokens": 2 (2602.07150, 2506.09501). |
| K8 | 8 | **2602.11619, 2603.25764 and 2606.22936 are all by Aman Mehta.** Two single-author judge papers. | 6 | Yes, but thinner than it looks. "Unstable tasks fail more" = 2 (Mehta, GraphACM); "consistently wrong" = 2 (Mehta, Shyr PMC12637745); "judge flips" = 2 single-author sources. |
| K9 | 9 | The Anthropic page reports Anthropic's own experiments. 2607.13918 is single-author theory with synthetic tests. | 9 | Yes for sameness. "Cross-model check beats same-model": 2 measured (2512.02304, 2610.01471), with counter-evidence (2609.35875, 2609.22512). |
| K10 | 5 | **Anthropic is counted three times.** 2606.29718 does not address whether pieces depend on each other. | 2 (Anthropic, Cognition), both vendors | **Borderline.** "Dependent → one window/owner" = 2 vendors. "Independent → separate windows" = Anthropic only; Cognition opposes it. |

Other observations [read]:
- 2610.01471 builds on "the author's own single-author preprints that have not been peer reviewed". The author says so and recomputes the earlier numbers, so the claims file's use of it is fair.
- Wenya Xie and Zirui Liu are co-authors of both 2506.09501 (K7) and 2505.16067 (K4). These are different claims, so it does not matter.

---

## 3. Quality flags and what the "Open points" list misses

Per claim [inferred from the stored metadata]:
- **Single-author heavy:** K8 (Mehta three times, plus Ayyagari and Yagubyan), K3 (the core number is from Chen, single author), K9's "decorrelation" line (Han: theory plus "In synthetic tests" only), K5 (Lee and Bui are single authors).
- **Simulated or injected rather than observed:** K5 (Lost in Conversation uses simulated users), K4 (2608.14588 uses regex-injected 15–40% perturbations; 2603.04474 is an attack), K9 (2607.13918 is synthetic), K3 (ConstraintRot scenarios are built for the benchmark).
- **Small or old models:** K1 competition result (0.5–3B); K5 reminders (Llama 3.1 8B/70B, Qwen2 7B); K5 attention ablation (Mistral); K4 pipeline (gpt-4o-mini agents); K5 goal drift (Claude 3.5 Sonnet, GPT-4o mini, 2025); K7 numeric (7B distill); K9 debate (small open models). NoLiMa and Lost in Conversation use early-2025 models.
- **One domain:** K4 gates (finance); K8 consistency (HotpotQA, with a SWE-bench cross-check); K9 diversity (mostly product or creative ideation); K2 summarisation win (one expense-itemisation workflow, GPT-5); K10 (coding practitioners).

What the "Open or weak points" list misses:
1. The **K4 gate result rests on one study with a lopsided comparison** (detection-only end check, ground-truth gates). The list does not mention K4 at all.
2. **Same-author counting:** Mehta ×3 in K8, the Dongre group ×2 in K5, Anthropic ×3 in K3 and K10.
3. **Lost in Conversation is about underspecified, shard-by-shard input from simulated users.** Its transfer to agents given a full brief is untested.
4. **Drift reached an equilibrium** (2510.07777), which contradicts the picture of drift that keeps growing.
5. **Cross-model independence is overstated:** different providers still share errors (2609.22512, 2604.07650, 2610.04699), and mixed-model teams lost (2609.35875).
6. **The "small fixed check set" is contradicted** by 2608.18158 and 2606.26185.
7. **K7's two cause sources disagree** (Thinking Machines against 2506.09501), and determinism is achievable on infrastructure you control.
8. **Several metadata "created" dates come before the arXiv ID month** by weeks to months: 2608.14588 (Jun 22), 2606.13685 (Apr 23), 2608.02618 (May 31), 2608.00017 (Jun 29), 2605.28840 (Apr 23). [inferred] This is either a metadata problem or the dates are not submission dates. Do not use them to order findings.
9. **Full context beat self-compaction for GPT-5.5 and GLM-5.3** (2611.00244), which bounds K1 and K2 for strong long-window models.
10. **Search-snippet and fragment quotes** (web:openai, "doesn't always pass", "game of telephone") are marketing or 2–4 word fragments. They should be quoted as full clauses or dropped.

---

## 4. Missing claims (two or more independent stored sources; not covered by K1–K10)

**M1. Seeing peers' answers causes conformity, and merge points lose minority signals. Generate independently, then merge with explicit dissent kept.**
- 2610.32060 [read]: "Agents may converge too early, ignore dissent, suppress correct minority answers… many emerging after agents first observe peer responses"; it recommends "minority-signal preservation, and recovery checks before finalization."
- 2605.08647 [read]: "an agent weighing competing parent inputs discards constraints carried by a minority branch".
- 2609.17320 [read]: "conformity despite private disagreement".
- 2603.04474 [read]: "consensus inertia" and "topological sensitivity".
- [inferred] K3 and K9 touch on this (minority findings; keeping generators apart), but no claim states the mechanism or the design rule for merge steps.

**M2. Pass state between agents as structured, typed records with provenance, not as free prose.**
- G2CP 2602.13370 [read]: "reduces inter-agent communication tokens by 73%, improves task completion accuracy by 34% over free-text baselines".
- MemTX 2607.23929 [read]: "Each record carries evidence, permissions, provenance, and validity… Backbone capability does not substitute for commit discipline."
- MAGE 2606.06090: hierarchical state tree, "+7.8–20.4 pp" success.
- 2608.14588 [read]: names structured hand-offs as the untested alternative that "would prevent the transformation step itself".
- [inferred] K4's design consequence ("each item keeps its sources") covers part of this, but not the message format.

**M3. Agents act instead of asking or abstaining. Hand-offs need an explicit "ask or abstain" option when the input is ambiguous.**
- 2603.25764 [read]: "given an already-fixed bug, where the right move is to abstain, most models still edit the correct code."
- AgentAsk 2510.07593 [read]: clarification at hand-off edges improves accuracy "by up to 4.69%" at under 10% extra cost.
- RLAAR 2510.18731: abstention rewards reduce "premature answering behaviors".
- ICPO 2601.15330: rewarding clarification gives "75%" improvement in multi-turn.
- 2609.25337 [read]: "ask before executing when high-impact ambiguity persists".
- Independent groups: 5 (one is Mehta).
