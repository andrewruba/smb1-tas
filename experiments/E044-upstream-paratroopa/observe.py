#!/usr/bin/env python3
"""Reobserve exactly the completed four-entry E044 job; no new histories."""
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
ROOT = HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    check_definition.check()
    run, out = args.run.resolve(), args.out.resolve()
    assert run.parent == out.parent == ROOT/'local/experiments/E044'
    source = json.loads((run/'run.json').read_text())
    assert source['status'] == 'complete'
    assert source['config'] == json.loads((HERE/'config.json').read_text())
    parent, runner, worker = ROOT/generate.PARENT, ROOT/'external/nesl/build/nesl', HERE/'observe.lua'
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
    expected_movies = json.loads((HERE/'inputs.json').read_text())['movies']
    for trial in expected_movies:
        name = trial['trial_id']+'.fm2'
        assert sha(run/'candidates'/name) == source['candidate_sha256'][name] == trial['sha256']
    out.mkdir(parents=True, exist_ok=False)
    report = dict(status='running', source_run=str(run.relative_to(ROOT)), source_run_sha256=sha(run/'run.json'),
                  job_sha256=sha(run/'job.lua'), worker_sha256=sha(worker), driver_sha256=sha(Path(__file__)),
                  runner_sha256=sha(runner), explicit_reobservations=4, new_input_trials=0,
                  branch_frame=16036, end_frame=16420)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner), str(worker)], env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'), E044_OBSERVATION_OUT=str(out)),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        assert (out/'complete.txt').read_text() == 'ok\n'
        ids = ['baseline']+[t['id'] for t in source['config']['trials']]
        keys = [(name, f) for name in ids for f in range(16037,16421)]
        snapshots = rows(out/'geometry-ram.csv')
        assert [(r['trial_id'], int(r['frame'])) for r in snapshots] == keys
        geometry = {(r['trial_id'], int(r['frame'])): bytes.fromhex(r['ram_hex']) for r in snapshots}
        assert len(geometry) == 1920 and all(len(b)==2048 for b in geometry.values())
        for f in range(16037,16421):
            assert geometry['baseline',f] == geometry['noop',f], f
        first = rows(run/'observations.csv')
        second = rows(out/'terminal.csv')
        assert [r['trial_id'] for r in first] == [r['trial_id'] for r in second] == ids
        for a,b in zip(first,second):
            assert a['ram_hex'] == b['ram_hex'] == geometry[a['trial_id'],16420].hex()
        watched = rows(out/'checkpoints.csv')
        assert [(r['trial_id'],int(r['frame'])) for r in watched] == keys
        watches = rows(out/'watches.csv')
        assert len(watches) == 175
        assert len({r['name'] for r in watches}) == len(watches)
        for r in watched:
            ram = geometry[r['trial_id'],int(r['frame'])]
            for w in watches:
                assert int(r[w['name']]) == ram[int(w['address'])]
        summary = rows(out/'summary.csv')
        assert [r['trial_id'] for r in summary] == ids
        for a,b in zip(first,summary):
            assert a['target_frame'] == b['target_frame']
        assert summary[0]['target_frame'] == summary[1]['target_frame'] == '16354'
        # Existing FCEUX observations are an independent baseline gate, not new trials.
        branch = bytes.fromhex((out/'branch-ram.hex').read_text().strip())
        assert len(branch) == 2048
        evidence = json.loads((HERE/'source-evidence.json').read_text())
        compared = {}
        for name, spec in evidence['historical_checks'].items():
            original = {int(r['frame']): r for r in rows(ROOT/spec['path'])}
            count = 0
            for f in range(16036,16421):
                ram = branch if f==16036 else geometry['baseline',f]
                for field,address in spec['fields'].items():
                    assert ram[int(address,16)] == int(original[f][field]), (name,f,field)
                    count += 1
            compared[name] = count
        assert sum(compared.values()) == 55440
        report.update(status='complete', historical_field_pairs=compared, watched_field_pairs=len(keys)*len(watches),
                      full_noop_ram_pairs=384, full_terminal_ram_pairs=5, full_snapshots=1920,
                      repeated_full_baseline=True, target_pairs=5)
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['outputs_sha256'] = {p.name: sha(p) for p in out.iterdir() if p.is_file() and p.name!='observation.json'}
        (out/'observation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Four fixed histories reobserved; historical, full-state, noop, target and terminal controls passed.')


if __name__ == '__main__': main()
