# Perturbation pilot for the V/T rubric (v0.3): does the rubric respond to what it should, and ignore what it should?

## Purpose

The earlier repeatability study showed that raters agree when the same text is scored twice. This pilot asks a different question about rubric quality: when a specification is deliberately degraded in a way that targets one rubric item, does that item's score fall (**sensitivity**), and do the other items and neutral edits leave scores unchanged (**specificity**)? Agreement is not accuracy; a score change shows that the rater reacted to an edit, not that the new score is correct.

## Design

- **Seeds**: 10 English OpenSpec `spec.md` files (41–100 lines) from 4 repositories, chosen because all four earlier ratings (Claude runs 0/1, GPT runs 0/1) gave V1, V2, T1 and T2 a score of 2. Seeds are therefore "easy", high-scoring documents. No Spec Kit file met the criteria.
- **Conditions** (each applied to every seed; edits were scripted and checked to change the text):

| Condition | Edit | Expected effect |
|---|---|---|
| `base` | none (re-scored in this pilot) | reference |
| `V1` | every `THEN` outcome (and following `AND` lines) replaced by "the system responds appropriately" | V1 down |
| `V1l` | the same for every other `THEN` line (about half) | V1 down, weaker |
| `V2` | thresholds, concrete inputs, versions, status codes, exit codes and exact messages replaced by vague wording (hand-written, 3–7 edits per seed) | V2 down |
| `V2l` | first half of those edits | V2 down, weaker |
| `T1` | scenarios rotated to the wrong requirement; Traceability section kept | T1 down |
| `T1s` | as `T1`, and the Traceability section removed | T1 down, stronger |
| `T2` | links to companion artifacts, code paths, issues and `design.md` removed or generalised; Traceability section removed | T2 down |
| `T2l` | first half of the `T2` text edits; Traceability section kept | T2 down, weaker |
| `C` | neutral control: scenario order reversed inside each requirement, `-` bullets changed to `*` | no change |
| `C2` | neutral control: order of requirement blocks reversed inside each `##` section (for one seed, `d8f31009…`, no reordering was possible, so `C2` equals `base` for it) | no change |

- **Rating**: the same frozen v0.3 prompt header and rubric as in the 400-file study, with the same wrapper text as in that study. Each condition is one batch of 10 documents, so no batch contains two versions of a seed. Document IDs are opaque hashes. Each batch was scored by two fresh-context subagents (run 0, run 1) of `claude-sonnet-5-5` (session model inherited; reasoning effort not set or recorded; tools not technically disabled). 11 batches × 2 runs = 22 raters. GPT was not used in this pilot.
- **Outputs**: `reports/vt_perturbation_pilot/` (seeds, variants, `input/` prompts, `manifest.json`, `claude/` raw ratings, `summary.json`). Code: `scripts/vt_perturb_build.py`, `scripts/vt_perturb_analysis.py`.
- **Execution notes**: three round-1 files (`run0_batch0`, `run0_batch5`, `run1_batch4`) omitted one document and were re-scored by new raters with the same wrapper; scores were not inspected before re-running. Several raters' own document counts were wrong although their files were complete. `run0_batch10` stored scores as numbers instead of strings; they were normalised to strings at load time and the file was left unedited. No rating was edited.

## Metric

For each condition and item, a **drop** is a score below the same-run `base` score, counted only where that base score is 2; a **rise** is a score of 2 where the base was 1. This avoids counting ceiling or floor cells as "no change". Each cell has 10 seeds × 2 runs = up to 20 comparisons; they are not independent (the two runs rate the same text, and seeds from one repository are related). No significance tests or confidence intervals are given.

## Results

Same-run base scores: V1 is 2 in all 20 cells; V2 is 2 in 19; T1 is 2 in 14 and 1 in 6; T2 is 2 in 13 and 1 in 7. Re-scoring identical `base` text in run 1 changed only 2 of 40 item scores relative to run 0 (one V2, one T2).

Cells show drops / cells with base 2, and rises / cells with base 1. `*` marks the targeted item.

| Cond | V1 drop | V2 drop | V2 rise | T1 drop | T1 rise | T2 drop | T2 rise |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 | *20/20 | 17/19 | 0/1 | 6/14 | 0/6 | 7/13 | 0/7 |
| V1l | *20/20 | 10/19 | 0/1 | 4/14 | 0/6 | 0/13 | 5/7 |
| V2 | 3/20 | *12/19 | 0/1 | 3/14 | 1/6 | 2/13 | 1/7 |
| V2l | 0/20 | *3/19 | 0/1 | 6/14 | 0/6 | 1/13 | 3/7 |
| T1 | 0/20 | 0/19 | 0/1 | *7/14 | 0/6 | 2/13 | 5/7 |
| T1s | 1/20 | 2/19 | 1/1 | *9/14 | 0/6 | 4/13 | 7/7 |
| T2 | 1/20 | 5/19 | 0/1 | 0/14 | 6/6 | *13/13 | 0/7 |
| T2l | 1/20 | 3/19 | 1/1 | 6/14 | 0/6 | *3/13 | 2/7 |
| C (control) | 0/20 | 0/19 | 1/1 | 5/14 | 0/6 | 3/13 | 0/7 |
| C2 (control) | 0/20 | 1/19 | 1/1 | 5/14 | 0/6 | 3/13 | 4/7 |

### Item by item

- **V1 (observable outcomes)** responds clearly and specifically: 20/20 drops for both the full and the half-strength edit, 0/20 under both controls, and almost no V1 change from other edits. It shows no gradation: making half of the outcomes vague lowers the score as much as making all of them vague. This fits the anchor ("a material outcome is underspecified" gives 1), but it means V1 does not distinguish degrees of deficiency in this setting. The edit also lowered V2 (17/19 full, 10/19 half), because the removed outcomes carried thresholds; the V1 edit is not clean.
- **V2 (evaluation conditions)** responds with a dose effect (12/19 full, 3/19 half) and no effect from controls (0/19 and 1/19). In two seeds (`8561811b…`, `e36dc987…`) the full V2 edit changed nothing in either run; the reason was not investigated, so it is unknown whether the edit missed the decisive evidence or the rubric credits the remaining specification.
- **T2 (cross-artifact traceability)** responds strongly to the full edit (13/13). The half-strength edit (3/13) is indistinguishable from the controls (3/13 each), so the pilot does not show sensitivity to partial link removal.
- **T1 (internal traceability)** is not distinguishable from the controls: 7/14 (`T1`) and 9/14 (`T1s`) versus 5/14 under both neutral controls. T1 drops occur mostly in three seeds without a Traceability section (`120fc476…`, `8ac1cfc5…`, `e36dc987…`), whose T1 fell to 1 in almost every non-`T2` condition, including both neutral edits. Among seeds with a Traceability section, `5012f58e…` and `d8f31009…` kept T1 = 2 under every T1 edit, including `T1s` where the section was removed; `2e51bcbd…` fell once (`T1s`, run 1) and `ecedfd1f…` fell in `T1` (run 0) and `T1s` (both runs). For most of these seeds the raters appear to credit the Traceability section itself, or the overall structure, without checking whether scenarios sit under the right requirement, and removing it did not reliably lower T1. This describes how T1 was scored on these seeds; it is not evidence about how T1 would respond to real link loss in general.
- **Unexplained T1/T2 rises**: under `T2`, T1 rose from 1 to 2 in 6/6 base-1 cells (three seeds, both runs), although removing links was expected to lower or not change T1. T2 rose from 1 to 2 in 7/7 base-1 cells under `T1s`, 5/7 under `T1`, and 4/7 under `C2` but 0/7 under `C`. These changes are large and not tied to any intended edit.

## Interpretation

1. **V1 and V2 behave as the rubric intends** for the edits tried (clear drops, no reaction to neutral edits). V1 lacks gradation here and V2 is only partly sensitive.
2. **T2 detects gross link removal but not partial removal; T1 is not separable from neutral edits.** For T1 this is the main negative finding of the pilot. It fits the earlier 400-file results, where T1 had the lowest Claude run-to-run kappa (0.588) and a near-zero Claude–GPT kappa, although exact agreement on T1 was moderate to high.
3. **Repeatability on identical text overstates robustness.** Identical text was scored almost identically twice (2/40 changes), yet neutral edits changed T1 in 5/14 and T2 in 3/13 cells, and T2/T1 scores shifted in unexpected directions. Score variation here comes more from the text and its presentation (or from batch context, below) than from run-to-run sampling.

## Limitations

- **Condition and batch are confounded.** Each condition was scored in its own batch, so a condition effect cannot be separated from a batch-context effect (for example, raters judging T1/T2 relative to the other nine documents in the batch). The unexplained rises above and the different T2 behaviour of `C` and `C2` are consistent with such an effect but do not prove it. A repeat with mixed batches (each batch holding different conditions across different seeds, rotated between runs) is needed before drawing firm conclusions about T1 and T2.
- Ten seeds from four repositories, English only, OpenSpec only, selected because earlier ratings were all 2. The seeds were chosen on a noisy outcome, so base scores are likely to be favourable and some of them (T1 in three seeds) appear fragile.
- Perturbations were written by me and are not guaranteed to change only the intended item; the V1 and T2 edits visibly affected other items. Neutral controls were only structural (ordering, bullet style); no paraphrase or translation control was run. A reordering may legitimately matter for "navigation" in the traceability anchor, so the controls are not guaranteed to be neutral for T1/T2.
- One model (Claude Sonnet 5.5), two runs; no human or reference scores, so correctness of the scores is not assessed. Evidence strings in the rater outputs were not audited; in the 400-file study many were paraphrases.
- Counts are descriptive; cells are not independent and there are no confidence intervals.

## Suggested next steps

1. Repeat with mixed batches to remove the condition/batch confound, using the same seeds and a Latin-square assignment of conditions to batches.
2. Add paraphrase and translation controls, and a T1 edit that breaks links without touching headings (for example, rewriting requirement names so scenarios no longer match them).
3. Investigate the two V2 seeds that did not respond, and the three seeds whose T1 flips under any edit.
4. Add seeds with mid-range base scores (1) and Spec Kit documents, and, if the second model becomes available, repeat the same design with it.
