# Criteria version C-3

Written by the lead agent on 14 December 2026, after the three prototypes were built and before any reader, guesser or evaluator ran.

## What changed against C-2

One counting rule of S3 (arrangement). In C-2 the fixed list of statements had one entry for "the data gate and the information gate are run by fixed code". A picture that labels the two gates on two separate lines states two different facts once each, and the single entry counted that as one fact shown twice. C-3 has one entry per gate. The list now has 35 statements.

Everything else is as in C-2: the two must-pass criteria and their 90% marks, the four scored criteria and their weights 3, 2, 2, 2, the total, the rules that drop S1 or S4, the close-call rule, the budget.

## How the fault was found, and why this needs saying

The builder's word counter (scripts/arrangement.js) also prints the arrangement numbers. I ran it on the unfinished prototypes to count the words of each method layer, and so I saw arrangement numbers before the plan was closed. With the --show option, which prints the text behind every statement counted twice, the count for G2 turned out to rest on its two gate labels ("information gate · fixed code", "data gate · fixed code"). The same false count sits in the loop 2 picture.

This is a change to a counting rule made after I had seen a number for one option. It moves G2's S3 up by 1 point (2 points of 90 in the total) and the loop 2 picture's S3 up by 1.

## Guards

- The weights and criteria are unchanged.
- S3 is reported under both lists, C-3 and C-2. If the ranking of the options differs between them, the result is treated as a close call and reported as depending on this change.
- The other statements counted twice were checked by eye with --show: the four check lines on G1's cards are true repeats; in the loop 2 picture "fresh window" and "raw log, as found" are true repeats, and "task brief" is one mention as a hand-on and one as the content of a window, left as counted.

## A limit found at the same time

The code finds no crossing of arrowed lines in the worse copy of the first picture, so S3 is 10 for the first picture and for its worse copy. The plan foresaw this case: it is reported as a limit of S3, which counts crossings, repeats and places and does not see alignment, jogs or detours. Whether the evaluators' first impression (S4) tells the two apart is still open.
