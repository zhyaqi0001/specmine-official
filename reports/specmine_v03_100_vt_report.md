# SpecMine v0.3 Verifiability and Traceability Assessment

## Scope and methods

- **Selection:** manifest verified at `reports/specmine_v03_100_manifest.json`: 100 projects and 1,407 selected documents.
- **Rubric:** v0.3 Verifiability (V1/V2) and Traceability (T1/T2) subitems only. Frozen rubric SHA-256: `d1e3f7275d6be67df0cc800402ee8b842b7b5888`; the GitHub MCP text download matched it.
- **Source validation:** the evaluator reported matching all 1,407 selected documents to the manifest and validating their content hashes. My independent checks covered manifest/batch row identities, batch partition counts, hash-column consistency, and a source-text spot check; I did not independently recompute every source hash.
- **Authoritative score file:** `specmine_v03_100_file_scores.csv` contains the first 200 manifest-order documents reviewed and audited against the v0.3 anchors; the other 1,207 rows remain `U`. Separate batch files were produced later, but are not merged into the authoritative score file because their evidence and rubric alignment were not fully verified.
- The committed file-level evidence retains source line references and assessment rationales, not copied source passages; consult the original dataset at those locations for the underlying text.

## Coverage and corrected review state

| Item | Count |
|---|---:|
| Selected documents | 1,407 |
| Fully reviewed/audited documents | 200 |
| Unreviewed documents | 1,207 |
| Reviewed and eligible for at least one subitem | 200 |
| Reviewed with no applicable obligation/relationship (NA where applicable) | 0 |

## Audited document-level distributions

| Subitem | 0 | 1 | 2 | U | NA |
|---|---:|---:|---:|---:|---:|
| V1 | 0 | 9 | 143 | 0 | 48 |
| V2 | 13 | 9 | 130 | 0 | 48 |
| T1 | 0 | 58 | 142 | 0 | 0 |
| T2 | 12 | 19 | 169 | 0 | 0 |

The distributions cover only the 200 audited reviewed documents. Unreviewed files remain `U` in the complete inventory and are not included in scored-population claims.

## Role and T2 corrections

- `actual_role` is now one of the rubric’s expected role classes: Proposal, Behavioral specification, Design, or Tasks. No audited row retains `actual_role=na` or pairs NA scope incorrectly with numeric eligibility.
- T2 is scored from whether the source text establishes a substantive cross-artifact relation; separate columns record link presence, target identifiability, target inspection, and inspected-target support.
- Explicit source links can establish textual traceability (T2=2) without proving implementation. Uninspected targets remain `unknown` or `no` support status and are never reported as verified.
- T2=U is retained only for unreviewed files; audited text with a relationship absent or not applicable is scored according to the source text/declared scope rather than converted to U merely because a target was not inspected.

## Repository summary

The 100-row repository CSV contains separate counts for 0/1/2/U/NA for V1, V2, T1, and T2. It does not calculate averages or composites. It describes the manifest selection and audited subset only.

## Limitations

- The master score file and repository summary cover only the first 200 manifest-order documents. They are not a completed 100-repository assessment.
- Separate local batch drafts were produced for the remaining documents. Batch 1 contains 296 reviewed rows and received targeted evidence-to-score checks; batch 0 contains 297 rows marked reviewed; batch 2 contains 322 rows marked reviewed, but its evaluator failed during follow-up QA; batch 3 contains 13 reviewed rows and 279 `U` rows. These drafts are not included in the committed set or the authoritative score file because the assessments were not all independently validated against the rubric.
- Do not treat those batch drafts as final scores. In particular, spot checks found T1/T2 scope confusion and evidence that did not always support the assigned V1/V2 score.
- In the authoritative master file, the remaining 1,207 files remain `U` with an explicit reason.
- T2 target support was marked only for targets that could be identified and inspected locally. External URLs and unmatched targets remain unverified.
- Checkbox, test-run, and implementation evidence was not used to infer text quality or correctness.
- The result is exploratory and does not support population or causal claims.
