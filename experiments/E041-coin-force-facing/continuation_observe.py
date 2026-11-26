#!/usr/bin/env python3
"""Observe the exact completed195-entry continuation without new inputs."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path
import check_continuation

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();check_continuation.check()
    run,out=args.run.resolve(),args.out.resolve()
    assert run.parent==out.parent==ROOT/'local/experiments/E041'
    source=json.loads((run/'run.json').read_text())
    config=json.loads((HERE/'continuation-config.json').read_text())
    parent=HERE/'candidates/combined.fm2';runner=ROOT/'external/nesl/build/nesl';worker=HERE/'continuation_observe.lua'
    assert source['status']=='complete' and source['config']==config
    for key,path in [('movie',parent),('config',HERE/'continuation-config.json'),('runner',runner),
                     ('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path)==source['hashes_sha256'][key],key
    spec=importlib.util.spec_from_file_location('e041_continuation_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent)
    job=h.validate_config(config,inputs);job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,driver_sha256=sha(Path(__file__)),
        worker_sha256=sha(worker),runner_sha256=sha(runner),branch_frame=6790,end_frame=6843,
        explicit_reobservations=195,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        rows=list(csv.DictReader((out/'checkpoints.csv').open()))
        saved=list(csv.DictReader((HERE/'evidence/pilot-checkpoints.csv').open()))
        expected=next(r for r in saved if r['trial_id']=='combined' and r['frame']=='6791')
        actual=next(r for r in rows if r['trial_id']=='inherited-control' and r['frame']=='6791')
        fields=[k for k in expected if k not in ('trial_id','frame')]
        assert len(fields)==51 and all(expected[k]==actual[k] for k in fields)
        original={r['trial_id']:r['ram_hex'] for r in csv.DictReader((run/'observations.csv').open())}
        replay={r['trial_id']:r['ram_hex'] for r in csv.DictReader((out/'terminal.csv').open())}
        assert original==replay and len(original)==196
        report.update(status='complete',pilot_overlap_values=51,pilot_overlap_mismatches=0,
            terminal_ram_pairs=196,terminal_ram_values=196*2048,branch_ram_sha256=sha(out/'branch-ram.hex'),
            outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
        raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials')}))


if __name__=='__main__':main()
