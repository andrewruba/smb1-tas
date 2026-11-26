#!/usr/bin/env python3
"""Observe one exact completed ledge job with the unchanged E026 worker."""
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
ROOT = HERE.parents[2]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path): return list(csv.DictReader(path.open()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True); parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(); check_definition.check()
    run,out=args.run.resolve(),args.out.resolve()
    assert run.parent==out.parent==ROOT/'local/experiments/E042'
    source=json.loads((run/'run.json').read_text()); plan=json.loads((HERE/'plan.json').read_text())
    parents={p['id']:p for p in plan['parents']}
    configs=[p for p in (HERE/'configs').glob('*.json')
             if json.loads(p.read_text())==source['config']
             and parents[p.stem]['sha256']==source['hashes_sha256']['movie']
             and Path(source['movie']).resolve()==ROOT/parents[p.stem]['path']]
    assert len(configs)==1 and source['status']=='complete'
    config=configs[0]; family=config.stem
    parent=ROOT/parents[family]['path']
    runner=ROOT/'external/nesl/build/nesl'; worker=ROOT/'experiments/E026-collision-discovery/observe.lua'
    for key,path in [('movie',parent),('config',config),('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path)==source['hashes_sha256'][key],key
    spec=importlib.util.spec_from_file_location('e042_ledge2_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent)
    job=h.validate_config(source['config'],inputs); job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',family=family,source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_reconstructed=True,job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),
        runner_sha256=sha(runner),branch_frame=6982,end_frame=8000,explicit_reobservations=2,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        observed=rows(out/'checkpoints.csv'); baseline={r['frame']:r for r in observed if r['trial_id']=='baseline'}
        historical=[r for r in rows(HERE/'evidence/controls.csv') if r['trial_id']==family]
        fields=[k for k in historical[0] if k not in ('trial_id','frame')]
        assert len(historical)==4 and len(fields)==51
        for expected in historical:
            assert all(expected[k]==baseline[expected['frame']][k] for k in fields),expected['frame']
        predicate=dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,pointer=48,entrance=0)
        targets={}
        for row in observed:
            if all(int(row[k])==v for k,v in predicate.items()):targets.setdefault(row['trial_id'],row['frame'])
        results=rows(run/'results.csv'); assert len(results)==3
        for row in results:assert row['target_frame']==targets.get(row['trial_id'],''),row['trial_id']
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay={r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==replay and len(original)==3 and all(len(bytes.fromhex(v))==2048 for v in original.values())
        report.update(status='complete',historical_values=204,historical_mismatches=0,terminal_ram_pairs=3,target_frame_pairs=3,
            first_target_frames=targets,branch_ram_sha256=sha(out/'branch-ram.hex'),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')}); raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','family','explicit_reobservations','new_input_trials')}))


if __name__=='__main__': main()
