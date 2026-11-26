#!/usr/bin/env python3
"""Replay the exact E042 job with the unchanged pinned E026 observer."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path
import check_definition

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path): return list(csv.DictReader(path.open()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args(); check_definition.check()
    run,out = args.run.resolve(),args.out.resolve()
    assert run.parent == out.parent == ROOT/'local/experiments/E042'
    source = json.loads((run/'run.json').read_text())
    config = json.loads((HERE/'config.json').read_text())
    plan = json.loads((HERE/'plan.json').read_text())
    parent = ROOT/plan['parent_movie']; runner = ROOT/'external/nesl/build/nesl'
    worker = ROOT/'experiments/E026-collision-discovery/observe.lua'
    assert source['status'] == 'complete' and source['config'] == config
    for key,path in [('movie',parent),('config',HERE/'config.json'),('runner',runner),
                     ('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path) == source['hashes_sha256'][key],key
    spec = importlib.util.spec_from_file_location('e042_harness',ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    _,_,_,inputs = h.read_movie(parent)
    job = h.validate_config(config,inputs); job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text() == 'return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom'])) == source['hashes_sha256']['rom'] == h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report = dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,driver_sha256=sha(Path(__file__)),
        worker_sha256=sha(worker),runner_sha256=sha(runner),branch_frame=6758,end_frame=8000,
        explicit_reobservations=9,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text() == 'ok\n'
        observed = rows(out/'checkpoints.csv')
        baseline = {r['frame']:r for r in observed if r['trial_id']=='baseline'}
        prefix = [r for r in rows(HERE/'evidence/prefix.csv') if int(r['frame'])>6758]
        fields = [k for k in prefix[0] if k!='frame']
        assert len(prefix)==16 and len(fields)==37
        for expected in prefix:
            actual = baseline[expected['frame']]
            assert all(expected[k]==actual[k] for k in fields),expected['frame']
        first_target = {}
        predicate = dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,pointer=48,entrance=0)
        for row in observed:
            if all(int(row[k])==v for k,v in predicate.items()):
                first_target.setdefault(row['trial_id'],row['frame'])
        results = rows(run/'results.csv'); assert len(results)==10
        for row in results:
            assert row['target_frame'] == first_target.get(row['trial_id'],''),row['trial_id']
        assert first_target['baseline'] == first_target['k0'] == '7933'
        original = {r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay = {r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==replay and len(original)==10
        assert all(len(bytes.fromhex(value))==2048 for value in original.values())
        report.update(status='complete',historical_prefix_values=592,historical_prefix_mismatches=0,
            terminal_ram_pairs=10,target_frame_pairs=10,first_target_frames=first_target,
            branch_ram_sha256=sha(out/'branch-ram.hex'),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
        raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials')}))


if __name__ == '__main__': main()
