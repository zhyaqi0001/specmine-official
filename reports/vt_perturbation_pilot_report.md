# Perturbation study of the V/T rubric (v0.3)

## 1. Question and short answer

**Question.** Does the rubric's score react when a specification is deliberately made worse in the way one item describes (sensitivity), and stay put when the edit is irrelevant or purely cosmetic (specificity)? This complements the earlier repeatability study, which only showed that raters agree when the *same* text is scored twice.

**Short answer** (Claude Sonnet 5.5 as rater; 30 English OpenSpec documents; details and caveats below):

| Item | What was done to the document | Score fell | Cosmetic edits (controls) |
|---|---|---|---|
| V1 observable outcomes | Scenario outcomes made vague ("the system responds appropriately") | 20/20 cells; also when only half were made vague (20/20) | 0/20 |
| V2 evaluation conditions | Thresholds, inputs, versions, status codes made vague | 11/20 cells; 1/20 for a half-strength edit | 0/20 |
| T1 internal traceability | Scenarios moved under the wrong requirement; Traceability section optionally deleted | 40/48 cells (with section deleted); 10/13 (section kept) | 6/48 and 7/48 |
| T2 cross-artifact traceability | Links to design/tasks documents, code paths, issues and the Traceability section removed | 47/49 cells | 7/49 and 7/49 |

(Cells are document × run, counted only where the unedited document scored 2. V1/V2 are from mixed batches on the first 10 documents only; T1/T2 on up to 30.)

1. **The four items react to edits aimed at them and mostly ignore cosmetic edits.** This holds for T1 and T2 at the level of documents as well as cells (Section 4).
2. **T1 and T2 can be told apart.** Mis-assigning scenarios while keeping the Traceability section lowered T1 (10/13) and not T2 (0/17).
3. **The Traceability section counts as evidence for both T1 and T2.** Deleting it lowers both, so a T1 score is not independent of whether such a section exists.
4. **A score depends partly on which other documents are in the same batch**, especially for T1. Agreement between repeated runs on identical text in an identical batch therefore overstates how robust a score is to how documents are grouped.
5. **V1 reacts to any removal of outcomes, whereas V2 reacts only when the removed detail matters for the check.** Making half of the outcomes vague lowers V1 as much as making all of them vague; V2 reacts clearly to the full edit (11/20) and hardly to the half edit (1/20), and in 4 of 10 documents it never reacted, where the raters noted the removed details did not prevent a check (Section 3.3). Removing outcomes also lowers V2 (19/20), whereas removing V2 details hardly lowers V1 (3/20).
6. **The sample is large enough for the T1/T2 headline result but small for the rest** (V1/V2 on 10 documents, the T1-only edit, the cross-effects); Section 4 says what more is worth running.

Consistency is not correctness: a score that reacts to an edit shows the rater noticed it, not that the new score is right. No human reference scores were used.

## 2. How the study was done

**Idea.** Take a specification that all earlier ratings gave a 2, damage one aspect in a controlled way, have fresh raters score the original and the damaged versions, and count how often the targeted item drops, compared with edits that should not matter.

**Documents ("seeds").** 30 English OpenSpec `spec.md` files (41–126 lines) from 8 repositories, taken from the 400-file sample, in three sets (10 + 10 + 10). Each was picked because earlier Claude and GPT ratings had given it a 2 on the items being tested (all four items for the first 20; T1 and T2 for the last 10), so there is room to fall. Spec Kit files were not usable (almost none met the criteria and their structure does not fit the scripted edits).

**Edits** (each applied to every seed; scripts: `scripts/vt_perturb_build.py`, `..._mixed2_build.py`, `..._mixed3_build.py`):

| Condition | Edit | Expected |
|---|---|---|
| `base` | none, re-scored in the same setting as the others | reference |
| `V1` | every `THEN` outcome (and following `AND` lines) replaced by "the system responds appropriately" | V1 down |
| `V1l` | the same for every other `THEN` line (about half) | V1 down, less |
| `V2` | thresholds, concrete inputs, versions, status codes, exit codes and exact messages replaced by vague wording (hand-written, 3–7 edits per document) | V2 down |
| `V2l` | first half of those edits | V2 down, less |
| `T1` | scenarios rotated to the wrong requirement; Traceability section kept | T1 down |
| `T1s` | as `T1`, and the Traceability section deleted | T1 down |
| `T2` | links to design/tasks/proposal documents, file links, issue numbers, code paths and the Traceability section removed (hand-written for the first 20 documents, rule-based for the last 10) | T2 down |
| `T2l` | first half of the hand-written `T2` text edits; Traceability section kept | T2 down, less |
| `C` | control: scenario order reversed inside each requirement, `-` bullets changed to `*` | no change |
| `C2` | control: order of requirement blocks reversed inside each section | no change |

**Scoring.** The same frozen v0.3 prompt and rubric as in the 400-file study, with the same wrapper text. Each batch (10 documents) was scored by a fresh subagent of `claude-sonnet-5-5` (session model inherited, reasoning effort not set or recorded, tools not technically disabled), told not to read other files or earlier scores. Every document was scored by two independent raters (run 0 and run 1). Document IDs are opaque hashes, so a rater cannot see which edit a document carries. GPT was not used.

**Two batch designs.** First, each condition got its own batch ("single-condition batches", 10 seeds, 11 conditions). That confounds the edit with the batch context, so the T-side conditions were repeated in **mixed batches** (each batch holds every condition, each seed appears once per batch, and the layout differs between runs): `base`, `T1s`, `T2`, `C`, `C2` on seeds 1–10 and 11–20, and additionally `T1` on seeds 21–30. The V-side and half-strength edits (`V1`, `V1l`, `V2`, `V2l`, `T2l`, with `base` and `C`) were repeated in mixed batches on seeds 1–10, reusing the same edited texts. The mixed-batch results are the ones relied on.

**Counting.** A **drop** is a score below the same-run `base` score of the same seed, counted only where that base score is 2 (a **rise** is a 2 where the base was 1). "Cells" are document × run, so the two runs of one document are not independent; Section 4 also counts documents.

## 3. Results

### 3.1 Targeted edits against cosmetic controls (mixed batches)

Drops over base-2 cells; `*` marks the targeted item. Pooled over the 30 seeds, conditions present in all three sets:

| Condition | T1 dropped | T2 dropped | V1 dropped | V2 dropped |
|---|---:|---:|---:|---:|
| `T1s` (scenarios mis-assigned, section deleted) | *40/48 | 23/49 | 5/59 | 5/50 |
| `T2` (external links and section removed) | 28/48 | *47/49 | 5/59 | 10/50 |
| `C` control | 6/48 | 7/49 | 0/59 | 2/50 |
| `C2` control | 7/48 | 7/49 | 3/59 | 3/50 |

The edit that targets an item lowers it in 83% (T1) and 96% (T2) of cells, against 13–15% under cosmetic edits. Per set the pattern is the same (first 10 seeds: T1 13/16 vs 2/16 and 1/16, T2 13/14 vs 2/14 and 4/14; next 10: T1 15/19 vs 1/19 and 2/19, T2 17/18 vs 3/18 and 3/18; last 10: T1 12/13 vs 3/13 and 4/13, T2 17/17 vs 2/17 and 0/17).

### 3.2 T1 versus T2: the edit that touches only T1 (last 10 seeds)

| Condition | T1 dropped | T2 dropped |
|---|---:|---:|
| `T1` (scenarios mis-assigned, section kept) | *10/13 | 0/17 |
| `T1s` (and section deleted) | *12/13 | 4/17 |
| `T2` (external links and section removed) | 9/13 | *17/17 |
| `C` / `C2` controls | 3/13, 4/13 | 2/17, 0/17 |

Mis-assigning scenarios lowers T1 and leaves T2 alone, so the two items can be separated. Deleting the Traceability section lowers both (pooled: `T2` lowers T1 in 28/48 cells, `T1s` lowers T2 in 23/49). In one seed (`401e37…`) the scenario-only edit did not lower T1 in either run, whereas `T1s` did in both: there the raters relied on the section. In these documents the section maps proposal and design decisions to requirements and to tasks, so crediting it for both internal and cross-artifact traceability may be reasonable; the consequence is that the two items are not fully independent.

### 3.3 V1 and V2, and the half-strength edits (first 10 seeds, mixed batches)

Mixed batches (first column of each pair) against the earlier single-condition batches with the same texts (second column). Drops over base-2 cells; `*` marks the targeted item.

| Condition | Targeted item dropped | Other items dropped (mixed) |
|---|---:|---|
| `V1` full | *V1 20/20 (single: 20/20) | V2 19/20 (17/19), T1 6/16, T2 4/18 |
| `V1l` half | *V1 20/20 (20/20) | V2 16/20 (10/19), T1 6/16, T2 6/18 |
| `V2` full | *V2 11/20 (12/19) | V1 3/20 (3/20), T1 5/16, T2 4/18 |
| `V2l` half | *V2 1/20 (3/19) | V1 0/20 (0/20), T1 4/16, T2 4/18 |
| `T2l` half | *T2 10/18 (3/13) | V1 0/20, V2 2/20, T1 4/16 |
| `C` control | — | V1 0/20 (0/20), V2 0/20 (0/19), T1 3/16 (5/14), T2 5/18 (3/13) |

- **V1 shows no gradation**: all 10 documents dropped in both runs for the full edit and for the half edit. Raters treated any vague outcome as a material gap in observable outcomes (anchor 1), regardless of how many outcomes were left intact.
- **V1 and V2 are not independent in one direction**: removing outcomes also removed thresholds and V2 fell in 19/20 and 16/20 cells, but removing V2 details lowered V1 in only 3/20 cells.
- **V2 has a clear dose effect**: 11/20 cells for the full edit against 1/20 for the half edit and 0/20 for the control, in the same pattern as the single-condition batches. In 4 of 10 documents (`5012f58e…`, `856181…`, `e36dc987…`, `ecedfd1f…`) V2 stayed at 2 in both runs, and in a fifth (`d8f31009…`) it fell in one run. For the non-reacting documents the raters' reasons say that conditions and outcomes remain checkable ("status codes unspecified but outcomes checkable"), which agrees with the rubric rule that thresholds and inputs matter where they affect the result; so some of this insensitivity may be intended rather than a defect, but this was not tested against human judgement.
- **The half-strength T2 edit is ambiguous.** In mixed batches it lowered T2 in 10/18 cells against 5/18 under the control (single-condition batches: 3/13 against 3/13). The gap is smaller than for the full edit (47/49 against 7/49) and the control rate for T2 was higher in this set than in the others (28%, against about 14% elsewhere).

### 3.4 The batch context matters

For identical text, the base T1 score differed between run 0 and run 1 for 4/10, 1/10, 3/10 and 4/10 seeds in the four mixed sets (batch composition differed between the runs), and base T2 for 0/10, 1/10, 1/10 and 2/10; in the single-condition layout, where batches were identical, no base T1 or T2 differed except one T2. When the same base text from seeds 1–10 was scored in a mixed batch and in a single-condition batch of the same run, labels changed in 6 of 20 cells for T1 and 7 of 20 for T2 (and 0–1 for V1 and V2). V1 and V2 were therefore far less affected than T1 and T2. Ratings of identical text in an identical layout were almost identical (2/40 changes), as in the 400-file repeatability study.

## 4. Is the sample big enough?

Cells overstate the information (two runs of the same text; seeds from the same repository), so documents are counted here. A document counts as "dropped" if the item fell in at least one run where the base score was 2.

| Comparison | Documents with a drop | Dropped in both runs | Repositories with a drop |
|---|---:|---:|---:|
| `T1s` on T1 | 26 of 28 | 14 | 5 of 6 |
| `T2` on T2 | 25 of 25 | 22 | 6 of 6 |
| controls (`C`, `C2`) on T1 | 6 of 28 each | 0 and 1 | 3–5 of 6 |
| controls (`C`, `C2`) on T2 | 6 and 5 of 25 | 1 and 2 | 2 of 6 |
| `T1` (section kept) on T1 | 6 of 8 | 4 | 3 of 4 |
| `T1` on T2 | 0 of 9 | 0 | 0 of 6 |
| `T2` on T1 (cross-effect) | 19 of 28 | 9 | 5 of 6 |
| `T1s` on T2 (cross-effect) | 14 of 25 | 9 | 4 of 6 |

- **Enough** for the main claim that `T1s` lowers T1 and `T2` lowers T2 far more than cosmetic edits do: the gap is wide (about 90% of documents against about 20%), it shows in every repository with eligible documents, and it was reproduced in three separate sets. Even if 14 of the 30 documents (one repository) are discounted, the pattern is unchanged in the others.
- **Small** for: V1 and V2 (10 documents from 4 repositories, but the pattern replicated between the single-condition and the mixed design: V1 10/10 documents, V2 full edit 6/10 documents and half edit 1/10); the half-strength T2 edit (ambiguous); the T1-only edit and the T1/T2 separation (8–9 documents with a base score of 2, 3–4 repositories); the size of the cross-effects; and the batch-context effect (four sets, estimates between 1/10 and 4/10).
- **Not covered at all**: Spec Kit documents, non-English documents, long documents, documents whose base score is below 2, and any rater other than Claude Sonnet 5.5.

## 5. Limitations

- The 30 seeds come from 8 repositories; 14 are from `dougis-org/session-combat` and 7 from `tatargabor/set-core`. They were selected for earlier scores of 2, which are noisy, so base scores are favourable and some are fragile (for example 4 of 20 base T1 cells scored 1 in the first mixed set). Only about 9 further seeds meet the current selection criteria.
- Edits were written by me or by rules and do not isolate single items; the rule-based `T2` edit varies in strength (only 2 lines changed in one seed) and sometimes reads awkwardly. Controls changed structure only (ordering, bullet style); no paraphrase or translation control was run, and reordering may legitimately matter for "navigation" in the traceability anchor.
- One model (Claude Sonnet 5.5), two runs; evidence strings in the rater outputs were not audited (many were paraphrases in the 400-file study); no human or reference scores.
- Raters omitted documents from some output files (the same seed `ecedfd1f…` in four files, plus other documents in later sets); every affected file was re-scored by new raters with the same wrapper, without looking at the scores (in the V-side repeat, two files were not written at all and one omitted a document). The cause was not investigated. One output (`run0_batch10` of the first mixed set) stored scores as numbers; they were normalised to strings when loading and the file left unedited. No rating was edited.
- All counts are descriptive; there are no significance tests or confidence intervals.

## 6. Suggested next steps

If a larger run is wanted, in order of value for the cost (roughly 40,000 tokens per rater of 10 documents):

1. **Repeat the `T1` (section kept) edit on the first 20 seeds** (about 8 raters): it supports the claim that T1 and T2 are separable, but currently rests on 8–9 documents.
2. **Extend the V-side edits to more documents.** The rules tried (numbers, status codes, versions) matched only about half of the 30 seeds, so V2 edits would need to be written per document or generated by a model and checked; V1 edits are already scripted and could be run on the remaining 20 seeds in mixed batches (about 10 raters).
3. **Add a `T2` edit that removes only external links but keeps the internal mapping of the Traceability section**, and paraphrase and translation controls.
4. **Broaden the pool** by relaxing "all earlier ratings were 2" (base scores are re-measured anyway) and adding longer documents, other repositories and Spec Kit documents; this needs edits adapted to their structure and a larger run.
5. If a second model becomes available, repeat the same mixed design with it.

## 7. Files

- Seeds, variants, prompts and raw ratings: `reports/vt_perturbation_pilot/` (single-condition design), `reports/vt_perturbation_mixed/`, `reports/vt_perturbation_mixed2/`, `reports/vt_perturbation_mixed3/`, `reports/vt_perturbation_mixed4/` (mixed designs; each has `manifest.json`, `input/`, `claude/`, `summary.json`).
- Code: `scripts/vt_perturb_build.py`, `vt_perturb_analysis.py`, `vt_perturb_mixed_build.py`, `vt_perturb_mixed_analysis.py`, `vt_perturb_mixed2_build.py`, `vt_perturb_combined_analysis.py`, `vt_perturb_mixed3_build.py`, `vt_perturb_set3_analysis.py`, `vt_perturb_mixed4_build.py`, `vt_perturb_set4_analysis.py`.
