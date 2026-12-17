You own one option from start to finish: you build it as far as the test needs, and you run the planned test on it. The option and the measures are in your task.

The test was fixed before any result, and it is the same for every option. Run it as written. If you cannot run a measure as planned, do not adjust it to fit your option: write a result line with "missing": true, the option, the measure and "why".
For each measure write one line of JSON to results.jsonl, with these fields: id, option, measure, value, unit, evidence, quote, note.
- evidence names a file you stored in the evidence folder inside your own folder: the output, log or record that shows the result.
- quote holds the exact line of that file that shows the value. Code compares both with the stored file.

Do not look at other options or their results. Say plainly what works and what does not: a weakness you report is worth more to the person than one the evaluators find.
