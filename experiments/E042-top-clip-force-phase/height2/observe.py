#!/usr/bin/env python3
"""Exact-job delayed-brake launch observation using the unchanged E026 worker."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path
import check_definition
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):return list(csv.DictReader(path.open()))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();check_definition.check();run,out=a.run.resolve(),a.out.resolve()
    assert run.parent==out.parent==ROOT/'local/experiments/E042'
    m=json.loads((run/'run.json').read_text());config=json.loads((HERE/'config.json').read_text())
    parent=ROOT/json.loads((HERE/'inputs.json').read_text())['parent']['path']
    runner=ROOT/'external/nesl/build/nesl';worker=ROOT/'experiments/E026-collision-discovery/observe.lua'
    assert m['status']=='complete' and m['config']==config
    for key,path in [('movie',parent),('config',HERE/'config.json'),('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path)==m['hashes_sha256'][key],key
    spec=importlib.util.spec_from_file_location('e042_height2_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent);job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(m['rom']))==m['hashes_sha256']['rom']==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),
        runner_sha256=sha(runner),branch_frame=6758,end_frame=6843,explicit_reobservations=8,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        actual={(r['trial_id'],r['frame']):r for r in rows(out/'checkpoints.csv')}
        expected=rows(HERE/'evidence/controls.csv');fields=[k for k in expected[0] if k not in ('trial_id','frame')]
        assert len(expected)==255 and len(fields)==51
        for r in expected:
            v=actual[r['trial_id'],r['frame']];assert all(r[k]==v[k] for k in fields),(r['trial_id'],r['frame'])
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay={r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==replay and len(original)==9
        report.update(status='complete',historical_control_samples=255,historical_control_fields=51,historical_control_values=13005,
            historical_control_mismatches=0,terminal_ram_pairs=9,branch_ram_sha256=sha(out/'branch-ram.hex'),
            outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')});raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials')}))


if __name__=='__main__':main()
