#!/usr/bin/env python3
"""Reproduce both bounded configs and archive their compact evidence."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'local/experiments/E016'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def main():
    harness = load('harness', ROOT / 'scripts/try_inputs.py')
    inputs = harness.read_movie(ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2')[3]
    reports, screening, hashes = [], [], set()
    for batch, script in [('pole-window-001', 'generate.py'), ('pole-window-refine-001', 'refine.py')]:
        run = LOCAL / batch
        data = json.loads((run / 'run.json').read_text())
        assert data['status'] == 'complete'
        config = load(batch, HERE / script).generate()
        harness.validate_config(config, inputs)
        assert config == data['config']
        rows = list(csv.DictReader((run / 'results.csv').open()))
        obs_dir = LOCAL / (batch + '-observed')
        obs = {r['trial_id']: r for r in csv.DictReader((obs_dir / 'summary.csv').open())}
        manifest = json.loads((obs_dir / 'observation.json').read_text())
        for name, digest in manifest['outputs_sha256'].items():
            assert sha(obs_dir / name) == digest
        assert rows[0]['trial_id'] == 'baseline'
        for row, trial in zip(rows[1:], data['config']['trials']):
            assert row['trial_id'] == trial['id']
            if not trial['edits']:
                assert row['ram_sha256'] == rows[0]['ram_sha256']
            record = dict(batch=batch, trial_id=row['trial_id'], target_frame=row['target_frame'])
            for field in ['death_frame', 'pole_engine4', 'pole_engine5', 'pole_clock4', 'pole_clock5', 'finish_max_x', 'first_fireworks']:
                record[field] = obs[row['trial_id']][field]
            record['movie_sha256'] = data['candidate_sha256'][row['trial_id'] + '.fm2']
            screening.append(record)
        hashes.update(data['candidate_sha256'].values())
        reports.append(dict(batch=batch, entries=len(data['config']['trials']), source=data['source'], hashes=data['hashes_sha256'], run_sha256=sha(run/'run.json'), results_sha256=sha(run/'results.csv'), observer=manifest, controls='passed', config_reproduction='exact'))
    probe = LOCAL / 'pole-window-probe-001'
    pm = json.loads((probe / 'probe.json').read_text())
    assert sha(probe / 'trace.csv') == pm['trace_sha256']
    selected = [r for r in csv.DictReader((probe/'trace.csv').open()) if int(r['frame']) in set(range(12465,12481)) | {12500,12550,12600,12700,13247,13248}]
    write_csv(HERE / 'selected-checkpoints.csv', selected)
    write_csv(HERE / 'screening.csv', screening)
    report = dict(explicit_entries=len(screening), distinct_movies=len(hashes), runs=reports, native_original_start_probe=pm, candidates_sha256={str(p.relative_to(HERE)): sha(p) for p in HERE.glob('candidates/*.fm2')}, conclusion='Earlier Bill stomp12469/direct engine5 at12474 retains clock338/no fireworks but loses castle-walk skip;8-3 ready13248. No non-R000 movie in these844 entries reaches8-3 at13122 or earlier. Native-only local contact finding, not independently certified timing or a record gain.')
    assert report['explicit_entries'] == 844
    (HERE / 'run-summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k:report[k] for k in ['explicit_entries','distinct_movies']}))

if __name__ == '__main__':
    main()
