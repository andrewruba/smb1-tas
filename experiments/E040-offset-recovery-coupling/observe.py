#!/usr/bin/env python3
"""Read-only exact-job E040 observation; no new inputs or horizon changes."""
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
    assert run.parent==out.parent==ROOT/'local/experiments/E040'
    source=json.loads((run/'run.json').read_text())
    assert source['status']=='complete'
    matches=[p for p in (HERE/'configs').glob('*.json') if json.loads(p.read_text())==source['config']]
    assert len(matches)==1
    config=matches[0]
    parent=HERE/'parents'/(config.stem+'.fm2')
    assert sha(parent)==source['hashes_sha256']['movie']
    assert sha(config)==source['hashes_sha256']['config']
    assert (source['config']['branch_frame'],source['config']['end_frame'])==(6814,6843)
    runner=ROOT/'external/nesl/build/nesl';worker=HERE/'observe.lua'
    assert sha(runner)==source['hashes_sha256']['runner']
    assert sha(ROOT/'scripts/try_inputs.py')==source['hashes_sha256']['driver']
    assert sha(ROOT/'scripts/try_inputs.lua')==source['hashes_sha256']['worker']
    spec=importlib.util.spec_from_file_location('e040_harness',ROOT/'scripts/try_inputs.py')
    harness=importlib.util.module_from_spec(spec);spec.loader.exec_module(harness)
    _,_,_,inputs=harness.read_movie(parent)
    job=harness.validate_config(source['config'],inputs)
    job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+harness.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==harness.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),
        runner_sha256=sha(runner),branch_frame=6814,end_frame=6843,
        explicit_reobservations=len(source['config']['trials']),new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,
                SMB1_HARNESS_JOB=str(run/'job.lua'),E040_COLLISION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        if config.stem=='exit6799':
            benchmark=list(csv.DictReader((HERE/'evidence/benchmark.csv').open()))
            actual={int(r['frame']):r for r in csv.DictReader((out/'checkpoints.csv').open())
                    if r['trial_id']=='p6817-h1'}
            fields=[k for k in benchmark[0] if k not in ('trial_id','frame')]
            assert len(actual)==len(benchmark)==29 and len(fields)==27
            for expected in benchmark:
                row=actual[int(expected['frame'])]
                assert all(row[k]==expected[k] for k in fields),expected['frame']
            report['benchmark_comparison']=dict(frames=29,ram_fields=27,values=783,mismatches=0,
                complete_movie_identical_to_existing_e017=True)
        report.update(status='complete',branch_ram_sha256=sha(out/'branch-ram.hex'),
            outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
        raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials')}))


if __name__=='__main__':
    main()
