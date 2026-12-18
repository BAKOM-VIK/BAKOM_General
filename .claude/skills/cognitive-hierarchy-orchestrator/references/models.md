# Which model for which role

A run uses two models: Claude Fable 5.2 (`claude-fable-5-2`) and Claude Opus 5.5 (`claude-opus-5-5`). Read this before you start the first agent.

Contents:
- The three rules behind the roster
- The roster, step by step
- Why each model sits where it does
- Effort
- How to ask for a model, and how to know which one ran
- When a model is missing, or declines
- How sure this is

## The three rules behind the roster

Most of the roster follows from three rules of the method, and only then from what each model is good at.

1. **A check runs on a different model from the author.** Two agents on one model tend to share a blind spot, so agreement between them tells you little. Every check that code cannot make is therefore given to the other model: the challenger and the plan reader against you, the verifier against the analyst.
2. **Where the field opens, both models are used on purpose.** Collectors on a critical question, the two readers, and the generators get both models, because different models find and propose different things.
3. **Where results are compared, one model builds them all.** If two options are built on different models, a difference in the results can come from the builder. All builders therefore run on the same model.

The model's strengths decide the rest: which of the two takes a role when the rules leave it open.

## The roster, step by step

"The other model" means the one you are not running on. Find out which model you run on from your session's information, and record it at `loop.py new`. If you cannot find out, do not guess: the tool then reports those checks as not checked.

| Step | Role | Model | Effort to start from |
|---|---|---|---|
| 1 | Challenger of the brief | the other model | high |
| 2 | Plan reader | the other model | medium |
| 3 | Collector | Opus 5.5 | medium |
| 3 | Second collector on a critical question | Fable 5.2 | medium |
| 4 | Data gate, evidence table | code | |
| 5 | Analyst | Fable 5.2 | high |
| 5 | Verifier | Opus 5.5 | high |
| 5 | Reviser, in the analyst role | Fable 5.2 | high |
| 6 | Two readers | one on each model | high |
| 6 | Challenger of the frame | the other model | high |
| 7 | Generators | both models, in turn | high |
| 7 | Screener | Opus 5.5 | medium |
| 8 | Builders | Opus 5.5 for all | medium |
| 8 | Tester | Opus 5.5 | medium |
| 9 | Data gate, comparison table | code | |
| 10 | Evaluator seats | at least one seat on each model | high |
| 11 | Challenger of the decision packet | the other model | high |

Each plan form carries a `model` for every entry, so the roster of a run is written down before the agents start, and the person can change it.

## Why each model sits where it does

The descriptions of the two models used here come from the vendor's own guide to them, as it stood in November 2026. They are the vendor's statements, and the guide compares each model with its own predecessor. It does not compare the two with each other on these tasks, and nothing here was measured on this method.

In short: Fable 5.2 is the more capable model and costs twice as much per token at list price. It goes where the judgment is hardest and the volume is small. Opus 5.5 goes where the volume is large, and where the guide names its strengths: staying with what the sources say, attention to detail in long inputs, and build work of many steps.

**You, the orchestrator: Fable 5.2 is the better fit.** The guide calls it the vendor's most capable widely released model, for the most demanding reasoning and for long-running work, and reports that early testers had good results with it as the planner and orchestrator for other models. Your work is of that kind: holding the person's intent over a whole run, breaking it down into plans, and judging what to show. The choice of the session's model is the person's, though. If you run on Opus 5.5, the method works the same way, and "the other model" is then Fable 5.2.

**Collectors: Opus 5.5.** A collector reads many sources and reports what they say, with exact quotes. The guide says that Opus 5.5 is much less likely than its predecessor to state a figure or cite a source that its inputs do not support, and more attentive to detail in long inputs. That is the collector's job. Collectors are also the most numerous agents in a run, so the cheaper model matters most here. A question marked critical gets a second collector on Fable 5.2, with a task that comes at the question from another side. This is rule 2.

**Analyst: Fable 5.2. Verifier: Opus 5.5.** These two must differ (rule 1), so the question is which way round. The analyst's work is the hardest reasoning of the first diamond: weighing finds that pull apart, deciding what the evidence supports as a whole, and naming what is missing. The verifier's work is narrower and bound to the sources: does each headline say more than its quotes? That is the kind of work the guide names as a strength of Opus 5.5, together with catching more real problems in long inputs without more false alarms. The verifier also opens every cited source, which makes it the largest reader of the step.

**Readers at step 6: one on each model.** The point of two readings is that they differ. A different task and a different model both help.

**Generators: both models, in turn.** Each generator already has its own direction. Alternating the models adds a second source of variety that costs nothing.

**Screener: Opus 5.5.** The screen is a check of each option against the brief, test by test, with reasons that point to the text. That is careful reading, not invention. The screener is not told who wrote which option, and its role says that a doubtful option passes, so a screener cannot quietly remove the other model's options without leaving a reason that the person sees at step 11.

**Builders and testers: Opus 5.5 for all.** Rule 3 asks for one model. The guide reports that the largest measured gains of Opus 5.5 over its predecessor are on build work of many steps, and that it tends to finish the same task with fewer tokens. Building is also where a run spends most of its tokens.

**Evaluators: a seat on each model.** A model may favour text that reads like its own. With a seat on each model, no single model's taste decides, and code can show the pattern: `loop.py score` prints the mean total by the evaluator's model and the model that wrote the option. Read that table as a warning light. With two or three options it cannot prove anything.

**Challengers and the plan reader: the other model.** They check your texts, so rule 1 decides.

## Effort

Effort is how much work a model puts into a task. The harness may let you set it for each agent. The column in the roster is a starting point. It is not part of the method.

- High where a mistake is expensive and hard to see later: analysis, verification, challenges, readings, options, scores.
- Medium where the work is bounded by its task and checked by code afterwards: collecting, building, testing, screening, reading a plan.
- Do not go above high unless the person asks. The guide says of Fable 5.2 that most of the gain arrives by high, and that above it the gains are uneven while the token use rises steeply.
- Pass `--effort` to `loop.py brief` so that the record shows what you asked for. If the harness cannot set effort, leave the option out. The tool records what was requested. It cannot see what ran.

If the person names a budget in money or time, lower effort before you cut agents: a run with a verifier at medium is worth more than a run with no verifier.

## How to ask for a model, and how to know which one ran

`loop.py brief` prints the model id to request. Harnesses differ in how they take it:

- In Claude Code, the agent tool takes a family name: `fable` or `opus`.
- Elsewhere it may take the full id, or offer no choice at all.
- A session with no agent tool may have another way to start a fresh session on a named model, such as a command-line client. It can serve if each agent starts empty and gets exactly the printed prompt, and if the person has agreed to agents being started that way. Pass the folder of those sessions' transcripts to the trace (`--transcripts <folder>`), or expect NOT CHECKED.

A request is not proof. A harness can fall back to another model without telling you. `loop.py trace <run> <step>` reads the agents' own transcripts where the harness keeps them, and compares the model that served each agent with the one that was requested. Where it finds no transcripts it reports NOT CHECKED, and you pass that on to the person as not checked.

## When a model is missing, or declines

- **You cannot choose the model of an agent at all.** Tell the person before step 2. If they want to go on, every agent runs on the one model there is. Record that model, and report every check that rests on a second model as not met. The code checks still hold.
- **One of the two models is unavailable.** Tell the person. Do not replace it quietly with a third model: the person chose these two. If they name a replacement, use it in the plans. The tool notes every model outside the two.
- **The trace shows that another model served an agent.** That agent's work stands as work, and the check it was meant to provide does not. If it was a checker, start it again under a new label.
- **A model declines a task, or a safeguard stops it.** Both models can decline requests in some areas, such as parts of security and biology, and harmless work next to those areas is sometimes declined too. Record the agent as lost with the reason, and tell the person what was declined. Do not reword the task to get past the stop, and do not hand the same task to the other model for that purpose. What happens next is the person's call.

## How sure this is

The three rules rest on the research behind the method (see `evidence.md`). The choice between the two models within those rules rests on the vendor's descriptions, on price, and on reasoning. The guide does not compare the two models with each other on these tasks, and nobody has run this method with the roster reversed and compared the results.

What was tested: in live runs in Claude Code, agents requested as `fable` and `opus` were served by `claude-fable-5-2` and `claude-opus-5-5`, and both models produced work that passed the gates in the roles tried. In the one live test of step 5, the analyst and the reviser on Fable 5.2 each took about a quarter of an hour, and the verifier on Opus 5.5 about a minute. The tasks differ, so this compares the roles and not the models, but it shows where a run spends its time.

So treat the roster as a sound default, and change it when the person asks or when a run gives a reason. The first candidates for a change are the collectors (Fable 5.2, when sources are few and hard to read) and the analyst and verifier (swapped, when the material is long and plain).
