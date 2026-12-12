# Phantom Task Completion

We examine whether phantom task completion varies with the length of OpenSpec `tasks.md` files. Using the full SpecMine v1.0 release, we grouped the files into quartiles by total line count, including prose and code blocks, and linked them to references from tasks to code paths. After excluding 22,209 references without a file-existence result, we analyzed 413,192 references from 60,837 files. We classified a reference as phantom completion when its task was checked but the referenced path was absent from the repository tree at the dataset-provided commit. The proportion of references meeting this criterion increased across the file-length quartiles, from 6.1% to 7.2%, 8.0%, and 9.0%. The release documentation does not specify how the commit was selected, and an absent path does not by itself establish that a task was incomplete; the observed association is not causal evidence.

**Spec Kit.** The same release contains 54,640 Spec Kit specification records across 10,619 repositories. Of these, 43,830 (80.2%) are flagged as having an associated `tasks.md`. The release does not provide the task contents and checkbox-to-file-existence pairs needed to reproduce the OpenSpec analysis for Spec Kit. The 80.2% therefore measures recorded task-list availability, not completion, and is not directly comparable to the OpenSpec percentages.

## Reproduction

Both analyses use the full SpecMine v1.0 release (doi:10.5281/zenodo.22102779), not the repository's 500-repository sample. The OpenSpec analysis reads `openspec_artifact_files.csv.gz` and `openspec_code_refs.csv.gz`; the Spec Kit summary reads `spec_files.parquet`. Set `SPECMINE_DATASET` to the release directory and install `pandas`, `numpy`, `matplotlib`, and `pyarrow` before running:

```bash
python scripts/task_completion_by_task_list_length.py --output task_completion_by_task_list_length.png
python scripts/speckit_task_coverage.py --output reports/speckit_task_coverage.json
```
