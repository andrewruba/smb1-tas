#!/usr/bin/env python3
"""Reobserve exactly one completed four-entry job; no new input histories."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path
import check_definition
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path): return list(csv.DictReader(path.open()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    check_definition.check()
    run, out = args.run.resolve(), args.out.resolve()
    assert run.parent == out.parent == ROOT/'local/experiments/E043'
    source = json.loads((run/'run.json').read_text())
    assert source['status'] == 'complete'
    assert source['config'] == json.loads((HERE/'config.json').read_text())
    parent = ROOT/generate.PARENT
    runner = ROOT/'external/nesl/build/nesl'
    worker = HERE/'observe.lua'
    for key, path in [('movie', parent), ('config', HERE/'config.json'), ('runner', runner),
                      ('driver', ROOT/'scripts/try_inputs.py'), ('worker', ROOT/'scripts/try_inputs.lua')]:
        assert sha(path) == source['hashes_sha256'][key], key
    assert Path(source['movie']).resolve() == parent
    h = generate.harness()
    _, _, _, inputs = h.read_movie(parent)
    job = h.validate_config(source['config'], inputs)
    job.update(rom=source['rom'], out=str(run), inputs=inputs)
    assert (run/'job.lua').read_text() == 'return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom'])) == source['hashes_sha256']['rom'] == h.ROM_SHA256
    out.mkdir(parents=True, exist_ok=False)
    report = dict(status='running', source_run=str(run.relative_to(ROOT)), source_run_sha256=sha(run/'run.json'),
                  job_sha256=sha(run/'job.lua'), worker_sha256=sha(worker), driver_sha256=sha(Path(__file__)),
                  runner_sha256=sha(runner), explicit_reobservations=4, new_input_trials=0,
                  branch_frame=4797, end_frame=4900)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner), str(worker)], env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'), E026_COLLISION_OUT=str(out)),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        assert (out/'complete.txt').read_text() == 'ok\n'
        original = {int(r['frame']): r['ram_hex'] for r in rows(ROOT/'local/experiments/E043/r000-001/ram.csv')}
        assert (out/'branch-ram.hex').read_text().strip() == original[4797]
        geometry = {(r['trial_id'], int(r['frame'])): r['ram_hex'] for r in rows(out/'geometry-ram.csv')}
        ids = ['baseline'] + [t['id'] for t in source['config']['trials']]
        assert set(geometry) == {(name, f) for name in ids for f in range(4798, 4901)}
        for f in range(4798, 4901):
            assert geometry['baseline', f] == geometry['noop', f] == original[f], f
        first = {r['trial_id']: r['ram_hex'] for r in rows(run/'observations.csv')}
        second = {r['trial_id']: r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert first == second and set(first) == set(ids)
        for name in ids:
            assert first[name] == geometry[name, 4900] and len(bytes.fromhex(first[name])) == 2048
        assert all(not r['target_frame'] for r in rows(run/'results.csv'))
        report.update(status='complete', historical_branch_ram_pairs=1, historical_frame_ram_pairs=103,
                      full_noop_ram_pairs=103, full_terminal_ram_pairs=5, full_snapshots=515)
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['outputs_sha256'] = {p.name: sha(p) for p in out.glob('*.csv')}
        (out/'observation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Exact four histories observed; historical, full-state repeat, noop and terminal controls passed.')


if __name__ == '__main__': main()
