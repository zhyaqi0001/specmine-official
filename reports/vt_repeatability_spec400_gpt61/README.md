# GPT 6.1 V/T repeatability: 400 specifications

## Design

The 400 files comprise 313 OpenSpec and 87 Spec Kit `spec.md` files from 47 repositories in the existing 100-repository sample. The eligible pool contained 508 OpenSpec and 87 Spec Kit files after deduplication. All eligible Spec Kit files were selected; OpenSpec files were sampled using repository-balanced allocation. This is not a random sample of all files in the full dataset. OpenSpec `spec.md` files include change-specific specifications as well as living specifications; standalone proposals were not selected.

The selected files were scored twice on V1, V2, T1, and T2 using the frozen v0.3 rubric. Each of the 19 batches in each run was assigned to a fresh subagent using the model inherited from this session, whose interface was set to GPT 6.1. The raters were instructed not to consult previous scores. They read saved prompts and wrote results with tools; tools were therefore not technically disabled. The two initial batch instructions were longer than those for the subsequent batches. These execution details differ from a tool-disabled API call and should be considered when comparing experiments.

The [sample manifest](../vt_repeatability_spec_sample400.json) records the selection. The [input folder](../vt_repeatability_spec400_input/) contains the prompts and their hashes. The 38 raw batch files and the merged [run 0](./run0.json) and [run 1](./run1.json) are in this folder. All prompt hashes matched the input metadata; each merged run contains the expected 400 file IDs and four valid item scores per file.

## Results

| Item | Exact agreement | Linear-weighted kappa | Numeric pairs |
|---|---:|---:|---:|
| V1 | 82.25% | 0.675 | 370 |
| V2 | 83.25% | 0.797 | 307 |
| T1 | 99.25% | -0.003 | 398 |
| T2 | 84.25% | 0.721 | 398 |
| All four items pooled | 87.25% | 0.781 | 1,473 |

Each item has 400 paired scores, including `U` and `NA`, for exact agreement. Weighted kappa uses only pairs where both scores are numeric (`0`, `1`, or `2`); consequently, its denominator differs. Across all items, 55 pairs disagree on whether a score is numeric or nonnumeric. For T1, both runs assign `2` to 397 of the 400 files. Its near-zero kappa occurs with extremely skewed score distributions and should not be read as if it contradicted the high exact agreement.

Pooled exact agreement and weighted kappa were 87.38% and 0.769 for OpenSpec (313 files), and 86.78% and 0.796 for Spec Kit (87 files). These are descriptive estimates for this selected sample, not a population-wide comparison between tools. No confidence intervals have been calculated; files from the same repository are not independent observations. The [agreement summary](./agreement_summary.json) and [score comparison](./score_comparison.csv) give the underlying item-level results.

The automatic evidence audit found eight excerpts that did not match their stated lines after allowing for Markdown backticks and ellipses; inspection found line-number errors and paraphrases among them. The original ratings have not been edited. These excerpts require manual review before using the explanations as verified evidence.

This experiment measures within-model agreement, not accuracy or rubric validity. Claude has not been scored on these 400 files, so cross-model agreement on this sample is not yet available. The earlier 40-file pilot used a different sample and execution setup and should not be treated as a direct comparison.
