# Step 1: Set direction

Everything after this step is built on the direction. A collector that misses a source costs one task. A direction that misses the person's purpose costs the whole run, and it is found last, when the person reads the result. That is why this step has the only rule the tool enforces before all others: the person answers you before any agent starts.

Contents:
1. What you hold at the start
2. The gap analysis
3. Gaps of knowledge and gaps of understanding
4. Choosing the questions
5. The opening message, with an example
6. After the answer: brief, challenge, confirmation, pin
7. Full loop or fast path
8. When the person wants no stops
9. A start note for a fresh session

## 1. What you hold at the start

You hold the person's request and whatever they attached or pointed to. Nothing else.

Set up the run and save the request before you think about it, so that the words on record are the person's and not your reading of them:

```bash
python3 -I <skill>/scripts/loop.py new runs/2026-12-17-status-report --title "Status report: mail or shared page" --orchestrator-model <your model> --budget 40
# save the request word for word in runs/.../raw/01-direction/request.md, then:
python3 -I <skill>/scripts/loop.py said runs/... 1-request raw/01-direction/request.md
```

"Word for word" includes typing mistakes, lower case and the language the person wrote in. If the request came with long pasted material, save the person's own sentences in `request.md` and the material in a file beside it.

Read what the person pointed you to, enough to understand what they are asking. Do not search, and do not start working the material: facts are for the collectors, who will store and quote them so that they can be checked. What you read now only has to tell you what the person wants.

A budget is a number of agent runs. If the person named none, propose one in your opening message. As a guide: a full loop on a question of ordinary size uses 20 to 40 agent runs, and a fast path 3 to 8.

## 2. The gap analysis

Fill the form `raw/01-direction/gap-analysis.md`. It lists what a run needs to understand before it can be directed. For each element, mark one status:

- **stated**: the person said it. Quote the words.
- **inferred**: your reading. Say what you read it from.
- **missing**: nothing to go on.

| Element | What it settles in the work |
|---|---|
| Purpose: why this work, for whom, what the result enables | what counts as relevant, and when to stop |
| End state: what is true when it is done, and how the person will recognise a good result | the form and depth of what you prepare for step 11 |
| Decisions the work must settle, who takes them, by when | the questions: every question exists because a decision needs it |
| Limits: must and must not, sources, tools, privacy, spending | what agents may not do, and which options are out before they are made |
| Scope: in, out, open | where collectors look and where they do not |
| Stakes and risk appetite: what a wrong decision costs, whether it can be undone, how sure is sure enough | full loop or fast path, how many collectors, how strict the grades |
| What is already held: material, earlier work, the person's own starting frame | what need not be collected, and which belief is to be tested |
| Budget: agent runs, time, money | how wide each diamond opens |
| Gates: where the person wants to be asked | when you stop |

Then fill the form's other parts:

- **Rival readings.** Words in the request that can be read in more than one way, where the readings lead to different work. "Figure it out properly" can mean "be thorough" or "I do not trust a quick answer here". "Best" needs a "for whom" and a "by what measure".
- **What you added.** Anything in your reading that the person did not say. Keep it apart. An orchestrator's helpful addition, repeated in thirty briefs, becomes the direction of the run without the person ever having chosen it.

Be honest in the status column. "Inferred" entries are where runs go wrong quietly: they read like facts by step 5.

## 3. Gaps of knowledge and gaps of understanding

Sort every gap into one of two kinds. They go to different places.

**A gap of knowledge** is a fact about the world that the work is meant to find: what the options are, what they cost, what studies show, how others solved it. It becomes a question in the brief. Do not ask the person, unless they are plainly the only source (how their own team works, what they have already tried).

**A gap of understanding** is something no source holds, because it lives with the person: what they are trying to achieve, what they will do with each possible answer, what they must not touch, how much risk they accept, what would make them call the result good. Collecting cannot close it. An agent that meets such a gap either stops or, more often, fills it with a plausible guess and goes on. The guess then looks like a finding.

The test is: "could a collector find this out?" If yes, it is knowledge. If the honest answer is "only by asking the person", it is understanding.

Some gaps look like one kind and are the other:
- "Which vendors are there?" is knowledge. "Which vendors are you willing to depend on?" is understanding.
- "What does the law require?" is knowledge. "How close to the limit do you want to go?" is understanding.
- "What do users say?" is knowledge. "Whose problem is this meant to solve?" is understanding.

## 4. Choosing the questions

Ask about a gap of understanding when two plausible answers would lead to different work: different questions, different sources, different options, or a different path. Where every plausible answer leads to the same work, state an assumption instead. The person's attention is the scarcest resource in the run, so spend it where it changes something.

- **Five at most, most important first.** Count honestly: a numbered question that asks for three facts is three questions, and the person has to think about each. What does not fit becomes an assumption the person can veto. If even the five most important would not let you write a brief, the request is not ready for a run: say so, and ask the two or three that would let the person restate it.
- **Each question carries its reason and your reading of the choices.** "Who decides, and by when? If it is you alone, I prepare the decision for one reader. If a board decides, the result needs to stand without you in the room." A question with choices can be answered in a word. A bare question makes the person do your work.
- **Ask for the decision behind the request.** "What will you do differently depending on the answer?" is the question that most often changes a run. A request to "research X" is usually a decision in disguise.
- **Ask about stakes plainly**: what a wrong call costs, and whether it can be undone. The answer sets the path.
- **Do not ask what the run is there to find out**, what the person has already said, or whether you may go on.
- **Do not lead.** Offer the readings as equals. If you favour one, say so after listing them.

Then list your assumptions: the inferred entries you will work on unless the person objects. A list of assumptions can be vetoed at a glance, which is cheaper for the person than more questions.

## 5. The opening message, with an example

One message, then end your turn. It has five parts: your reading, the questions, the assumptions, the path and budget you propose, and what happens after the answer. If the harness has a tool for asking questions with choices, use it for the questions and keep the rest as text.

Keep it to what the person can read in about two minutes: 300 to 450 words. The gap analysis holds the detail, and the person can open it. A long opening message gets skimmed, and an assumption that was skimmed is an assumption nobody agreed to. In a test of this skill the first opening message ran to a thousand words, with about a dozen things asked under five numbers. The one below has about 320.

Example. The request was: "should we move the weekly status report from mail to a shared page? figure it out properly".

> **Step 1, Set direction.** No agent has started yet. I have set up the run and saved your request as you wrote it.
>
> **How I read it.** You want to decide between keeping the weekly status report in mail and moving it to a shared page, and you want the decision to rest on evidence, not on a quick opinion.
>
> **Before I start anyone, three questions.** Your answers change what the agents look for.
> 1. **What is the trouble with mail today?** If people do not read the report, the work is about attention. If they read it and cannot find old ones, it is about storage. If you cannot tell who has read it, it is about confirmation. These lead to different options.
> 2. **Who decides, and by when?** If it is you, I prepare the choice for you. If the team must agree, the options also need to show what changes for each member.
> 3. **What is off the table?** For example a new tool that needs buying or installing, or anything that touches personal data.
>
> **What I will assume unless you object.**
> - The report's content stays as it is. Only the channel is in question.
> - Agents may search the public web. They get no access to your mail or your team's files unless you give me files to hand them.
>
> **Path and budget.** A wrong choice here is cheap to undo, so I propose a short full loop: about 20 agent runs, in which you are asked twice more: to set the frame and the criteria after the research, and to decide at the end. If this is more than the matter deserves, say "fast path" and I will prepare one option and one challenge instead.
>
> **Next.** With your answers I write the direction brief, have a second model challenge it, and show it to you to confirm. Then the collectors start.

If the analysis finds nothing worth asking, send the same message without the questions and ask for the go-ahead. The exchange is still needed: the person sees your reading and your assumptions before thirty agents act on them.

## 6. After the answer: brief, challenge, confirmation, pin

**Record the answer** word for word in `raw/01-direction/answers.md`, then `loop.py said <run> 1-answers raw/01-direction/answers.md`. From now on the tool lets you start agents.

If the answer opens a new gap that changes the work, ask once more. Do not loop: after a second round, write down what is still open as an assumption or as an open point in the brief.

**Write the brief** on the form `raw/01-direction/direction-brief.md`:

- Under "The person's words", quote the request and the answers on lines that start with `>`, exactly as saved. The tool compares these lines with the saved files and refuses to pin anything that is not there word for word. Leave out pasted material and name its file instead.
- Write each decision as `- D1.` and each question under it as `  - Q1.`. Number the questions through the whole brief, because the search plan refers to them and the tool checks that every question has a task.
- Tie every question to a decision. A question that no decision needs is a sign of scope creep. A decision with no question is a sign that something is being assumed.
- Word questions so that they do not lean. "How much of the report is read?" and not "Why is the report not read?"
- Put the person's own belief, or yours, under "Starting frame (to be tested, not assumed)". Naming it is what lets the analyst and the verifier watch for a lean towards it.
- Under "Added by the orchestrator", list everything in the brief that the person did not say.
- Keep it short: one to two pages. It is carried in every agent's brief.

**Have it challenged.** This is the first agent of the run, on the model you are not running on. Write a task file that names the draft brief and the files with the person's words, and build the brief:

```bash
python3 -I <skill>/scripts/loop.py brief <run> --label challenge-brief --role challenger --step 1 --model <the other model> --effort high --task raw/01-direction/task-challenge.md
```

Start the agent with exactly the prompt the tool prints. When it is back: `loop.py back <run> challenge-brief`, and read `raw/work/challenge-brief/challenge.md`.

Take each point on its merits. Fix from the person's own words what can be fixed from them. A point that only the person can settle goes to the person. One round is enough: a second challenge of the revised brief mostly finds matters of taste.

**Get the confirmation.** Show the person the brief, what the challenge changed, and the points only they can settle. Keep it readable: the brief itself, then a short list. End your turn.

**Pin.** Save their words, then:

```bash
python3 -I <skill>/scripts/loop.py said <run> 1-confirm raw/01-direction/confirm.md
python3 -I <skill>/scripts/loop.py pin <run> 1 raw/01-direction/direction-brief.md
```

If the person changed the brief in their confirmation, change the file first, and quote their new words in it. Later in the run, Part 1 changes the same way and only that way: new words from the person, `said`, `pin`. The earlier version is kept in `raw/pins/`.

## 7. Full loop or fast path

Propose the path in the opening message. The person chooses.

**Full loop**: all eleven steps. Use it when a wrong decision is costly or hard to undo, when the field is unfamiliar to the person, or when they ask for thoroughness.

**Fast path**: for familiar, urgent or low-stakes work. The person's three gates stay, and so do fresh windows and the record. What shrinks is the spread:

| Steps | Fast path |
|---|---|
| 1 | as always, usually with fewer questions |
| 2 to 5 | one or two collection tasks, or none if the person supplies the facts. Analyst and verifier only if something was collected |
| 6 | the person confirms a short frame and the criteria |
| 7 to 10 | one option worked out by a generator, set beside doing nothing. One challenger on the other model in place of the evaluator seats. No build and test unless it is cheap |
| 11 | the person decides, with the challenge in front of them |

On the fast path you start agents with free-text tasks (`--task`) and write no plans, so the form checks do not apply. Say in the brief, in the person's words or confirmed by them, that the path is fast and why. Say in the hand-off which checks were not made.

Do not take the fast path on your own judgment because the work looks easy. A request that looks easy to you may be the one the person has got wrong twice. And do not let a fast path grow quietly into a full loop: if the first finds show that the matter is bigger than it looked, tell the person and ask.

## 8. When the person wants no stops

"Run it through and show me the result" is a legitimate instruction. It changes two gates and leaves one.

- **Step 1.** The opening exchange still happens. Their instruction can be their answer: record it with `said <run> 1-answers`. After the challenge, if nothing came up that only they can settle, record the same instruction as the confirmation and pin.
- **Step 6.** You fill the frame from the two readings. Quote the person's instruction under "The person's words", and write as the first line of "The problem": "Provisional: set by the orchestrator at the person's request." Record their instruction with `said <run> 6-frame` and pin. Have the frame challenged all the same.
- **Step 11.** You stop. The decision is the person's. Show the provisional frame again, first, because every option was generated and scored under it.

## 9. A start note for a fresh session

If this conversation already carries other work, offer a note that the person can paste into a new session:

```
Use the cognitive-hierarchy-orchestrator skill for this.

My request, word for word:
<the person's words>

Material: <paths or links the person gave>
What I have already said about it: <only the person's own statements, quoted>
```

Put nothing of your own reading into it. The fresh session should do its own gap analysis from the person's words.
