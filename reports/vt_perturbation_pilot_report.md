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
- **Outputs**: `reports/vt_perturbation_pilot/` (seeds, variants, `input/` prompts, `manifest.json`, `claude/` raw ratings, `summary.json`) and, for the mixed-batch repeat described below, `reports/vt_perturbation_mixed/` and `reports/vt_perturbation_mixed2/`. Code: `scripts/vt_perturb_build.py`, `scripts/vt_perturb_analysis.py`, `scripts/vt_perturb_mixed_build.py`, `scripts/vt_perturb_mixed_analysis.py`, `scripts/vt_perturb_mixed2_build.py`, `scripts/vt_perturb_combined_analysis.py`.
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

## Mixed-batch repeat (removes the condition/batch confound)

In the first design each condition occupied its own batch, so condition and batch context were confounded. The repeat uses a reduced set of conditions (`base`, `T1s`, `T2`, `C`, `C2`; V1 and V2 were not repeated) on the same seeds and the same variant texts. Each batch holds 10 documents: each of the five conditions for two different seeds, so every seed appears once per batch and its five versions fall in five different batches. The assignment differs between run 0 and run 1, and documents are ordered by an opaque hash. 5 batches × 2 runs = 10 fresh raters (same model, wrapper and settings as above, plus one added sentence asking for scores as JSON strings). `run1_batch4` omitted one document and was re-scored by a new rater; the rater's own document count was wrong, but its file was complete. No rating was edited.

Drops are against the same-run base score of the same seed (base 2 only); rises where the base was 1. Mixed batches, then the earlier single-condition batches for the same conditions and texts:

| Cond | Batches | V1 drop | V2 drop | T1 drop | T1 rise | T2 drop | T2 rise |
|---|---|---:|---:|---:|---:|---:|---:|
| T1s | mixed | 0/20 | 0/20 | *13/16 | 0/4 | 8/14 | 4/6 |
| T1s | single | 1/20 | 2/19 | *9/14 | 0/6 | 4/13 | 7/7 |
| T2 | mixed | 1/20 | 4/20 | 6/16 | 1/4 | *13/14 | 1/6 |
| T2 | single | 1/20 | 5/19 | 0/14 | 6/6 | *13/13 | 0/7 |
| C | mixed | 0/20 | 0/20 | 2/16 | 1/4 | 2/14 | 1/6 |
| C | single | 0/20 | 0/19 | 5/14 | 0/6 | 3/13 | 0/7 |
| C2 | mixed | 0/20 | 0/20 | 1/16 | 4/4 | 4/14 | 3/6 |
| C2 | single | 0/20 | 1/19 | 5/14 | 0/6 | 3/13 | 4/7 |

Batch context moved scores for identical text. Comparing the same document text scored in a mixed batch and in the single-condition batch of the same run, labels changed for T1 in 4 of 20 `base` cells and in 6/20 (`C`), 9/20 (`T2`) and 10/20 (`C2`) cells of the other conditions; changes for V1 and V2 were 0–2 of 20 and for T2 were 1–6 of 20. In the mixed layout, `base` T1 also differed between run 0 and run 1 for 4 of 10 seeds (0 of 10 in the single-condition layout), although the text was identical, because the other documents in the batch differed.

What changed relative to the first design:

- **T1 becomes sensitive and specific.** `T1s` lowered T1 in 13/16 cells, whereas the neutral controls lowered it in 2/16 and 1/16. The earlier statement that T1 could not be separated from neutral edits was largely produced by batch context (control drops were 5/14 then).
- **T2 stays sensitive**: 13/14 drops against 2/14 and 4/14 under the controls.
- **The unexplained rises mostly vanish**: under `T2`, T1 rose in 1/4 base-1 cells (6/6 before); `C` and `C2` no longer disagree about T2 as strongly.
- **Off-target effects remain.** `T2` lowered T1 in 6/16 cells and V2 in 4/20, and `T1s` lowered T2 in 8/14 cells. Both edits remove the Traceability section, which carries links to proposal, design and tasks as well as requirement mapping, so neither edit isolates a single item.

### Second seed set (10 additional seeds, same conditions and layout)

To enlarge the sample, 10 further English OpenSpec seeds were added and scored with the same five conditions, the same mixed layout and the same wrapper (10 raters; `run0_batch2` omitted two documents and was re-scored by a new rater with the same wrapper). Selection was the same in spirit: T1 and T2 were 2 in all four earlier ratings (for 9 seeds all four items were 2). The set is highly clustered: 7 seeds come from one repository (`dougis-org/session-combat`), 2 from `tatargabor/set-core` and 1 from `UlisesF04/ProyectoEscuela`. A Spec Kit candidate was dropped because its structure (no requirement/scenario blocks) does not fit the scripted edits, so Spec Kit is not covered. For one seed (`8faaaf0b…`) `T1s` removed only the Traceability section because the document has a single scenario-bearing block; the T2 edits for several seeds consisted only of the design-document sentence plus the Traceability section.

| Cond | Seeds | V1 drop | V2 drop | T1 drop | T1 rise | T2 drop | T2 rise |
|---|---|---:|---:|---:|---:|---:|---:|
| T1s | second set | 0/20 | 2/20 | *15/19 | 0/1 | 11/18 | 0/1 |
| T1s | pooled (20) | 0/40 | 2/40 | *28/35 | 0/5 | 19/32 | 4/7 |
| T2 | second set | 1/20 | 0/20 | 13/19 | 0/1 | *17/18 | 0/1 |
| T2 | pooled (20) | 2/40 | 4/40 | 19/35 | 1/5 | *30/32 | 1/7 |
| C | second set | 0/20 | 0/20 | 1/19 | 0/1 | 3/18 | 0/1 |
| C | pooled (20) | 0/40 | 0/40 | 3/35 | 1/5 | 5/32 | 1/7 |
| C2 | second set | 0/20 | 1/20 | 2/19 | 0/1 | 3/18 | 0/1 |
| C2 | pooled (20) | 0/40 | 1/40 | 3/35 | 4/5 | 7/32 | 3/7 |

The second set reproduces the first: the targeted item drops far more often than under the neutral controls (T1 28/35 against 3/35 and 3/35; T2 30/32 against 5/32 and 7/32, pooled), and the targeted drop occurred in at least one run for every seed whose base score was 2, except `T1s` on one seed (`d8f31009…`, no drop in either run). The per-seed pattern is printed by `scripts/vt_perturb_combined_analysis.py`. The cross-effects are, if anything, larger in this set: the `T2` edit lowered T1 in 13/19 cells and the `T1s` edit lowered T2 in 11/18. Both edits remove the Traceability section, which these documents use for both internal mapping and links to proposal, design and tasks, and raters credit it for both items. Base-score stability was higher in this set (T1 differed between runs for 1 of 10 seeds, against 4 of 10 in the first set).

## Interpretation

1. **V1 and V2 behave as the rubric intends** for the edits tried (single-condition batches only, first 10 seeds): clear drops and no reaction to neutral edits. V1 lacks gradation here (half-strength equals full strength) and V2 is only partly sensitive (two seeds never reacted).
2. **T1 and T2 react to the edits aimed at them and not to neutral reordering.** With batch context controlled and 20 seeds, T1 fell in 28/35 cells under `T1s` against 3/35 under each control, and T2 in 30/32 cells under `T2` against 5/32 and 7/32. In the single-condition design, partial T2 removal was indistinguishable from the controls (3/13 against 3/13), and the T1 result looked noise-like; the latter was largely a batch-context artefact.
3. **The two traceability items are not separated by these edits.** Both edits delete the Traceability section, and each lowered the other item often (`T2`→T1 in 19/35, `T1s`→T2 in 19/32). In these OpenSpec documents the section functions as the traceability evidence for both items, so the rubric (or the raters' use of it) credits one artefact for both internal and cross-artifact traceability. It remains unknown whether a document with real mis-assigned scenarios but an intact Traceability section would lose T1, because the scenario-only `T1` edit was not repeated in mixed batches.
4. **Scores depend on the other documents in the batch, especially for T1 in the first mixed set.** Identical text changed T1 in 4/20 cells and `base` T1 differed between runs in 4/10 seeds when batch composition differed, whereas identical text in an identical layout was scored almost identically (2/40 changes). The second set was more stable (1/10 seeds), so the size of this effect is not settled. If T1 comparisons across batches matter, a fixed protocol (for example one document per call, or fixed calibration documents in every batch) is advisable.

## Limitations

- Twenty seeds from five repositories, English only, OpenSpec only, selected because earlier ratings were all 2 (for T1 and T2 at least). The seeds were chosen on a noisy outcome, so base scores are favourable, and the sample is clustered (11 of the 20 seeds come from one repository, `dougis-org/session-combat`). No Spec Kit documents are covered.
- The mixed-batch sets cover only five conditions; V1/V2 and the light versions (`V1l`, `V2l`, `T2l`) rest on single-condition batches that were confounded with batch context and on the first 10 seeds only. V1 and V2 results should be repeated in mixed batches before being relied on.
- Perturbations were written by me and do not isolate single items: the V1 edit also lowered V2 (17/19), and the `T1s` and `T2` edits remove the same Traceability section and therefore affect each other's items. Controls were structural only (ordering, bullet style); no paraphrase or translation control was run, and reordering may legitimately matter for "navigation" in the traceability anchor.
- One document (`ecedfd1f…`) was omitted by raters in four output files (three in the single-condition design, one in the first mixed set), and `run0_batch2` of the second mixed set omitted two other documents; all were re-scored. The cause was not investigated, and omissions by position or content could bias which documents get scored.
- One model (Claude Sonnet 5.5), two runs; no human or reference scores, so correctness of the scores is not assessed. Evidence strings were not audited; in the 400-file study many were paraphrases.
- Counts are descriptive; cells are not independent (two runs of the same texts, seeds from the same repositories) and there are no confidence intervals.

## Suggested next steps

1. Add a T1 edit that breaks scenario-to-requirement links without touching the Traceability section (for example renaming requirements so scenarios no longer match them), and a T2 edit that removes only external links while keeping any internal mapping, so the two traceability items can be told apart.
2. Repeat V1, V2 and the light versions in mixed batches.
3. Add paraphrase and translation controls, and seeds from other repositories, mid-range base scores and Spec Kit documents.
4. If a second model becomes available, repeat the same mixed design with it.
