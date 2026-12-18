# Loop 2 direction brief: a context-management layer

## Purpose
Add a layer to the workflow diagram from loop 1 that shows how context is managed: what each step sees, what crosses each hand-off, where drift and run-to-run variation enter, and what keeps them in check.

## End state
One revised diagram. A reader can point at any step and say what is in that step's context, what it hands on, and what protects it from drift and from chance variation.

## Limits
- Build on the loop 1 diagram; do not redraw the process from scratch.
- Prefer studies from 2025 and 2026. Older work only where it is the origin of a finding.
- Collection through Firecrawl. Keep to roughly the spend of loop 1.
- A layer claim is kept only if two or more independent sources support it.

## Decisions the layer must settle, and the questions tied to each

Decision A. What goes into a step's context, and what is kept out?
- Q1. What do recent studies show about how output quality changes as the context grows, fills with distractors, or buries the relevant part?
- Q2. What context practices do teams that run agents in production report (writing state outside the context, selecting, compressing, isolating)?

Decision B. What crosses a hand-off between steps or agents?
- Q3. What is lost or corrupted when work passes through summaries, memories and other agents, and how does an early error travel?

Decision C. Where does a long run drift, and where is it pulled back?
- Q4. What is known about drift inside a long run (goal, instruction, role, quality over many turns), and which counter-measures have evidence?
- Q5. What changes between runs without anyone changing the process (model updates, stale memory, stale assumptions in the harness)?

Decision D. Where is chance variation unwanted, and where is it useful?
- Q6. How large is run-to-run variation in model output and agent behaviour, what causes it, and what does it do to evaluation?
- Q7. Which methods reduce variation or put it to use (repeated runs, voting, independent judges, fixed seeds, replay)?

## Starting frame (to be tested, not assumed)
- The hierarchy is already a context scheme: each level up should carry fewer tokens with more meaning.
- Variation looks useful in the diverging phases and harmful in the converging ones.
- The direction brief and the problem frame look like the anchors a drifting run should be pulled back to.
