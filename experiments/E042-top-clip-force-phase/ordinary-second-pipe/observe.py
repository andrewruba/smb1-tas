#!/usr/bin/env python3
"""Observe exactly the completed two-entry second-pipe job, including existing RAM watches."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
import check_definition
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def match(r,p):return all(int(r[k])==v for k,v in p.items())
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    check_definition.check();run,out=a.run.resolve(),a.out.resolve();assert run.parent==out.parent==ROOT/'local/experiments/E042'
    plan=json.loads((HERE/'plan.json').read_text());source=json.loads((run/'run.json').read_text())
    config=HERE/'config.json';parent=ROOT/plan['parent']['path'];runner=ROOT/'external/nesl/build/nesl';worker=ROOT/plan['observer']['worker']
    assert source['status']=='complete' and source['config']==json.loads(config.read_text())
    for key,path in [('movie',parent),('config',config),('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:assert sha(path)==source['hashes_sha256'][key],key
    prior=ROOT/plan['source_observer'];provenance=json.loads((HERE/'source-evidence.json').read_text())
    for path,digest in provenance['files_sha256'].items():assert sha(ROOT/path)==digest,path
    spec=importlib.util.spec_from_file_location('e042_second_pipe_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent);job=h.validate_config(source['config'],inputs);job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=str(run.relative_to(ROOT)),source_run_sha256=sha(run/'run.json'),job_reconstructed=True,
        job_sha256=sha(run/'job.lua'),worker_sha256=sha(worker),driver_sha256=sha(Path(__file__)),runner_sha256=sha(runner),
        branch_frame=7082,end_frame=8000,explicit_reobservations=2,automatic_controls=2,new_input_trials=0,
        full_ram_window=[7083,7141],source_observer=plan['source_observer'])
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        old={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='ordinary' and int(r['frame'])>7082}
        observed=rows(out/'checkpoints.csv');index={(r['trial_id'],int(r['frame'])):r for r in observed}
        fields=[k for k in observed[0] if k not in ('trial_id','frame')];assert len(fields)==51
        assert len(old)==918 and len(index)==len(observed)==3*918
        for f in range(7083,8001):
            assert all(old[f][k]==index['baseline',f][k]==index['noop',f][k] for k in fields),f
        for r in rows(HERE/'evidence/controls.csv'):assert all(r[k]==old[int(r['frame'])][k] for k in fields)
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')};terminal={r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==terminal and len(original)==3 and all(len(bytes.fromhex(v))==2048 for v in original.values())
        old_terminal=next(r['ram_hex'] for r in rows(prior/'terminal.csv') if r['trial_id']=='ordinary')
        assert terminal['baseline']==terminal['noop']==old_terminal
        old_ram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='ordinary'}
        assert (out/'branch-ram.hex').read_text().strip()==old_ram[7082]
        snapshots={(r['trial_id'],int(r['frame'])):r['ram_hex'] for r in rows(out/'geometry-ram.csv')}
        assert len(snapshots)==3*59 and all(len(bytes.fromhex(v))==2048 for v in snapshots.values())
        for f in range(7083,7111):assert snapshots['baseline',f]==snapshots['noop',f]==old_ram[f]
        for f in range(7083,7142):assert snapshots['baseline',f]==snapshots['noop',f]
        targets={};warps={};events={}
        for r in observed:
            name=r['trial_id'];f=int(r['frame']);event=events.setdefault(name,dict(trial_id=name,first_ground_from7095='',ground_x='',ground_y='',ground_speed='',first_side_reset='',reset_x='',reset_y='',max_sep7095_7141='',max_sep_frame='',x7141='',camera7141='',sep7141='',y7141='',speed7141='',state7141='',first_death='',source_entry='',correct_warp='',correct_8_1=''))
            x=256*int(r['xpage'])+int(r['x'])+int(r['xsub'])/256;cam=256*int(r['camera_page'])+int(r['camera_x']);sep=x-cam
            if f>=7095 and r['state']=='0' and match(r,plan['normal_room_predicate']) and not event['first_ground_from7095']:
                event.update(first_ground_from7095=f,ground_x=x,ground_y=int(r['y']),ground_speed=int(r['speed']))
            if r['side_timer']=='16' and not event['first_side_reset']:event.update(first_side_reset=f,reset_x=x,reset_y=int(r['y']))
            if 7095<=f<=7141 and match(r,plan['normal_room_predicate']) and (event['max_sep7095_7141']=='' or sep>event['max_sep7095_7141']):event.update(max_sep7095_7141=sep,max_sep_frame=f)
            if f==7141:event.update(x7141=x,camera7141=cam,sep7141=sep,y7141=int(r['y']),speed7141=int(r['speed']),state7141=int(r['state']))
            if r['engine']=='11' and not event['first_death']:event['first_death']=f
            if match(r,plan['source_entry_predicate']) and not event['source_entry']:event['source_entry']=f
            if match(r,plan['correct_warp_predicate']):warps.setdefault(name,str(f));event['correct_warp']=warps[name]
            if match(r,plan['target_observer_predicate']):targets.setdefault(name,str(f));event['correct_8_1']=targets[name]
        for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'')
        with (out/'events.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(next(iter(events.values()))),lineterminator='\n');w.writeheader();w.writerows(events.values())
        report.update(status='complete',historical_trace_values=46818,noop_trace_values=46818,terminal_ram_pairs=3,target_frame_pairs=3,
            full_snapshots=177,prior_full_snapshot_pairs=28,prior_branch_ram_match=True,first_correct_8_1=targets,first_correct_warp=warps,
            outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error));raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','explicit_reobservations','new_input_trials','full_snapshots')}))
if __name__=='__main__':main()
