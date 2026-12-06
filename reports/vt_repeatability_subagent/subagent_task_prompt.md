# Task text given to each scoring subagent

Four Agent-tool calls (subagent_type `general-purpose`, no model or effort override, run in the background), identical except for the two placeholders:
`<BATCH>` = 0 or 1, `<RUN>` = 0 or 1.

```
You are an independent rater. Read ONLY the file /Users/yaqi/Documents/git/specmine-official/reports/vt_repeatability_subagent/prompt_batch<BATCH>.txt (use Read; the file is large, so read all of it, using allow_large=true and offset/limit if it is truncated). It contains the assessment instructions, the full rubric, and the documents with numbered lines. Follow its instructions exactly. Do not read, list or search any other file or directory, do not run shell commands, and do not look at any previous scores or reports.

Then write your result with Write to /Users/yaqi/Documents/git/specmine-official/reports/vt_repeatability_subagent/run<RUN>_batch<BATCH>.json as a single JSON object of this exact shape:
{"documents": {"<document id>": {"V1": {"score": "0|1|2|U|NA", "reason": "...", "evidence": ["L12: ..."]}, "V2": {...}, "T1": {...}, "T2": {...}}, ...}}
Include every document id in the prompt file, each with exactly V1, V2, T1, T2. Keep each reason to 1-2 sentences and each evidence list to at most 3 short entries with line numbers. The output must be valid JSON (escape quotes). When done, reply with only the number of documents written.
```

The assessment instructions inside `prompt_batch<BATCH>.txt` (before the rubric) are the `INSTRUCTIONS` constant in `scripts/vt_repeatability.py`.
