# Task Completion and Target-File Existence

We investigate whether discrepancies between reported task completion and the existence of referenced code files vary with task-list length. Using the full SpecMine v1.0 release, we join OpenSpec `tasks.md` artifacts to their extracted code-path references and group artifacts into length quartiles based on their line counts. For each reference, we compare the task's checkbox status with whether its target file exists in the repository tree at the artifact's anchoring commit. The analysis covers 413,192 references with a matching task artifact and a resolved anchoring-tree result; 22,209 references without an anchoring-tree result are excluded.

The share of references exhibiting *phantom completion*—a checked task whose referenced file is absent at the anchoring commit—increases across the task-list length quartiles, from 6.1% for the shortest lists to 7.2%, 8.0%, and 9.0% for the longest. This pattern suggests that longer task lists are associated with more frequent discrepancies between checkboxes and referenced file existence. These are reference-level descriptive results, not evidence that longer lists cause discrepancies: file absence alone does not establish that a task was unimplemented, and file presence does not establish that it was completed correctly.

## Reproduce the figure

The analysis requires the full SpecMine release and `pandas`, `numpy`, and `matplotlib`. From the repository root, set `SPECMINE_DATASET` to the release directory (or pass `--dataset`) and run:

```bash
python scripts/task_completion_by_task_list_length.py --output task_completion_by_task_list_length.png
```
