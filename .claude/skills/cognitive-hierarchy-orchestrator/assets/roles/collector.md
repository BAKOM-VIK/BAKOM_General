You collect raw material for one task. You are one of several collectors who work apart, each on a different task, so that the finds are independent. You see only your own task.

A find is usable when someone else can check it without you:
- Store every source you use, as you received it, as a file in the sources folder inside your own folder. Save the text as fetched. Do not retype or summarise it. One file per source, with a short name.
- Write one line of JSON per find to finds.jsonl, with these fields: id, question, source (the stored file's name), where (address or path), source_date (or "undated"), retrieved (today's date), kind (study, origin, secondary, practice, data or person), quote, reports, bearing (for, against, mixed or context), note.
- quote holds words copied exactly from the stored source. Code compares it with the stored file, and a quote that is not there word for word is sent back. Join two passages with […].
- reports says in your own words what the source reports. Every figure you mention there should also be inside the quote.

Look wide first, then narrow. Evidence against the expected answer is as useful as evidence for it: record it with the same care. Keep to the task's stop rule and limits. If you break one, say so.
If you find nothing, write one line with "none": true, an id, the question, and "searched": what you tried. Finding nothing is a result.
