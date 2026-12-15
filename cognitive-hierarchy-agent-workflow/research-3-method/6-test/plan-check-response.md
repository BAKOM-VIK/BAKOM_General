# What the plan check changed (before any reader ran)

The checker (a separate agent, model opus) reported 16 faults in plan-check.md. By its trace it read the six files it was given and wrote one file.

Taken:
- 1 (step labels counted as repeated facts): step names and the names of loops and the fast path are off the list. 34 statements remain.
- 2 (the lead agent widens keys after seeing answers): keys are frozen when the try-out starts. Later misses go, without the picture's name, to a separate agent that decides whether the answer states the fact.
- 3 and 10 (the hidden-layer case fails by construction; about a third of the first-view points can be answered from general knowledge): the hidden-layer case is dropped. Two sessions with no picture answer every question; what either earns is removed from every score.
- 4 (the "how is a skip noticed" keys fit any generic answer): the keys now need "code", "trace", and "fan-out" or "gate".
- 7 (paraphrases no pattern accepts): added.
- 8 ("reframe" earned the "frame" point): fixed.
- 11 (one reader of loop1less against two of loop1): compared with the same model's reading of loop1. The copy-maker was not given the questions; checked from its trace.
- 12 (loops, fast path, fresh window and Execute's results sat in a must-pass group the frame does not name): moved to group L, recorded only. M2 is now 18 points a reader.
- 13 (close-call rule fixed at 4.5 points and no rule for the third reader): 5% of the maximum in force; the third reader's points are pooled.
- 14 (six pictures in one evaluator session anchor each other): one picture per session, twelve sessions.
- 15 (question N4 presumed a ring or a hollow dot): reworded.
- 16 (the worse copy can only differ in crossings on S3): stated as a limit.

Taken in another form:
- 5 (a rule stated once costs 1.5, a rule repeated four times costs 1): the weights come from the frame, set before any option existed, so they stay as the main reading. S3 is reported three ways, and a ranking that depends on the choice counts as a close call.
- 6 (the procedure names are not in the content pack and could be guessed from the step names): the names come from the shared content model and are the same in all three prototypes. Whether they can be guessed is settled by the no-picture sessions.

Not taken:
- 9 ("not shown" would be accepted as "no"): the scorer tests "not shown" before "no". The checker was told the rule in words and could not see the code.
