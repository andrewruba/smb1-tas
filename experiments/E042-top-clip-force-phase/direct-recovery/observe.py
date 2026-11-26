#!/usr/bin/env python3
"""Observe one exact direct-recovery job with unchanged E026 Lua; no new inputs."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
import check_definition
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):
    with path.open() as f:yield from csv.DictReader(f)
def match(row,predicate):return all(int(row[k])==v for k,v in predicate.items())
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    check_definition.check();run,out=a.run.resolve(),a.out.resolve()
    assert run.parent==out.parent==ROOT/'local/experiments/E042'
    source=json.loads((run/'run.json').read_text());plan=json.loads((HERE/'plan.json').read_text())
    parents={v['id']:v for v in plan['parents']}
    configs=[q for q in (HERE/'configs').glob('*.json') if json.loads(q.read_text())==source['config']
        and parents[q.stem]['sha256']==source['hashes_sha256']['movie']
        and Path(source['movie']).resolve()==ROOT/parents[q.stem]['path']]
    assert len(configs)==1 and source['status']=='complete'
    config=configs[0];family=config.stem;parent=ROOT/parents[family]['path'];branch=parents[family]['branch_frame']
    runner=ROOT/'external/nesl/build/nesl';worker=ROOT/'experiments/E026-collision-discovery/observe.lua'
    for key,path in [('movie',parent),('config',config),('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert sha(path)==source['hashes_sha256'][key],key
    spec=importlib.util.spec_from_file_location('e042_direct_recovery_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent)
    job=h.validate_config(source['config'],inputs);job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',family=family,source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),
        job_reconstructed=True,job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),
        branch_frame=branch,end_frame=8000,explicit_reobservations=3,new_input_trials=0,automatic_controls=2)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        history={r['frame']:r for r in rows(HERE/'evidence/controls.csv') if r['trial_id']==family}
        fields=[k for k in next(iter(history.values())) if k not in ('trial_id','frame')]
        assert len(history)==6843-branch and len(fields)==51
        base,counts,events,targets,warps={},{},{},{},{}
        historical_values=0;noop_values=0
        for row in rows(out/'checkpoints.csv'):
            name=row['trial_id'];frame=int(row['frame']);counts[name]=counts.get(name,0)+1
            if name=='baseline':
                base[frame]=row
                if str(frame) in history:
                    assert all(row[k]==history[str(frame)][k] for k in fields),frame
                    historical_values+=len(fields)
            elif name=='noop':
                assert all(row[k]==base[frame][k] for k in fields),frame
                noop_values+=len(fields)
            event=events.setdefault(name,dict(trial_id=name,x6843='',y6843='',state6843='',speed6843='',camera6843='',separation6843='',source_entry='',entry_x='',entry_camera='',entry_scroll='',correct_warp='',correct_8_1='',first_engine11=''))
            if frame==6843:
                x=int(row['xpage'])*256+int(row['x'])+int(row['xsub'])/256;cam=int(row['camera_page'])*256+int(row['camera_x'])
                event.update(x6843=x,y6843=int(row['y']),state6843=int(row['state']),speed6843=int(row['speed']),camera6843=cam,separation6843=x-cam)
            if not event['source_entry'] and match(row,plan['source_entry_predicate']):
                event.update(source_entry=frame,entry_x=int(row['xpage'])*256+int(row['x'])+int(row['xsub'])/256,
                    entry_camera=int(row['camera_page'])*256+int(row['camera_x']),entry_scroll=int(row['scroll']))
            if match(row,plan['correct_warp_predicate']):warps.setdefault(name,str(frame));event['correct_warp']=warps[name]
            if match(row,plan['target_observer_predicate']):targets.setdefault(name,str(frame));event['correct_8_1']=targets[name]
            if row['engine']=='11' and not event['first_engine11']:event['first_engine11']=frame
        assert len(counts)==4 and all(n==8000-branch for n in counts.values())
        assert historical_values==(6843-branch)*51 and noop_values==(8000-branch)*51
        results=list(rows(run/'results.csv'));assert len(results)==4
        for row in results:assert row['target_frame']==targets.get(row['trial_id'],''),row['trial_id']
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay={r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==replay and len(original)==4 and all(len(bytes.fromhex(v))==2048 for v in original.values())
        with (out/'events.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(next(iter(events.values()))),lineterminator='\n');w.writeheader();w.writerows(events.values())
        report.update(status='complete',historical_values=historical_values,historical_mismatches=0,noop_values=noop_values,
            terminal_ram_pairs=4,target_frame_pairs=4,first_target_frames=targets,first_correct_warp_frames=warps,
            branch_ram_sha256=sha(out/'branch-ram.hex'),outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error),outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')});raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','family','explicit_reobservations','new_input_trials')}))
if __name__=='__main__':main()
