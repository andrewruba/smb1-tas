#!/usr/bin/env python3
"""Reobserve only the completed 31-entry recovery job, with full-state controls."""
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
def rows(path):
    with path.open() as f: return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    check_definition.check()
    run,out = args.run.resolve(),args.out.resolve()
    assert run.parent == out.parent == ROOT/'local/experiments/E044'
    source = json.loads((run/'run.json').read_text())
    assert source['status'] == 'complete'
    assert source['config'] == json.loads((HERE/'config.json').read_text())
    parent,runner,worker = ROOT/generate.PARENT,ROOT/'external/nesl/build/nesl',HERE/'observe.lua'
    for key,path in [('movie',parent),('config',HERE/'config.json'),('runner',runner),
                     ('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path) == source['hashes_sha256'][key], key
    assert Path(source['movie']).resolve() == parent
    h = generate.harness()
    _,_,_,inputs = h.read_movie(parent)
    job = h.validate_config(source['config'],inputs)
    job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text() == 'return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom'])) == source['hashes_sha256']['rom'] == h.ROM_SHA256
    for item in json.loads((HERE/'inputs.json').read_text())['movies']:
        name = item['trial_id']+'.fm2'
        assert sha(run/'candidates'/name) == source['candidate_sha256'][name] == item['sha256']
    out.mkdir(parents=True,exist_ok=False)
    report = dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
                  job_sha256=sha(run/'job.lua'),job_reconstructed=True,worker_sha256=sha(worker),
                  driver_sha256=sha(Path(__file__)),runner_sha256=sha(runner),explicit_reobservations=31,
                  new_input_trials=0,branch_frame=16085,end_frame=16420)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'),E044_OBSERVATION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text() == 'ok\n'
        ids = ['baseline']+[t['id'] for t in source['config']['trials']]
        keys = [(name,f) for name in ids for f in range(16086,16421)]
        snapshots = rows(out/'geometry-ram.csv')
        assert [(r['trial_id'],int(r['frame'])) for r in snapshots] == keys
        geometry = {(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in snapshots}
        assert len(geometry) == 10720 and all(len(b)==2048 for b in geometry.values())
        for f in range(16086,16421): assert geometry['baseline',f] == geometry['noop',f], f
        first,second = rows(run/'observations.csv'),rows(out/'terminal.csv')
        assert [r['trial_id'] for r in first] == [r['trial_id'] for r in second] == ids
        for a,b in zip(first,second):
            assert a['ram_hex'] == b['ram_hex'] == geometry[a['trial_id'],16420].hex()
        watched,watches = rows(out/'checkpoints.csv'),rows(out/'watches.csv')
        assert [(r['trial_id'],int(r['frame'])) for r in watched] == keys
        assert len(watches) == len({r['name'] for r in watches}) == 175
        for row in watched:
            ram = geometry[row['trial_id'],int(row['frame'])]
            for w in watches: assert int(row[w['name']]) == ram[int(w['address'])]
        summary = rows(out/'summary.csv')
        assert [r['trial_id'] for r in summary] == ids
        for a,b in zip(first,summary): assert a['target_frame'] == b['target_frame']
        assert summary[0]['target_frame'] == summary[1]['target_frame'] == ''
        branch = bytes.fromhex((out/'branch-ram.hex').read_text().strip())
        assert len(branch) == 2048
        evidence = json.loads((HERE/'source-evidence.json').read_text())
        previous = {int(r['frame']):bytes.fromhex(r['ram_hex'])
                    for r in rows(ROOT/evidence['historical_ram']) if r['trial_id']=='hold-5'}
        old_trace = {int(r['frame']):r for r in rows(ROOT/evidence['historical_trace']) if r['trial_id']=='hold-5'}
        for f in range(16085,16421):
            ram = branch if f==16085 else geometry['baseline',f]
            assert ram == previous[f], f
            for w in watches: assert ram[int(w['address'])] == int(old_trace[f][w['name']]), (f,w['name'])
        report.update(status='complete',historical_field_pairs=58800,historical_full_ram_pairs=336,
                      watched_field_pairs=1876000,full_noop_ram_pairs=335,full_terminal_ram_pairs=32,
                      full_snapshots=10720,repeated_full_baseline=True,target_pairs=32)
    except Exception as error:
        report.update(status='failed',error=str(error))
        raise
    finally:
        report['outputs_sha256'] = {p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='observation.json'}
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('E044 recovery: exact 31-entry reobservation and historical/full-state controls passed.')


if __name__ == '__main__': main()
