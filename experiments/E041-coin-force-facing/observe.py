#!/usr/bin/env python3
"""Replay the exact E041 job through the unchanged pinned E026 observer."""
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
ROOT=HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    check_definition.check()
    run,out=args.run.resolve(),args.out.resolve()
    assert run.parent==out.parent==ROOT/'local/experiments/E041'
    source=json.loads((run/'run.json').read_text())
    config=json.loads((HERE/'config.json').read_text())
    parent=ROOT/json.loads((HERE/'inputs.json').read_text())['parent']['path']
    assert source['status']=='complete' and source['config']==config
    assert sha(parent)==source['hashes_sha256']['movie']
    assert sha(HERE/'config.json')==source['hashes_sha256']['config']
    runner=ROOT/'external/nesl/build/nesl'
    worker=ROOT/'experiments/E026-collision-discovery/observe.lua'
    for key,path in [('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path)==source['hashes_sha256'][key]
    spec=importlib.util.spec_from_file_location('e041_harness',ROOT/'scripts/try_inputs.py')
    harness=importlib.util.module_from_spec(spec);spec.loader.exec_module(harness)
    _,_,_,inputs=harness.read_movie(parent)
    job=harness.validate_config(config,inputs)
    job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+harness.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==harness.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,branch_frame=6758,end_frame=6791,
        explicit_reobservations=6,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        actual={(r['trial_id'],r['frame']):r for r in csv.DictReader((out/'checkpoints.csv').open())}
        benchmark=list(csv.DictReader((HERE/'evidence/controls.csv').open()))
        fields=[k for k in benchmark[0] if k not in ('trial_id','frame')]
        assert len(benchmark)==33 and len(fields)==51
        for expected in benchmark:
            row=actual[(expected['trial_id'],expected['frame'])]
            assert all(row[k]==expected[k] for k in fields),(expected['trial_id'],expected['frame'])
        report.update(status='complete',benchmark_comparison=dict(samples=33,ram_fields=51,values=1683,mismatches=0),
            branch_ram_sha256=sha(out/'branch-ram.hex'),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
        raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials')}))


if __name__=='__main__':
    main()
