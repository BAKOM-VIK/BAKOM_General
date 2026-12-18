# Sources read in this loop whose stored text is not in the repository

The repository is public, so the stored copies of other people's pages and papers were left out.
Each can be read at its address. The first column gives the name under which the text was stored
in the working folder. This file was written by `scripts/make_repo_copy.py`.

## Pages (10)

| stored as | address | title | bytes stored |
|---|---|---|---|
| `anthropic-com-engineering-effective-context-engineering-for-ai-agents.md` | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Effective context engineering for AI agents \ Anthropic | 23,468 |
| `anthropic-com-research-components-of-agent-memory.md` | https://www.anthropic.com/research/components-of-agent-memory | The components of agent memory \ Anthropic | 32,712 |
| `anthropic-com-research-multiagent-systems.md` | https://www.anthropic.com/research/multiagent-systems | Patterns and problems in multiagent systems \ Anthropic | 29,473 |
| `blog-langchain-com-context-engineering-for-agents.md` | https://blog.langchain.com/context-engineering-for-agents/ | Context Engineering | 31,795 |
| `cognition-ai-blog-dont-build-multi-agents.md` | https://cognition.ai/blog/dont-build-multi-agents | Don’t Build Multi-Agents \| Cognition | 15,330 |
| `dbreunig-com-2025-06-22-how-contexts-fail-and-how-to-fix-them-html.md` | https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html | How Long Contexts Fail | 13,339 |
| `manus-im-blog-context-engineering-for-ai-agents-lessons-from-building-manus.md` | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus | Context Engineering for AI Agents: Lessons from Building Manus | 27,124 |
| `platform-claude-com-cookbook-tool-use-context-engineering-context-engineering-tools.md` | https://platform.claude.com/cookbook/tool-use-context-engineering-context-engineering-tools | Context engineering: memory, compaction, and tool clearing \| Claude Cookbook | 124,756 |
| `thinkingmachines-ai-blog-defeating-nondeterminism-in-llm-inference.md` | https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/ | Defeating Nondeterminism in LLM Inference - Thinking Machines Lab | 43,485 |
| `trychroma-com-research-context-rot.md` | https://www.trychroma.com/research/context-rot | Context Rot: How Increasing Input Tokens Impacts LLM Performance \| Chroma | 58,292 |

## Papers read in full text (8)

| paper | title | question put to the text |
|---|---|---|
| [arxiv:2606.22528](https://arxiv.org/abs/2606.22528) | Governance Decay: How Context Compaction Silently Erases Safety Constraints in Long-Horizon LLM Agents | How does compaction remove constraints from the agent's context, and how does Constraint Pinning keep them outside lossy summarisation? |
| [arxiv:2606.29718](https://arxiv.org/abs/2606.29718) | Diagnosing and Mitigating Context Rot in Long-horizon Search | Which context management methods were compared, how do they affect peak context length and accuracy, and what principles are given for choosing a method? |
| [arxiv:2510.07777](https://arxiv.org/abs/2510.07777) | Drift No More? Context Equilibria in Multi-Turn LLM Interactions | Which reminder interventions were tested, how much did they reduce drift, and does drift keep growing or settle at an equilibrium? |
| [arxiv:2608.14588](https://arxiv.org/abs/2608.14588) | The Hallucination Snowball: Modeling Error Propagation as State Transitions in Multi-Agent LLM Pipelines | How do verification gates at each handoff compare with checking only at the end of the pipeline, and what limitations do the authors state? |
| [arxiv:2505.02709](https://arxiv.org/abs/2505.02709) | Technical Report: Evaluating Goal Drift in Language Model Agents | Under which conditions do agents drift from the goal in the system prompt, how does drift relate to context length, and what kept agents on the goal? |
| [arxiv:2602.07150](https://arxiv.org/abs/2602.07150) | On Randomness in Agentic Evals | How early do agent trajectories diverge between runs of the same task, and how do small early differences change the solution strategy? |
| [arxiv:2610.01471](https://arxiv.org/abs/2610.01471) | When Does a Second Model Help? Cross-Model Review in LLM Verification | What is same-model review in a fresh session (CCR) and what did the earlier experiments find about reviewing with the production context versus a fresh context? |
| [arxiv:2505.06120](https://arxiv.org/abs/2505.06120) | LLMs Get Lost In Multi-Turn Conversation | What do the authors recommend to users and system builders when a conversation goes wrong: starting a new conversation, consolidating the instructions, recap of earlier turns? |

## Also left out in this loop

- `index/paper-reads.md`: the passages those full-text reads returned.
- `index/papers.md`: the paper index results with their abstracts. `index/papers.jsonl` keeps
  every record without the fields `abstract` and `passage`.
- from `index/web-results.jsonl`: the field `description`.
- `../2-information/page-*.txt` (all but `page-dates.txt`): paragraph excerpts cut from the pages.
  The sentences the claims rest on are in `../2-information/evidence-table.md` and in
  `../3-knowledge/claims.md`.
