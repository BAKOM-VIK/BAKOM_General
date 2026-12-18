# Knowledge: claims fused from the extracts

Rule applied: a claim is kept only if two or more independent sources support it. Status is confirmed, contested or single-source. Extracts are in `../2-information/`.

## K1. The hierarchy is a compression device for a decision-maker with limited attention
Status: confirmed (3 sources, 1996 to 2025).
- MCDP 6 (1996): integration "involves reducing the total number of 'pieces' that must be considered at any one time"; raw data "would overwhelm any commander".
- Anthropic multi-agent system: "The essence of search is compression"; subagents condense "the most important tokens for the lead research agent".
- ADP 6-0 (2026) 3-9: "Commanders limit information requests to that which is critical to decision making."
Implication: a lead agent's context window is in the position of the commander. Each level up carries fewer pieces with more meaning.

## K2. Each step up loses detail, so every item must keep a link down
Status: confirmed (4 sources).
- Anthropic: the "game of telephone"; subagents store work externally and "pass lightweight references back".
- Luo et al. 2026 (arXiv:2606.02458): explicit evidence chains; no pattern may be claimed "unless I-level code execution has already produced numerical evidence for it".
- Pidcock, Atomic UX Research: "I can't create insights without facts."
- MAST (arXiv:2503.13657): weak verification is a significant contributor to multi-agent failures.

## K3. The pyramid fails as a one-way pipeline; the frame decides what counts as data
Status: confirmed (7 sources). The doctrine's figure shows only the upward path; its text supplies the downward one.
- Frické 2019: "a two-way interactive process between data and knowledge"; "A better methodology is more top-down and just-in-time."
- Tuomi 1999: "data emerge only after we have information, and information emerges only after we already have knowledge."
- Klein, Moon, Hoffman 2006: a frame "functions as a hypothesis about the connections among data"; early commitment to a frame is "advantageous and inevitable".
- Pirolli and Card 2005: bottom-up and top-down processes, used opportunistically.
- Chipchase's design sense-making process starts with a hypothesis before data.
- ADP 6-0 2-77: "A CCIR is directly tied to a decision"; FM 6-0 (2003) B-77: the system "collects data from various sources to answer IRs".
- Luo et al.: higher layers "propagate queries downward". Eduardo 2026 (arXiv:2611.16726): the functions are "recursive rather than sequential".

## K4. The three transformations differ in kind, and the doctrine's human/machine line has moved
Status: confirmed for the difference in kind (4 sources). The reading of the 2026 shift is my own comparison of three texts.
- Processing: "the rote application of procedure" (MCDP 6); machines do it faster (FM 6-0 B-7). Luo et al. run Data and Information agents as code.
- Analysis: called "cognition" in 1996 and 2003, "primarily a human mental activity"; renamed "analysis" in 2026 ("analyzing and fusing various pieces of information").
- Judgment: 1996 "a purely human skill ... beyond the capability of any current artificial intelligence"; 2003 "a purely human skill". The 2026 section on the hierarchy does not repeat that sentence (searched; paragraph 4-16 elsewhere still says the system "exploits and enhances uniquely human skills"). It says judgment "is based on experience, expertise, and intuition", that tacit knowledge "is the purview of individuals, not technology", and that "the responsibility for the decision rests with them, not the analytic tools".
Implication: the 2026 case for a human at the top rests on responsibility and tacit knowledge, not on a claim about what machines cannot do.

## K5. LLM agents fail in a specific way: they skip levels and approve their own work
Status: confirmed (5 sources, of uneven strength).
- Li et al. 2026 (arXiv:2603.08604, small study): GPT-4 tended "to merge the steps defined in the human sensemaking process".
- Anthropic harness article: the agent would "declare the job done" and "mark a feature as complete without proper testing".
- MAST: task verification is one of three failure categories.
- Eduardo 2026: "appraisal should remain separate from generation"; intermediate outputs are observations "open to challenge".
- Luo et al.: designs that went beyond the evidence lost 7.8 and 6.4 points; one field deployment, one domain.

## K6. The human gate is itself a failure point
Status: confirmed (5 sources, mostly argument rather than experiment).
- Military Review 2026: subordinates should "treat AI outputs as inputs for consideration rather than conclusions for acceptance"; accountability stays with the commander while inputs spread across systems.
- tdhj: automation bias plus deskilling; proposes "mandated narrative audits" and red-teaming.
- CSET: LLMs can increase "user acceptance of erroneous recommendations".
- Klein et al.: "Spoon-feeding interpretations to the human (via such methods as data fusion) can be counterproductive."
- arXiv:2604.04333: trained cadets were better calibrated than the public, so training matters.
- ADP 6-0 2-30 gives the alternative pattern: the commander judges and the staff validates "to ensure they are feasible, acceptable, and suitable".

## K7. Good delegation looks the same in mission command and in agent orchestration
Status: confirmed (3 sources).
- ADP 6-0: intent is purpose, key tasks, end state; mission orders stress "the results to be attained, not how"; CCIRs are few and each "establishes a reporting requirement".
- Anthropic: each subagent "needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries"; effort scaling rules; "Start wide, then narrow down."
- AI co-scientist (arXiv:2502.18864): a supervisor turns the goal into a plan with evaluation criteria.

## K8. The Double Diamond and the hierarchy cover each other's gaps
Status: confirmed for each gap (2+ sources each). The combined model is my synthesis; no authoritative published mapping was found.
- The hierarchy only converges and stops at understanding a situation. Options come from elsewhere in the doctrine (creative thinking 2-22; analytic decision making).
- The Double Diamond says when to widen and narrow, twice: Design Council, "designing the right thing" then "designing the thing right".
- The Double Diamond does not say how narrowing produces insight, and has no measurement loop: Eisermann, "we didn't explicitly include measurement"; "The Double Diamond is linear".
- Military planning already has both diamonds: Army Design Methodology frames environment, problem and solution, then the decision-making process develops and compares courses of action. An Australian War College paper maps the Double Diamond onto joint planning (student paper).
- Design research already uses a hierarchy inside the first diamond: Chipchase (hypothesis, data, information, knowledge, insight, wisdom); Pidcock (experiments, facts, insights, recommendations).

## K9. Effort should match stakes; the full process is the slow path
Status: confirmed (3 sources).
- ADP 6-0 2-28 to 2-31: intuitive decisions yield an acceptable course of action faster; the two approaches are blended; 2-20: perfect understanding before acting is unlikely.
- MCDP 6: intuitive decision making aims at "satisficing".
- Anthropic: multi-agent systems use about 15 times the tokens of a chat; scale effort to query complexity.

## Open or weak
- Whether the combined process produces better outcomes than a simpler one is untested. Luo et al. is the only field evidence for a hierarchy-structured agent pipeline.
- Category percentages in MAST were not verified and are not used.
- The Pirolli and Card paper was read through citing sources and a summary page, not the original text.
- The Weinberger article was paywalled; his argument is taken from the lead paragraph and from Frické's quotation.
