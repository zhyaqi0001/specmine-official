"""Analyze task checkbox status and referenced file existence by list length."""

import argparse
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


QUARTILES = ['Q1 shortest', 'Q2', 'Q3', 'Q4 longest']
STATES = [
    'Normal completion',
    'Phantom completion',
    'Pre-existing code',
    'Unimplemented task',
]


def analyze(dataset):
    """Return reference counts, artifact line ranges, and exclusion counts."""
    tables = Path(dataset) / 'data_csv'
    artifacts_path = tables / 'openspec_artifact_files.csv.gz'
    refs_path = tables / 'openspec_code_refs.csv.gz'
    if not artifacts_path.is_file() or not refs_path.is_file():
        raise FileNotFoundError(
            f'Full SpecMine CSV exports not found under {tables}. '
            'Download the full release and set SPECMINE_DATASET or --dataset.'
        )

    task_parts = []
    for chunk in pd.read_csv(
            artifacts_path,
            usecols=['repo_name', 'file_path', 'kind', 'content'],
            chunksize=10000):
        task_rows = chunk.loc[
            chunk.kind.eq('tasks.md'), ['repo_name', 'file_path', 'content']
        ].copy()
        task_rows['n_lines'] = task_rows.content.fillna('').map(
            lambda text: len(text.splitlines()))
        task_parts.append(task_rows[['repo_name', 'file_path', 'n_lines']])
    if not task_parts:
        raise ValueError('No tasks.md artifacts found in the full dataset.')
    tasks = pd.concat(task_parts, ignore_index=True)
    if tasks.duplicated(['repo_name', 'file_path']).any():
        raise ValueError('Duplicate tasks.md artifact keys in the full dataset.')

    tasks['length_quartile'] = pd.qcut(tasks.n_lines, 4, labels=QUARTILES)
    task_lookup = tasks[['repo_name', 'file_path', 'n_lines', 'length_quartile']]
    counts = pd.DataFrame(0, index=QUARTILES, columns=STATES, dtype='int64')
    unresolved_anchor = 0
    unmatched_task = 0
    for ref_chunk in pd.read_csv(
            refs_path,
            usecols=['repo_name', 'artifact_path', 'task_done', 'exists_at_anchor'],
            chunksize=100000):
        resolved = ref_chunk.merge(
            task_lookup,
            left_on=['repo_name', 'artifact_path'],
            right_on=['repo_name', 'file_path'],
            how='left',
            validate='many_to_one')
        unmatched_task += int(resolved.length_quartile.isna().sum())
        unresolved_anchor += int(resolved.exists_at_anchor.isna().sum())
        resolved = resolved.dropna(
            subset=['length_quartile', 'exists_at_anchor']).copy()
        done = resolved.task_done.eq(1)
        exists = resolved.exists_at_anchor.eq(1)
        resolved['state'] = np.select(
            [done & exists, done & ~exists, ~done & exists, ~done & ~exists],
            STATES, default='Unclassified')
        if resolved.state.eq('Unclassified').any():
            raise ValueError('A task/file state could not be classified.')
        counts += pd.crosstab(
            resolved.length_quartile, resolved.state
        ).reindex(index=QUARTILES, columns=STATES, fill_value=0)

    line_ranges = tasks.groupby('length_quartile', observed=False).n_lines.agg(
        ['min', 'max'])
    return counts, line_ranges, unresolved_anchor, unmatched_task


def plot(counts, line_ranges, unresolved_anchor, unmatched_task):
    """Create the reference-level task completion figure."""
    shares = counts.div(counts.sum(axis=1), axis=0).mul(100)
    colors = ['#4e79a7', '#e4572e', '#59a14f', '#bab0ac']
    fig, ax = plt.subplots(figsize=(10, 6))
    bottom = np.zeros(len(QUARTILES))
    for state, color in zip(STATES, colors):
        values = shares[state].to_numpy()
        bars = ax.bar(range(len(QUARTILES)), values, bottom=bottom, label=state,
                      color=color, width=0.68, edgecolor='white', linewidth=0.7)
        if state == 'Phantom completion':
            for bar, value, base in zip(bars, values, bottom):
                ax.text(bar.get_x() + bar.get_width() / 2, base + value / 2,
                        f'{value:.1f}%', ha='center', va='center',
                        color='white', fontsize=9, fontweight='bold')
        bottom += values

    tick_labels = []
    for quartile in QUARTILES:
        low = int(line_ranges.loc[quartile, 'min'])
        high = int(line_ranges.loc[quartile, 'max'])
        count = int(counts.loc[quartile].sum())
        tick_labels.append(f'{quartile}\n{low}-{high} lines; n={count:,}')
    ax.set_xticks(range(len(QUARTILES)), tick_labels)
    ax.set_ylim(0, 100)
    ax.set_ylabel('Share of resolved task-to-code references (%)')
    ax.set_title('Task completion vs. target-file existence by task-list length',
                 loc='left', fontsize=14, fontweight='bold', pad=34)
    ax.text(0, 1.04,
            f"Phantom completion: {shares.loc[QUARTILES[0], STATES[1]]:.1f}% "
            f"to {shares.loc[QUARTILES[-1], STATES[1]]:.1f}% "
            f"(+{shares.loc[QUARTILES[-1], STATES[1]] - shares.loc[QUARTILES[0], STATES[1]]:.1f} pp)",
            transform=ax.transAxes, color=colors[1], fontsize=11, fontweight='bold')
    ax.legend(title='Task checked × file exists at anchor',
              loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False)
    ax.grid(axis='y', color='#dddddd', linewidth=0.7)
    ax.set_axisbelow(True)
    fig.text(0.01, 0.01,
             f'Unit: code-path references. {unresolved_anchor:,} lack an anchoring-tree '
             f'result; {unmatched_task:,} lack a matching tasks.md.',
             fontsize=9, color='#555555')
    fig.tight_layout(rect=(0, 0.08, 1, 0.98))
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--dataset', type=Path,
        default=Path(os.environ.get(
            'SPECMINE_DATASET', Path.home() / 'Downloads' / 'specmine-zenodo')),
        help='Full SpecMine release directory (defaults to SPECMINE_DATASET).')
    parser.add_argument('--output', type=Path, help='Save the figure to this path.')
    args = parser.parse_args()

    results = analyze(args.dataset)
    counts, _, unresolved_anchor, unmatched_task = results
    print(counts.to_string())
    print(f'Unresolved anchors: {unresolved_anchor:,}; unmatched tasks: {unmatched_task:,}')
    fig = plot(*results)
    if args.output:
        fig.savefig(args.output)
    else:
        plt.show()


if __name__ == '__main__':
    main()
