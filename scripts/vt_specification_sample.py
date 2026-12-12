#!/usr/bin/env python3
"""Draw a reproducible V/T sample from the existing 100-repository manifest."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / 'reports/specmine_v03_100_manifest.json'
DEFAULT_OUTPUT = ROOT / 'reports/vt_repeatability_spec_sample400.json'


def build_sample(manifest, seed):
    eligible = {}
    duplicate_count = 0
    for project in manifest['projects']:
        for document in project['selected_documents']:
            if document['tool'] not in {'openspec', 'speckit'}:
                continue
            if document['kind'].lower() != 'spec.md':
                continue
            key = (project['repo_name'], document['file_path'],
                   document['content_sha256'])
            record = {
                'id': document['id'],
                'repo': project['repo_name'],
                'path': document['file_path'],
                'tool': document['tool'],
                'kind': document['kind'],
                'source': document['source'],
                'sha256': document['content_sha256'],
                'repo_stratum': project['stratum'],
            }
            if key in eligible:
                duplicate_count += 1
                if record['tool'] != eligible[key]['tool']:
                    raise ValueError(f'Conflicting tool labels for {key}')
                if record['id'] < eligible[key]['id']:
                    eligible[key] = record
            else:
                eligible[key] = record

    pools = defaultdict(list)
    for record in eligible.values():
        pools[(record['tool'], record['repo'])].append(record)
    for pool in pools.values():
        pool.sort(key=lambda record: record['id'])

    spec_kit = [record for record in eligible.values()
                if record['tool'] == 'speckit']
    if len(spec_kit) != 87:
        raise ValueError(f'Expected 87 Spec Kit files; found {len(spec_kit)}')
    openspec_repos = sorted(repo for tool, repo in pools if tool == 'openspec')
    if sum(len(pools[('openspec', repo)]) for repo in openspec_repos) < 313:
        raise ValueError('Fewer than 313 eligible OpenSpec files')

    rng = random.Random(seed)
    allocation = Counter()
    while sum(allocation.values()) < 313:
        available = [repo for repo in openspec_repos
                     if allocation[repo] < len(pools[('openspec', repo)])]
        rng.shuffle(available)
        for repo in available:
            if sum(allocation.values()) == 313:
                break
            allocation[repo] += 1

    selected = list(spec_kit)
    for repo in openspec_repos:
        pool = pools[('openspec', repo)]
        chosen = rng.sample(pool, allocation[repo])
        for record in chosen:
            selected.append({
                **record,
                'repo_population': len(pool),
                'repo_sample': allocation[repo],
            })
    for record in selected:
        if record['tool'] == 'speckit':
            pool_size = len(pools[('speckit', record['repo'])])
            record['repo_population'] = pool_size
            record['repo_sample'] = pool_size
    selected.sort(key=lambda record: (record['repo'], record['id']))
    if len(selected) != 400 or len({record['id'] for record in selected}) != 400:
        raise ValueError('Sample must contain exactly 400 distinct IDs')

    return {
        'seed': seed,
        'scope': 'Previously selected OpenSpec and Spec Kit spec.md files',
        'deduplication': 'Same repository, path, and content SHA-256',
        'duplicate_records_removed': duplicate_count,
        'sampling': (
            'All eligible Spec Kit files; OpenSpec repository quotas allocated '
            'in seeded random rounds, then files sampled within each repository.'
        ),
        'population': dict(sorted(Counter(record['tool']
                                           for record in eligible.values()).items())),
        'quotas': {'openspec': 313, 'speckit': 87},
        'documents': selected,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    manifest_bytes = args.manifest.read_bytes()
    result = build_sample(json.loads(manifest_bytes), args.seed)
    result['manifest_sha256'] = hashlib.sha256(manifest_bytes).hexdigest()
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n',
                           encoding='utf-8')
    print(f"{len(result['documents'])} files written to {args.output}")
    print('Eligible:', result['population'], 'Selected:', result['quotas'])


if __name__ == '__main__':
    main()
