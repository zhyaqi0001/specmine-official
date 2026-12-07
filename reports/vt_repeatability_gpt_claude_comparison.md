# V/T Repeatability and GPT–Claude Agreement

Date: 2026-12-06. This is an exploratory analysis, not a validation of scoring accuracy.

## Sample and Methods

- Both experiments used the same sample of 40 documents, the same v0.3 rubric, and two prompt files with matching hashes. Each experiment rated the sample twice independently, in batches of 18 and 22 documents per run.
- The Claude experiment used `claude-sonnet-5-5`. The GPT experiment inherited `gpt-6.1-terra` from the current session; this model identifier came from the subagent tool's settings validation. Each experiment used four independent subagents.
- The sample was stratified by original score and is not a representative random sample of the population. The pooled statistics below describe only these 40 documents and the four items per document (V1, V2, T1, and T2).
- **Exact agreement** uses all score pairs as its denominator, including `U` and `NA`; the pooled result has 160 pairs. **Weighted Cohen's κ** uses linear weights and includes only pairs where both scores are `0`, `1`, or `2`, so its denominator is smaller. Each item has 40 pairs; scores within a document and across items cannot be assumed independent.
- GPT and Claude used identical prompt files, but their subagent wrapper instructions, execution environments, and reading methods differed; GPT's reasoning effort could not be verified. Differences therefore cannot be attributed solely to the model or randomness. GPT outputs were later wrapped in a top-level `documents` object, and the original byte-for-byte outputs were not retained. Evidence line numbers were checked for out-of-range references, but the cited content was not individually verified.
- The local `*.events.jsonl` and `*.stderr.log` files describe an earlier failed CLI attempt, not the subagent ratings, and are not included with the committed results.

## Within-Model Repeatability

Compare run0 with run1 for the same model. Each item's exact agreement denominator is 40.

| Item | Claude exact agreement | Claude weighted κ | Claude numeric pairs | GPT exact agreement | GPT weighted κ | GPT numeric pairs |
|---|---:|---:|---:|---:|---:|---:|
| V1 | 85.0% | 0.77 | 38 | 90.0% | 0.79 | 36 |
| V2 | 80.0% | 0.52 | 37 | 92.5% | 0.65 | 34 |
| T1 | 92.5% | 0.84 | 39 | 97.5% | 1.00 | 39 |
| T2 | 77.5% | 0.76 | 33 | 90.0% | 0.89 | 38 |
| All pooled | 83.8% | 0.78 | 147 | 92.5% | 0.90 | 147 |

The original Claude report gives a document-level bootstrap 95% interval of **0.66–0.86** for pooled weighted κ. Intervals for GPT and the difference between models were not calculated here; the difference in point estimates alone does not establish a reliable difference in repeatability. High repeatability does not imply that the scores are correct.

## GPT–Claude Agreement

The four combinations below compare runs across models, rather than measuring within-model repeatability. Exact agreement uses all 160 pairs; weighted κ excludes pairs where either score is `U` or `NA`.

| GPT run | Claude run | Exact agreement | Weighted κ | Numeric pairs |
|---|---|---:|---:|---:|
| run0 | run0 | 66.9% | 0.52 | 143 |
| run0 | run1 | 75.0% | 0.65 | 147 |
| run1 | run0 | 68.1% | 0.55 | 142 |
| run1 | run1 | 72.5% | 0.62 | 146 |

Across the four combinations, exact agreement ranges from **55.0%–60.0%** for V1, **67.5%–80.0%** for V2, **67.5%–72.5%** for T1, and **72.5%–87.5%** for T2. These are ranges across four pairings, **not confidence intervals**. The models show some agreement but also disagree; the small sample and methodological differences limit further interpretation.

Comparisons against the sample's `original` scores are not GPT–Claude comparisons. The model and procedure used for those original scores were not recorded, so they cannot be treated as Claude scores.

## Data and Reproduction

- Sample: [vt_repeatability_sample40.json](./vt_repeatability_sample40.json)
- Claude: [original experiment report](./vt_repeatability_report.md), [agreement summary](./vt_repeatability_subagent/agreement_summary.json), [run0](./vt_repeatability_subagent/run0.json), and [run1](./vt_repeatability_subagent/run1.json)
- GPT: [experiment metadata and methodological differences](./vt_rerun_gpt/experiment.json), [agreement summary](./vt_rerun_gpt/agreement_summary.json), [run0](./vt_rerun_gpt/run0.json), and [run1](./vt_rerun_gpt/run1.json)
- Comparison functions: `summarize` and `weighted_kappa` in [vt_repeatability.py](../scripts/vt_repeatability.py).

Run the following from the repository root to reproduce pooled and per-item metrics for all four cross-model combinations:

```bash
python3 - <<'PY'
import json
import runpy
from pathlib import Path

functions = runpy.run_path('scripts/vt_repeatability.py')
sample = json.loads(Path('reports/vt_repeatability_sample40.json').read_text())['documents']
expected = {document['id'] for document in sample}

for gpt_run in range(2):
    for claude_run in range(2):
        gpt = json.loads(Path(f'reports/vt_rerun_gpt/run{gpt_run}.json').read_text())['documents']
        claude = json.loads(Path(f'reports/vt_repeatability_subagent/run{claude_run}.json').read_text())['documents']
        assert set(gpt) == set(claude) == expected
        rows = [
            (item, document['group'], gpt[document['id']][item]['score'],
             claude[document['id']][item]['score'])
            for document in sample for item in functions['ITEMS']
        ]
        print(f'GPT run{gpt_run} vs Claude run{claude_run}')
        for item, result in functions['summarize']('GPT', 'Claude', rows)['by_item'].items():
            print(item, result)
PY
```
