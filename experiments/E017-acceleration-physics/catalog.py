#!/usr/bin/env python3
"""Catalog completed E017 local runs; does not run or alter the shared harness."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = Path(__file__).parent
LOCAL = ROOT / 'local/experiments/E017'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    runs, excluded, hashes = [], [], set()
    for path in sorted(LOCAL.glob('*/run.json')):
        data = json.loads(path.read_text())
        if 'trials' not in data.get('config', {}):
            continue
        if data['status'] != 'complete':
            excluded.append(dict(run=path.parent.name, status=data['status']))
            continue
        result = path.parent / 'results.csv'
        rows = list(csv.DictReader(result.open()))
        assert len(rows) == len(data['config']['trials']) + 1
        baseline = rows[0]
        assert baseline['trial_id'] == 'baseline'
        for row, trial in zip(rows[1:], data['config']['trials']):
            assert row['trial_id'] == trial['id']
            if not trial['edits']:
                assert row['ram_sha256'] == baseline['ram_sha256']
        movies = data['candidate_sha256']
        assert len(movies) == len(data['config']['trials'])
        hashes.update(movies.values())
        runs.append(dict(
            run=path.parent.name, entries=len(data['config']['trials']),
            distinct_movie_hashes=len(set(movies.values())),
            branch=data['config']['branch_frame'], horizon=data['config']['end_frame'],
            source=data['source'], hashes=data['hashes_sha256'],
            manifest_sha256=sha(path), results_sha256=sha(result),
            no_op_controls='passed',
        ))
    beams = []
    for path in sorted(LOCAL.glob('*/search.json')):
        data = json.loads(path.read_text())
        if data.get('status') != 'complete' or 'expanded' not in data:
            continue
        for name, digest in data['outputs_sha256'].items():
            assert sha(path.parent / name) == digest
        beams.append(dict(run=path.parent.name, expanded=data['expanded'],
                          baseline_x=data['baseline_x'], best_x=data['best_x'],
                          manifest_sha256=sha(path)))
    model_path = DEST / 'wall/evidence/model-report.json'
    model = json.loads(model_path.read_text())
    assert model['status'] == 'validated' and model['model_cases'] == 59616
    assert model['compared_frames'] == 6480
    assert sha(DEST / 'wall/ground_model.py') == model['model_sha256']
    candidates = {str(p.relative_to(DEST)): sha(p) for p in sorted(DEST.rglob('*.fm2'))}
    total = sum(r['entries'] for r in runs)
    expanded = sum(b['expanded'] for b in beams)
    assert total <= 32000 and expanded == 0
    report = dict(
        explicit_entries=total, distinct_movie_hashes=len(hashes),
        harness_runs=len(runs), adaptive_state_expansions=expanded,
        finite_arithmetic_model_cases=model['model_cases'],
        model_validation_compared_states=model['compared_frames'],
        model_report_sha256=sha(model_path),
        note='Explicit entries include configured no-ops and repeated horizon trials; automatic baseline/restoration and observer replays are excluded. Unique movies are SHA256 unions of the harness exports. Finite arithmetic model cases are counted separately from emulator entries. This enumeration does not prove global optimality.',
        excluded_incomplete_runs=excluded, runs=runs, beams=beams,
        retained_movie_sha256=candidates,
    )
    (DEST / 'run-summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ['explicit_entries', 'distinct_movie_hashes', 'harness_runs', 'adaptive_state_expansions']}))


if __name__ == '__main__':
    main()
