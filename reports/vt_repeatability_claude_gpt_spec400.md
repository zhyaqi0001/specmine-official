# V/T repeatability and cross-model agreement on 400 specifications: Claude vs GPT

## Purpose

This experiment asks whether the frozen v0.3 specification-quality rubric (items V1, V2, T1, T2) yields consistent scores (a) when the same model scores the same documents twice, and (b) when two different models score them. Consistency is used here as one indicator of rubric clarity. **Agreement is not accuracy**: two raters can agree on a wrong score, and a clear rubric can still be applied wrongly by both.

## Sample and inputs

- 400 `spec.md` files (313 OpenSpec, 87 Spec Kit) from 47 repositories; manifest: `vt_repeatability_spec_sample400.json`. This is a selected sample (all eligible Spec Kit files; repository-balanced OpenSpec sampling), not a random sample of the full dataset.
- 19 batches, 4–39 files each, with frozen prompts in `vt_repeatability_spec400_input/` (rubric SHA-256 `70d6b546…`). The prompts were not modified. Each prompt contains the rubric and line-numbered file text.
- GPT results: `vt_repeatability_spec400_gpt61/` (two runs, existing; not re-run).
- Claude results: `vt_repeatability_spec400_claude/` (this study): 38 batch files (`run{0,1}_batch{0..18}.json`), merged `run0.json` and `run1.json`, `score_comparison.csv`, `agreement_summary.json`. Analysis code: `scripts/vt_claude_analysis.py`, which reuses `weighted_kappa` and `summarize` from `scripts/vt_repeatability.py`, so the statistics are computed exactly as for the GPT analysis.

## Run settings

| | Claude (this study) | GPT (existing) |
|---|---|---|
| Model | `claude-sonnet-5-5` (Sonnet 5.5), the model of the session that launched the raters; raters inherited it (no model override) | GPT 6.1, per the GPT README (inherited from its session) |
| Reasoning effort / temperature | Not set explicitly; session default inherited and not recorded. Temperature is not controllable in this setup. | Not recorded |
| Rater | One fresh subagent per (run, batch): 19 batches × 2 runs = 38 subagents, each with a new context | Same design |
| Isolation | Raters were told to read only their own prompt file, not to read other files or previous scores, and to write only their own output. Raters could not see GPT scores or other batches or runs by instruction, but tools were not technically disabled. | Same limitation |
| Task wrapper | Same wrapper text as the GPT later-batch wrapper, with only paths changed. | The two initial GPT batch instructions were longer than the rest. |

The in-prompt instruction says "do not use tools … read files", whereas the raters had to use Read/Write to load the prompt and save the result. This conflict is the same in both experiments.

Run indices (`run0`, `run1`) are arbitrary labels; runs are exchangeable.

### Execution notes (deviations)

- Batch 0 was run first as a pilot (both runs); its structure was checked before the remaining 36 raters were launched.
- The workflow for batches 1–18 was interrupted once and resumed; completed raters were reused from cache, the rest were re-run.
- Two outputs were incomplete and were re-scored by new raters with the same wrapper, overwriting the incomplete files: `run0_batch18` (file not written) and `run1_batch13` (7 of 8 documents). The reason was file incompleteness, not the scores; the first-attempt scores were not examined.
- In `run0_batch4`, seven T2 items scored `NA` omit the `evidence` field (score and reason are present). They were left unchanged.
- No ratings were edited after the fact.

## Validation

Each of the four merged runs (Claude run0/run1, GPT run0/run1) has 400 IDs matching the manifest, and every ID has all four items with a valid score (`0`, `1`, `2`, `U`, `NA`) and a non-empty reason (1,600 scored items per run). Details are in `agreement_summary.json`.

## Method

- **Exact agreement**: proportion of items with identical score labels, including `U` and `NA`; denominator 400 per item and 1,600 pooled.
- **Linear-weighted kappa**: Cohen's kappa with linear weights over ordinal scores 0/1/2, **using only pairs where both scores are numeric**. Its denominator is therefore smaller than the exact-agreement denominator and differs by item and comparison (shown in the tables as "numeric pairs"). Pairs where one rater gives `U`/`NA` and the other a number are counted as disagreements for exact agreement and excluded from kappa.
- Pooled "All" rows pool the four items.
- No confidence intervals were computed. Files from the same repository are not independent, so the figures are descriptive for this sample.

## Results

### 1. Repeatability: Claude and GPT side by side (run0 vs run1 within each model)

Both columns use the same 400 files and the same statistics. GPT figures are from the existing GPT runs, recomputed here with the same code.

| Item | Claude exact | GPT exact | Claude kappa (numeric pairs) | GPT kappa (numeric pairs) |
|---|---:|---:|---:|---:|
| V1 | 93.75% | 82.25% | 0.758 (398) | 0.675 (370) |
| V2 | 81.75% | 83.25% | 0.636 (398) | 0.797 (307) |
| T1 | 82.50% | 99.25% | 0.588 (399) | -0.003 (398) |
| T2 | 81.50% | 84.25% | 0.728 (370) | 0.721 (398) |
| All four pooled | 84.88% | 87.25% | 0.716 (1,565) | 0.781 (1,473) |

Exact agreement has a denominator of 400 per item (1,600 pooled) for both models. Kappa denominators are the numeric-pair counts in parentheses and differ between models because GPT uses `U` more often (V1, V2) and Claude uses `NA` more often on T2.

By tool, pooled over the four items:

| Tool (files) | Claude exact | GPT exact | Claude kappa (numeric pairs) | GPT kappa (numeric pairs) |
|---|---:|---:|---:|---:|
| OpenSpec (313) | 83.95% | 87.38% | 0.685 (1,226) | 0.769 (1,149) |
| Spec Kit (87) | 88.22% | 86.78% | 0.808 (339) | 0.796 (324) |

Disagreements between Claude runs on whether T2 is numeric or `NA` account for 26 of 1,600 pairs (27 `NA` in run0 vs 7 in run1); for GPT, 55 of 1,600 pairs differ in numeric vs `U`/`NA` status (mainly V1 and V2). GPT's T1 kappa is near zero because both runs give 2 to 397 of 400 files, so exact agreement is high while kappa is uninformative.

### 2. Claude vs GPT cross-model agreement

Runs are exchangeable, so all four Claude–GPT run pairings are shown; the first two keep the same run index.

| Pairing | Exact (all four items) | Weighted kappa | Numeric pairs |
|---|---:|---:|---:|
| Claude run0 vs GPT run0 | 66.25% | 0.401 | 1,474 |
| Claude run1 vs GPT run1 | 67.31% | 0.400 | 1,495 |
| Claude run0 vs GPT run1 | 65.12% | 0.373 | 1,475 |
| Claude run1 vs GPT run0 | 68.50% | 0.428 | 1,494 |

Per-item range across the four pairings (denominator 400 per item for exact agreement; numeric pairs 321–398 per item):

| Item | Exact agreement | Linear-weighted kappa |
|---|---:|---:|
| V1 | 66.5–72.0% | 0.192–0.274 |
| V2 | 54.8–60.3% | 0.350–0.462 |
| T1 | 68.8–71.3% | −0.005–0.012 |
| T2 | 64.8–76.5% | 0.424–0.588 |

By tool (pooled, four pairings): OpenSpec exact 66.2–69.7%, kappa 0.375–0.434; Spec Kit exact 61.2–64.7%, kappa 0.335–0.383.

### 3. Score distributions (what drives the disagreement)

Counts over 400 files; run0 / run1.

| Item | Claude | GPT |
|---|---|---|
| V1 | 2: 339/338, 1: 58/59, 0: 1/1, NA: 2/2 | 2: 276/260, 1: 107/117, U: 16/21, NA: 1/2 |
| V2 | 2: 166/197, 1: 231/200, 0: 1/1, NA: 2/2 | 2: 151/142, 1: 170/186, U: 78/70, NA: 1/2 |
| T1 | 2: 283/275, 1: 115/123, 0: 1/1, NA: 1/1 | 2: 397/397, 1: 1/1, U: 1/0, NA: 1/2 |
| T2 | 2: 126/152, 1: 246/240, 0: 1/1, NA: 27/7 | 2: 201/210, 1: 181/176, 0: 16/12, U: 1/0, NA: 1/2 |

Observations, all descriptive:

- **T1**: GPT scores 2 for 397 of 400 files in both runs, whereas Claude scores 1 for about 29–31% of files. Kappa near zero reflects a near-constant GPT rating, not purely random agreement; exact agreement (about 70%) is roughly the share of files where Claude also gives 2. The same skew explains GPT's near-zero within-model T1 kappa despite 99.25% exact agreement.
- **V2**: GPT uses `U` for 70–78 files (17–20%); Claude uses `U` for none. This produces most of the 70–77 numeric/non-numeric disagreements on V2 and the lowest exact agreement.
- **V1 and T2**: Claude gives 2 more often for V1 and rarely 0 for T2 (GPT 12–16 zeros).
- Claude never used `U` in any run on any item; GPT used it on V1, V2 and rarely elsewhere.

### 4. Evidence quality in Claude outputs (not part of the agreement statistics)

The task wrapper asked for "short entries with line numbers" and did not require verbatim excerpts. An automatic check (cited line exists; excerpt is a substring of the cited line or range after trimming backticks and ellipses) found, across 3,037 (run0) and 3,160 (run1) evidence entries, that 336 (11%) and 539 (17%) cite a line number that does not exist in the document, and only 1,379 (45%) and 1,118 (35%) are verbatim substrings of the cited lines. Many entries are paraphrases or English summaries of non-English source text. Scores in this study should therefore be used for agreement analysis only; the evidence strings are not verified quotations. This affects the evidence, not the score agreement figures.

## Interpretation and limitations

- Claude's within-model agreement (84.9% exact, kappa 0.72) is similar to but slightly lower than GPT's (87.3%, 0.78). Both models are reasonably self-consistent on this rubric, with V2 and T1 the least stable for Claude.
- Cross-model agreement (65–69% exact, kappa about 0.37–0.43) is clearly lower than either model's own repeatability. The same documents received systematically different score distributions from the two models, mainly on T1 (Claude stricter) and V2 (GPT often uses `U`, Claude does not). This suggests that the rubric's anchors for T1, and for when evidence is insufficient (`U`) on V1/V2, are applied differently across models, but this study cannot say which model is right.
- Pooled kappa mixes four items with different score distributions and denominators; per-item values are more informative. Near-zero kappa on T1 occurs with extremely skewed marginals and should not be read as total disagreement.
- Only one model family per side and one session each; neither side was compared with human or reference scores, so accuracy and rubric validity are not assessed.
- Rater instructions, tool availability and subagent harness are comparable but not identical to the GPT run (see Run settings); reasoning effort was not recorded for either side. Small settings differences could contribute to differences between the two models.
- The sample is selected, repository-clustered, and contains 313 OpenSpec and 87 Spec Kit files. No confidence intervals are provided; differences of a few percentage points between Claude and GPT repeatability should not be over-interpreted.
- The earlier 40-file pilot used a different sample and setup and is not directly comparable.
