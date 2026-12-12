"""Summarize Spec Kit task-list availability in the SpecMine broad census."""

import argparse
import json
import os
from pathlib import Path

import pandas as pd


def summarize(dataset):
    path = Path(dataset) / 'data' / 'spec_files.parquet'
    if not path.is_file():
        raise FileNotFoundError(f'SpecMine broad-census table not found: {path}')
    specs = pd.read_parquet(
        path, columns=['file_url_sha16', 'repo_name', 'spec_tool', 'has_tasks'])
    specs = specs.loc[specs.spec_tool.eq('speckit')]
    if specs.empty:
        raise ValueError('No Spec Kit specifications found in the broad census.')
    counts = specs.has_tasks.value_counts(dropna=False)
    with_tasks = int(counts.get(1, 0))
    without_tasks = int(counts.get(0, 0))
    unknown = len(specs) - with_tasks - without_tasks
    return {
        'source': 'data/spec_files.parquet',
        'tool_filter': 'speckit',
        'unit': 'specification record',
        'specification_records': len(specs),
        'repositories': int(specs.repo_name.nunique()),
        'has_tasks_1': with_tasks,
        'has_tasks_0': without_tasks,
        'has_tasks_other_or_missing': unknown,
        'share_flagged_has_tasks_percent': 100 * with_tasks / len(specs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--dataset', type=Path,
        default=Path(os.environ.get(
            'SPECMINE_DATASET', Path.home() / 'Downloads' / 'specmine-zenodo')),
        help='Full SpecMine release directory (defaults to SPECMINE_DATASET).')
    parser.add_argument('--output', type=Path, help='Save the summary as JSON.')
    args = parser.parse_args()
    summary = json.dumps(summarize(args.dataset), indent=2) + '\n'
    if args.output:
        args.output.write_text(summary, encoding='utf-8')
    else:
        print(summary, end='')


if __name__ == '__main__':
    main()
