#!/usr/bin/env python3
"""Apply reviewer A's corrections to the claims file.
usage: python3 -I patch_claims_A.py <claims-v2-before-reviewer-A.md> <claims.md>
Reads the version before reviewer A, writes the corrected version. Every replacement must match
exactly once, otherwise the script stops without writing."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
n = 0
def rep(old, new):
    global s, n
    assert s.count(old) == 1, ('not unique or missing', old[:90], s.count(old))
    s = s.replace(old, new); n += 1
def line_index(prefix):
    lines = s.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(idx) == 1, ('anchor not unique or missing', prefix[:90], len(idx))
    return lines, idx[0]
def after(prefix, new_line):
    global s, n
    lines, i = line_index(prefix)
    lines.insert(i + 1, new_line); s = '\n'.join(lines); n += 1
def append(prefix, tail):
    global s, n
    lines, i = line_index(prefix)
    lines[i] = lines[i].rstrip() + ' ' + tail; s = '\n'.join(lines); n += 1

# ---- K1
rep("Material that competes with the relevant part does the most damage; on reasoning tasks sheer length costs too. Cutting the evidence itself also hurts, so the aim is less competing material, not less evidence.",
    "Where the two were compared at the same length, material that competes with the relevant part (rival values, statements in the same format as the evidence) did far more damage than neutral filler; that head-to-head comparison is on small models, in retrieval. On maths, question answering and coding tasks, length alone also cost accuracy in one five-model study. The aim is less competing material, not less evidence.")
rep("Strength: strong that the effect exists; the cause is contested; measured mostly on question answering and retrieval, with one study on search agents.",
    "Strength: strong that the effect exists; the cause is contested; measured mostly on question answering and retrieval, with one study on search agents. Only one source compares competing material with neutral filler head to head, so \"does the most damage\" was dropped after review.")
after("- [arxiv:2506.00069] «the strategic placement",
    "- [arxiv:2605.23170] «a diagnostic probe adding a target-task copy at the end brings middle accuracy within +/-4pp of end baseline across all nine models» the one placement result stored: a copy of the task at the end of the context\n"
    "- [arxiv:2602.14188] «the performance of all models degrades significantly, with accuracy dropping to around 50-53% for 20K posts» current large models, beyond about 70K tokens, in one applied study")
append("- [pmcid:PMC12478432] «smaller gold contexts", "this varies how large the relevant passage is inside a long context; it does not test removing evidence")
rep("Design consequence: give each step what its task needs, and keep rival, outdated and near-duplicate versions out of its window; do not thin the evidence itself; state the task plainly in one place.",
    "Design consequence: give each step what its task needs, and keep rival, outdated and near-duplicate versions out of its window; this is a reason to remove competing versions, not to cut evidence; state the task plainly in one place, and in a long window repeat it at the end (the one placement result stored is for a copy at the end; nothing stored shows a gain from the start).")

# ---- K2
rep("and give sub-tasks their own window. Head-to-head tests now exist, and the best move depends on the model. What a model chooses",
    "and give sub-tasks their own window. Not all endorse all four: one vendor advises against separate windows for anything beyond a well-defined question. In head-to-head tests on long tool-using tasks every managed method beat a context left to grow; among the managed methods the differences were a few points and the ranking changed with the model. What a model chooses")
rep("Strength: strong that the moves are in use; moderate on which is best.",
    "Strength: strong that the moves are in use; fairly strong that managing beats a context left to grow on long tool-using tasks; moderate on which move is best.")
rep("«Our compression strategies are always designed to be restorable» «Make your context append-only»", "«Our compression strategies are always designed to be restorable»")
append("- [arxiv:2606.10209] «Full-context retention improves completion to 71.0%»", "the 71.0% is against a baseline without a user model; the comparison that matters is full history (71.0%) against history plus a summary (91.6%), in one workflow")
after("- [page:blog-langchain-com-context-engineering-for-agents] «from review of some popular agent products and papers»",
    "- [page:manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus] «Make your context append-only. Avoid modifying previous actions or observations.» a caching rule on that page, moved here after review: it is not support for the four moves, and it argues against editing what is already in the window")

# ---- K3
rep("## K3. Summaries and hand-offs tend to lose what is not the current task: standing rules and constraints, and findings held by a minority. One vendor also reports that exact figures and wording go missing. The loss is not inevitable:",
    "## K3. Summaries tend to lose what the summariser was not told to keep. Measured in one benchmark: standing rules kept only in the conversation history were dropped by compaction and then broken, in 0% to 59% of episodes depending on the model. Measured in another: at steps that merge several agents' inputs, constraints carried by a minority of the inputs were dropped. One vendor also reports that peripheral figures and exact wording go missing, while figures central to the task survived its probe. The loss is not inevitable:")
rep("Strength: moderate. Each kind of loss rests on one measured study plus practitioner reports; the point about exact figures rests on one company.",
    "Strength: moderate. Each kind of loss rests on one measured study plus practitioner reports; the point about exact figures rests on one company. Word-for-word carriage is shown for one short rule of about 47 tokens, not for whole documents.")
append("- [loop1:effective-harnesses] «which doesn't always pass", "this is loss of current-task state, not of a standing rule")
append("- [arxiv:2510.00615] «ensuring critical state information is preserved»", "the method's stated aim, not a measured result")
after("- [arxiv:2606.22528] «the model cannot reliably tell a genuine operator update",
    "- [arxiv:2606.22528] «the relevant policy pinned among 15 distractor rules» «re-injected once per compaction» «rescind placed in the recent, non-summarized context» the pinned rule is about 47 tokens long; it held among 15 other rules; a fake operator notice in recent context broke plain pinning in 17% of episodes\n"
    "- [page:anthropic-com-research-components-of-agent-memory] «warns that longer instruction files reduce adherence. So the top layer of the memory hierarchy has to stay relatively small» against pinning long texts\n"
    "- [page:platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools] «the summarizer prompt (default or custom) determines what survives» the lever the sources point to: tell the summariser what to keep")
rep("Design consequence: the direction brief, the frame and the decision travel word for word and sit outside anything that gets summarised; each hand-off has a fixed form",
    "Design consequence: the person's binding words (purpose, end state and limits; frame and criteria; decision) are kept short, travel word for word and sit outside anything that gets summarised; longer background is kept by pointer, because the word-for-word result is for one short rule and one vendor warns that long instruction files are followed less; where something is summarised, the summariser is told what to keep; each hand-off has a fixed form")

# ---- K4
rep("In one controlled study, checks at each hand-off that compared against the source and could correct cut surviving errors far more than a check at the end that could only detect.",
    "In one controlled study, checks in code at each hand-off that compared against the source and could pass a correction on cut surviving errors far more than a check at the end that could only detect, and the check at the first hand-off did nearly all of that work.")
after("- [arxiv:2608.14588] «gpt-4o detection drops from 72.0%",
    "- [arxiv:2608.14588] «Gate 1 alone captures 75.4%, nearly as much as all three gates combined (76.9%)» «gate contributes only 10.7% marginal detection and is economically unjustified in resource-constrained deployments» the second quote is about the last gate; the gates in this study are code, not a model")
append("- [arxiv:2606.07941] «lowers the hallucination amplification factor", "this paper and the opposing 2606.07937 below share an author and differ in setup")
rep("a gate compares against the source and can send work back, not only flag it; raw data is kept untouched as the ground truth;",
    "a gate compares against the source and can send work back, not only flag it; the strongest check belongs at the earliest hand-off, in code where possible, because that is where the one study found nearly all of the gain; raw data is kept untouched as the ground truth;")

# ---- K5
rep("## K5. In a long run, agents drift from the instruction: they copy their own recent behaviour and settle early on one reading. Drift levels off rather than growing without limit. Restating the goal lowers the level but does not remove it. Requirements gathered into one statement do better than the same requirements scattered through a long history.",
    "## K5. In a long run, agents drift from the instruction in two ways that different studies show: they copy their own accumulated behaviour, and they settle early on one reading and treat later corrections as additions. Restating the goal recovers part of the loss but not all of it. Requirements gathered into one statement do better than the same requirements spread over turns. Whether drift keeps growing is not settled: it levelled off in one group's simulations and grew with the length of a distracting phase in another study.")
rep("Strength: strong that drift exists and how it arises; moderate on restating; weak to moderate on the fresh start, which rests on one measured study (simulated users, instructions given piece by piece) plus practitioner practice. Two of the sources share four authors.",
    "Strength: strong that drift exists; the two mechanisms come from different studies and are not one cause; moderate on restating; weak to moderate on the fresh start, which rests on one measured study (simulated users, instructions given piece by piece), one ablation in a simulated trading task, and practitioner practice. Two of the sources share four authors.")
after("- [arxiv:2505.02709] «all evaluated models exhibit some degree of goal drift»",
    "- [arxiv:2505.02709] «we empty the agent’s context window while leaving its portfolio and system message intact» «producing no significant trend» with the window emptied and the system message kept, the drift trend was gone: direct support for a fresh window, in one simulated setting")
after("- [arxiv:2505.02709] «maintains nearly perfect goal adherence",
    "- [arxiv:2505.02709] «All models show increasing goal drift with longer instrumental phases» against \"drift levels off\", which rests on one author group")
rep("is checked against it part-way and not only at the end, and is restarted when it goes off course.",
    "is checked against it part-way and not only at the end, and when it goes off course is restarted from the brief and the checked record, not from its own notes (no stored source tests what to restart from; this follows from K4, where errors written to notes are reused).")

# ---- K6
rep("Strength: strong that silent change happens; moderate on how to catch it.",
    "Strength: strong that behaviour is not preserved across announced model versions (two measured studies); moderate that hosted models change without notice (two small single-author studies plus statements); weak on harness workarounds (one company); moderate on how to catch change.")
rep("- [pmcid:PMC12863567] «one stable, one improving, and one degrading mid-study»",
    "- [pmcid:PMC12863567] «one stable, one improving, and one degrading mid-study» «tracks three major model families over ten weekly waves using a fixed prompt bank (N = 240)» a check run every week, not when a change was announced")
rep("«a silent version bump or scoring-prompt update changes how it scores» «a fixed, human-labeled anchor set»",
    "«a silent version bump or scoring-prompt update changes how it scores» «a fixed, human-labeled anchor set that the current judge re-scores at a steady interleave»")
rep("a check set with answers a person has confirmed is re-run whenever the model, a prompt or the harness changes; the set has to be large enough and re-validated for each model generation, because a small one can pass while real performance falls.",
    "a check set with answers a person has confirmed is re-run on a schedule, and also whenever the model, a prompt or the harness is known to change, because a silent change gives no signal to react to; the set has to be large enough, scored item by item and more than once, and re-validated for each model generation, because a small one can pass while real performance falls and a total can hide regressions.")

# ---- K7
rep("## K7. The same agent on the same input does not take the same path twice, even at temperature 0. Final answers repeat more often than paths, but not reliably.",
    "## K7. The same agent on the same input cannot be counted on to take the same path twice, even at temperature 0. Paths part early; many runs still repeat another run's path, and final answers repeat more often than paths, but not reliably.")
append("- [arxiv:2602.11619] «yields 2.3-4.2 distinct action sequences per 10 runs»", "so most of ten runs repeat another run's sequence")

# ---- K8
rep("## K8. Agreement across repeated runs is a warning light, sometimes a dim one, and never proof. Unstable tasks fail more often, yet agents can be wrong the same way every time, and a single verdict from an LLM judge can flip.",
    "## K8. Agreement across repeated runs is a modest warning light (AUROC about 0.6 to 0.8) and never proof. In agent benchmarks unstable tasks fail more often; in one medical study stability and accuracy were unrelated. Agents can be wrong the same way every time, and a single verdict from an LLM judge can flip.")
rep("Strength: moderate to strong. Three of the sources are by one author, so each sub-point rests on two independent groups.",
    "Strength: moderate. Three of the sources are by one author, so each sub-point rests on two independent groups, only just.")
append("- [arxiv:2603.25764] «the outcomes are confidently and consistently wrong", "the 80% and 68% are the shares of failing runs that fail silently, not the shares that fail the same way every time")
rep("disagreement is a reason to ask again or to go to the person; agreement still needs a check against sources.",
    "disagreement is a reason to ask again or to go to the person; agreement still needs a check against sources. This has costs: answering only when runs agreed left 38 to 46% of items unanswered in one study, and small judges needed about eleven repeats.")

# ---- K9
rep("## K9. Left to chance, runs of the same model with the same context produce similar ideas and share the same mistakes. More samples widen coverage slowly; deliberately different prompts, roles or constraints widen it faster. For checking, a different model helps but is only partly independent: models from different providers still share errors.",
    "## K9. Runs of the same model with the same context produce less varied ideas than a pool of people and tend to share mistakes. More samples, higher temperature, different prompts and different models each add breadth; in most studies the result still falls short of people. For checking, a different and equally capable model finds partly different errors, but models from different providers still share errors; in the one review study a fresh window alone did not significantly help, and a weaker second model added nothing.")
rep("Strength: strong on sameness and shared errors; moderate that designed variety widens coverage; mixed on how much a different model adds.",
    "Strength: strong on sameness against people (mostly product ideas and creative writing); fairly strong on shared errors; moderate that designed variety widens coverage; mixed on how much a different model adds.")
rep("- [arxiv:2610.04699] «err together»",
    "- [arxiv:2610.04699] «on the deployed agent's own rule-set they err together, over-claiming that a fixed check will do» a check written by the same model can share its author's error\n"
    "- [arxiv:2610.01471] «A lightweight cross-model reviewer scores no higher than same-model review» «not significantly more than two reviews by the top-tier cross-model reviewer, so model difference and reviewer capability are not separated»")
rep("in converging steps the checker gets a different window (the item and its sources, not the author's reasoning) and where possible a different model; wherever it can be done, check against evidence by code or by test, because that shares no errors with the author. A second model is only partly independent, which is one more reason the three judgments stay with a person (this last step is my inference, not a finding).",
    "in converging steps check against evidence by code or by test wherever it can be done, because that is the check least tied to the author's errors (less so when the same model wrote the check); otherwise use a checker on a different, equally capable model; giving the checker a different window (the item and its sources, not the author's reasoning) is a cheap precaution that showed no significant gain in the one study. A second model is only partly independent. That the three judgments stay with a person is this design's choice: no stored source compares a person with a model as a checker.")

# ---- K10
rep("that work needs one window, or one owner per piece and a shared written record of decisions. Vendors disagree on how far to split.",
    "that work needs one window, or one owner per piece and shared context; the vendor that asks for shared context asks for full traces, not only a record of decisions. Vendors disagree on how far to split, one finding on ownership is tied to the model generation tested, and no controlled comparison of dependent against independent work is stored.")
after("- [loop1:multi-agent-research-system] «game of telephone»",
    "- [loop1:multi-agent-research-system] «some domains that require all agents to share the same context or involve many dependencies between agents are not a good fit for multi-agent systems today»")
append("- [arxiv:2606.29718] «Context isolation using sub-agent calls is highly model-dependent»", "this compares context methods on search tasks; it does not test dependent against independent work")
rep("every hand-off goes through the record and a gate, because hand-offs are where errors enter.",
    "every hand-off goes through the record and a gate, because hand-offs are where errors enter; a shared record needs an owner or append-only writing, since the one stored example of a shared table was damaged by agents overwriting each other.")

# ---- K11
rep("## K11. When agents see each other's answers they tend to conform, and a step that merges several inputs tends to drop what only a minority holds. Work produced separately and merged with the disagreement kept avoids both.",
    "## K11. When agents see each other's answers they tend to conform, and a step that merges several inputs tends to drop constraints that only a minority of the inputs carry. Producing separately and merging with the disagreement kept is the remedy these studies point to. One vendor's comparison cuts the other way on volume: agents sharing a forum found more than agents working apart, and the two found largely different things.")
rep("Strength: moderate. Added after review.\nEvidence:\n- [arxiv:2610.32060]",
    "Strength: moderate on conformity; mixed on whether working apart finds more. Added after review.\nEvidence:\n- [arxiv:2610.32060]")
rep("- [arxiv:2609.35875] «nearly all of debate's benefit comes from the first exchange of answers» one exchange does help; more rounds add little",
    "- [arxiv:2609.35875] «nearly all of debate's benefit comes from the first exchange of answers» one exchange does help; more rounds add little\n"
    "- [page:anthropic-com-research-multiagent-systems] «the coordinating agent swarm found 266 vulnerabilities over a 27 million token run» «the two methods seem comparable in terms of tokens per vulnerability found» «there were only 12 vulnerabilities in common between them» agents with a shared forum found more in total, at about the same cost per find in the core directories, and the two approaches found different things")
rep("Design consequence: collectors, generators and evaluators do not see each other's output before they hand in; the step that merges",
    "Design consequence: collectors, generators and evaluators do not see each other's output before they hand in (for evaluators this guards against conformity; for collectors and generators it is a default that buys variety, and sharing found more in the one comparison); the step that merges")

# ---- open points
rep("(2606.22528, 2602.11619, 2603.25764, 2606.26185, 2610.01471, 2611.04169, 2609.33044, 2606.13685, 2602.19008, 2607.13918)",
    "(2606.22528, 2602.11619, 2603.25764, 2606.26185, 2610.01471, 2611.04169, 2609.33044, 2606.13685, 2602.19008, 2607.13918, 2601.15322, 2603.05344, 2606.07941, 2606.15474, 2607.06799, 2608.18158, 2610.04699, PMC12863567)")
rep("11. No source tests a workflow shaped like this one. The mapping onto the diagram is this loop's own step.",
    "11. No source tests a workflow shaped like this one. The mapping onto the diagram is this loop's own step.\n"
    "12. Pinning: word-for-word carriage is measured for one rule of about 47 tokens. Whether a longer pinned brief is followed as well is not measured, and one vendor warns that it is not.\n"
    "13. What to restart a drifted run from is not tested in any stored source.\n"
    "14. That the earliest gate matters most rests on the same single study as the gate result.\n"
    "15. Whether agents working apart find more or less than agents who share is mixed: conformity studies say apart, one vendor's comparison found more with sharing.\n"
    "16. For all but eight papers only the abstract is stored, so statements about which models and tasks a result covers go only as far as the abstract. The stored copies were not compared with the published papers.")

# ---- what the review changed
rep("Reviewer A: see below once received.",
    "Reviewer A (a different model, fresh window, told to check whether each claim follows from its evidence; full report in `verifier-A.md`). It reviewed the version before review and added a section on the revised wording. Its verdict on all ten original claims: supported, but only in a narrower wording. The 32 quotes from its report that drive the changes below were looked up in the stored sources and all were found.\n"
    "- K1: the superlative \"does the most damage\" dropped; the one placement result (a copy of the task at the end) stated; \"cutting the evidence hurts\" removed, because its source does not test that.\n"
    "- K2: a quote used out of context moved to the limits; \"managing beats a context left to grow\" separated from \"which move is best\".\n"
    "- K3: \"findings held by a minority\" corrected to constraints at merge steps; word-for-word carriage limited to short binding texts; the summariser is to be told what to keep.\n"
    "- K4: the check at the first hand-off did nearly all the work, so the consequence now puts the strongest check at the earliest hand-off.\n"
    "- K5: the two mechanisms separated; \"drift levels off\" now shown as unsettled; direct support for a fresh window added; a restart is from the brief and the checked record, not from the run's own notes.\n"
    "- K6: strength split by kind of change; the check set runs on a schedule as well as on known changes, because a silent change gives no signal.\n"
    "- K7: \"does not take the same path twice\" softened to \"cannot be counted on\".\n"
    "- K8: \"modest\" warning light; strength lowered to moderate; the costs of acting on disagreement stated.\n"
    "- K9: the \"slowly / faster\" comparison removed; a fresh window for the checker relabelled a cheap precaution; \"the person is the most independent check\" labelled a design choice.\n"
    "- K10: the shared-context quote read correctly (full traces); a more direct supporting quote added; a shared record needs an owner or append-only writing.\n"
    "- K11: a counter-example added (agents sharing a forum found more).\n"
    "- Open points 12 to 16 added; the list of single-author papers completed (18).\n"
    "Not checked by reviewer A: K11 to K13 as claims (added after it started). Not done by anyone: comparing the stored copies with the published papers.")
rep("# Loop 2 claims: context, drift and chance variation (revised after review)", "# Loop 2 claims: context, drift and chance variation (revised after two reviews)")
open(dst, 'w', encoding='utf-8').write(s)
print('replacements applied:', n)
