#!/usr/bin/env python3
"""Check fixed E041 continuations and the observed-state threshold-hop bound."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
from collections import Counter,defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BEST='l6791-j6796-h1-p4-r6803-rb-a'
OFFSET='l6791-j6796-h1-p4-r6807-rb-a'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def rows(path):return list(csv.DictReader(path.open()))
def csv_bytes(values):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(values[0]),lineterminator='\n')
    w.writeheader();w.writerows(values);return out.getvalue().encode()
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256
def camera(r):return int(r['camera_page'])*256+int(r['camera_x'])
def signed(value):return int(value) if int(value)<128 else int(value)-256


def build():
    run=ROOT/'local/experiments/E041/continuation-001'
    observed=ROOT/'local/experiments/E041/continuation-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((observed/'observation.json').read_text())
    assert m['status']==o['status']=='complete'
    commit=m['source']['commit'];assert commit.startswith('96f1341') and not m['source']['dirty']
    pins=json.loads((HERE/'continuation-definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        if name==str((HERE/'README.md').relative_to(ROOT)):
            raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert sha(raw)==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha((observed/name).read_bytes())==digest,name
    assert o['source_run_sha256']==sha((run/'run.json').read_bytes())
    assert o['job_sha256']==sha((run/'job.lua').read_bytes())
    config=json.loads((HERE/'continuation-config.json').read_text());assert m['config']==config
    manifest=json.loads((HERE/'continuation-inputs.json').read_text())
    assert sha((HERE/'continuation-config.json').read_bytes())==m['hashes_sha256']['config']==manifest['config_sha256']
    spec=importlib.util.spec_from_file_location('e041_continuation_catalog_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    parent=ROOT/manifest['parent']['path'];raw,lines,indices,inputs=h.read_movie(parent)
    assert sha(raw)==m['hashes_sha256']['movie']==manifest['parent']['sha256']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    outputs={}
    for trial,expected in zip(config['trials'],manifest['movies']):
        output=h.edited_movie(lines,indices,trial);name=trial['id']+'.fm2'
        assert sha(output)==expected['sha256']==m['candidate_sha256'][name]
        assert (run/'candidates'/name).read_bytes()==output
        outputs[trial['id']]=output
    assert len(outputs)==len(set(outputs.values()))==195
    trace=rows(observed/'checkpoints.csv');indexed={(r['trial_id'],int(r['frame'])):r for r in trace}
    assert len(indexed)==len(trace)==196*53
    terminal={r['trial_id']:r['ram_hex'] for r in rows(observed/'terminal.csv')}
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
    assert terminal==original and len(terminal)==196
    pilot=next(r for r in rows(HERE/'evidence/pilot-checkpoints.csv') if r['trial_id']=='combined' and r['frame']=='6791')
    overlap=indexed['inherited-control',6791]
    assert all(pilot[k]==overlap[k] for k in pilot if k not in ('trial_id','frame'))
    context={'world':3,'level':1,'mode':1,'task':3,'engine':8,'area_type':2,'pointer':47,'entrance':0,
             'yhigh':1,'player_size':1,'player_status':0}
    eligible=defaultdict(list);screen=[]
    for trial in config['trials']:
        name=trial['id'];end=indexed[name,6843]
        viable=all(int(end[k])==v for k,v in context.items())
        screen.append(dict(trial_id=name,x=x(end),camera=camera(end),separation=x(end)-camera(end),
            signed_speed=signed(end['speed']),cached_speed=int(end['abs_speed']),force=int(end['force']),
            y=int(end['y']),state=int(end['state']),facing=int(end['facing']),moving=int(end['moving']),
            viable_context=viable,comparable_e017_geometry=viable and end['y']=='112' and end['state']=='0'))
        for frame in range(6791,6844):
            r=indexed[name,frame]
            if all(int(r[k])==v for k,v in context.items()) and r['state']=='0' and int(r['abs_speed'])>=25:
                eligible[name].append(dict(trial_id=name,frame=frame,x=x(r),actual_speed=signed(r['speed']),
                    cached_speed=int(r['abs_speed']),force=int(r['force']),y=int(r['y']),
                    free_instant40_x6843=x(r)+2.5*(6843-frame)))
    assert max(screen,key=lambda r:(r['x'],r['separation']))['trial_id']==BEST
    assert max(screen,key=lambda r:(r['separation'],r['x']))['trial_id']==OFFSET
    all_eligible=[r for rs in eligible.values() for r in rs]
    bound=max(all_eligible,key=lambda r:r['free_instant40_x6843'])
    assert len(all_eligible)==452 and len(eligible)==36 and bound['free_instant40_x6843']==536.625
    assert all(r['actual_speed']==r['cached_speed'] for r in all_eligible)
    bounded=[]
    for trial in config['trials']:
        name=trial['id'];rs=eligible.get(name,[])
        best=max(rs,key=lambda r:r['free_instant40_x6843']) if rs else {}
        bounded.append(dict(trial_id=name,eligible_samples=len(rs),max_free_instant40_x6843=best.get('free_instant40_x6843',''),
            frame=best.get('frame',''),x=best.get('x',''),actual_speed=best.get('actual_speed',''),
            cached_speed=best.get('cached_speed',''),force=best.get('force',''),y=best.get('y','')))
    chosen=outputs[BEST];assert sha(chosen)!=manifest['parent']['sha256']
    r000_path=ROOT/'local/experiments/E017/physics-baseline-001/trace.csv'
    source_pins=json.loads((HERE/'source-evidence.json').read_text())['files_sha256']
    assert sha(r000_path.read_bytes())==source_pins[str(r000_path.relative_to(ROOT))]
    r000=next(r for r in rows(r000_path) if r['frame']=='6843')
    assert int(r000['x_page'])*256+int(r000['x'])+int(r000['x_sub'])/256==534.625
    assert int(r000['camera_page'])*256+int(r000['camera_x'])==402
    assert (r000['x_speed'],r000['y'],r000['state'])==('40','176','0')
    best_end=next(r for r in screen if r['trial_id']==BEST);offset_end=next(r for r in screen if r['trial_id']==OFFSET)
    summary=dict(status='no_gain',experiment='E041',stage='continuation',source_commit=commit,source_dirty=False,
        explicit_entries=195,unique_histories=195,changed_entries=194,harness_controls=2,observer_controls=2,
        branch_frame=6790,end_frame=6843,definition_pins_checked=len(pins),
        observed_samples=len(trace),ram_fields=52,pilot_overlap_values=51,terminal_ram_pairs=196,
        terminal_ram_values=196*2048,best_progress=best_end,best_separation=offset_end,
        e017_comparator=dict(x=558.9375,camera=426,separation=132.9375,speed=40,y=112,state=0),
        r000_comparator=dict(x=534.625,camera=402,separation=132.625,speed=40,y=176,state=0),
        first40_histories=sum(any(int(indexed[t['id'],f]['speed'])==40 for f in range(6791,6844)) for t in config['trials']),
        geometry_counts=[dict(y=y,state=s,count=count) for (y,s),count in Counter((r['y'],r['state']) for r in screen).items()],
        threshold_hop_bound=dict(eligibility=context|{'state':0,'cached_absolute_speed_min':25},
            samples=len(all_eligible),histories=len(eligible),histories_without_eligible_state=195-len(eligible),
            actual_cached_mismatches=0,maximizer=bound,e017_deficit=558.9375-bound['free_instant40_x6843'],
            scope='Grant speed40 immediately after every observed eligible grounded state, with no setup cost or collision loss. Bounds ordinary capped forward displacement through6843 after those states; does not bound altered earlier histories, new displacement contacts or later terrain routes.'),
        retained_candidate=dict(path='candidates/lower-passage.fm2',source_trial=BEST,sha256=sha(chosen),
            parent_sha256=manifest['parent']['sha256'],classification='changed native lower-passage witness; no independent continuation or full-finish verification'),
        source_files_sha256={str(q.relative_to(ROOT)):sha(q.read_bytes()) for q in [run/'run.json',run/'observations.csv',observed/'observation.json',observed/'checkpoints.csv',observed/'terminal.csv',observed/'branch-ram.hex',r000_path]},
        conclusion='The verified earlier brick contact supports subsequent solid-bonk cycles and a lower passage, but every tested6843 endpoint is slower than E017 and lacks its combined camera separation. No further ordinary threshold-hop trial is justified by the observed-state bound. No new section/full-run time or global impossibility is claimed.')
    compact=[r for r in trace if r['trial_id'] in (BEST,OFFSET)]
    return {'evidence/continuation-summary.json':encode(summary),'evidence/continuation-screening.csv':csv_bytes(screen),
            'evidence/threshold-hop-bound.csv':csv_bytes(bounded),'evidence/continuation-selected.csv':csv_bytes(compact),
            'candidates/lower-passage.fm2':chosen}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    outputs=build()
    for name,raw in outputs.items():
        if args.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E041 continuation:195 histories,196 full RAM pairs and452 eligible threshold states checked; no extra trials.')
