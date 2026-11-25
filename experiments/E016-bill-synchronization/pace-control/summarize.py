#!/usr/bin/env python3
"""Audit the fast-approach control and retain compact ending comparisons."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LOCAL=ROOT/'local/experiments/E016'
RUNS=['pace-direct-001','pace-finish-001','pace-top-001','pace-phase-001','pace-phase-002']
SELECTED={'direct-ordinary-no-fireworks':('pace-finish-001','finish-first6-j12362-h1'),
          'early-pole-three-fireworks':('pace-phase-002','phase-p1-j12308-h5-straight')}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def ready(r):return all(int(r[k])==v for k,v in dict(world=7,level=2,mode=1,task=3,engine=8,area_type=1,area_pointer=33,entrance_page=8).items())


def main():
    records=[];screen=[];checks=[];hashes=set()
    for name in RUNS:
        run=LOCAL/name;obs=LOCAL/(name+'-observed')
        m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text())
        assert m['status']==o['status']=='complete'
        assert o['source_run_sha256']==sha(run/'run.json')
        for file,h in o['outputs_sha256'].items():assert sha(obs/file)==h
        results=read(run/'results.csv');summaries={r['trial_id']:r for r in read(obs/'summary.csv')}
        assert results[0]['trial_id']=='baseline' and results[0]['target_frame']=='13122'
        noop=next(r for r in results if r['trial_id']=='noop')
        assert noop['ram_sha256']==results[0]['ram_sha256'] and noop['target_frame']=='13122'
        assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
        hashes.update(m['candidate_sha256'].values())
        for r in results[1:]:
            s=summaries[r['trial_id']]
            screen.append(dict(batch=name,trial_id=r['trial_id'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],
                ready_frame=r['target_frame'],pole_engine4=s['pole_engine4'],pole_engine5=s['pole_engine5'],
                pole_clock4=s['pole_clock4'],pole_clock5=s['pole_clock5'],first_fireworks=s['first_fireworks'],
                finish_max_x=s['finish_max_x'],death_frame=s['death_frame'],below_playfield_frame=s['below_playfield_frame'],
                end_y_high=s['end_y_high'],ram_sha256=r['ram_sha256']))
        ids=['baseline']+[ident for batch,ident in SELECTED.values() if batch==name]
        if name=='pace-direct-001':ids.append('direct-h32')
        checks.extend(dict(batch=name,**r) for r in read(obs/'checkpoints.csv') if r['trial_id'] in ids)
        records.append(dict(name=name,entries=len(m['config']['trials']),branch=m['config']['branch_frame'],horizon=m['config']['end_frame'],
            hashes=m['hashes_sha256'],source=m['source'],run_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),
            observer=o,controls='passed'))
    assert sum(r['entries'] for r in records)==1425
    noncontrols=[r for r in screen if r['trial_id']!='noop']
    assert min(int(r['ready_frame']) for r in noncontrols if r['ready_frame'])==13185
    assert min(int(r['pole_engine4']) for r in noncontrols if r['pole_engine4'])==12362
    assert not any(r['pole_engine5'] and not r['pole_engine4'] for r in noncontrols)
    selected={}
    for name,(batch,ident) in SELECTED.items():
        movie=HERE/'candidates'/(name+'.fm2');row=next(r for r in screen if r['batch']==batch and r['trial_id']==ident)
        assert sha(movie)==row['movie_sha256'];selected[name]=dict(batch=batch,trial_id=ident,row=row)
    probes={};comparison=[]
    for name in ['pace-direct-probe-001','pace-ordinary-probe-001','pace-early-probe-001']:
        path=LOCAL/name;m=json.loads((path/'probe.json').read_text());assert sha(path/'trace.csv')==m['trace_sha256']
        rows=read(path/'trace.csv');m['observed_ready']=next((int(r['frame']) for r in rows if ready(r)),None)
        if name!='pace-direct-probe-001':
            p=next(r for r in rows if r['engine'] in ['4','5']);m['observed_pole_frame']=int(p['frame']);m['observed_pole_engine']=int(p['engine']);m['observed_pole_clock']=int(p['timer_hundreds'])*100+int(p['timer_tens'])*10+int(p['timer_units'])
            m['observed_fireworks']=next(int(r['fireworks']) for r in rows if r['fireworks']!='0')
            frames={12287,12288,12310,12360,12362,12363,12364,12374,12375,12424,12435,13122,13185,13248,13400}
            comparison.extend(dict(probe=name,**r) for r in rows if int(r['frame']) in frames)
        probes[name]=m
    assert probes['pace-ordinary-probe-001']['observed_ready']==13185 and probes['pace-ordinary-probe-001']['observed_fireworks']==255
    assert probes['pace-early-probe-001']['observed_ready']==13248 and probes['pace-early-probe-001']['observed_fireworks']==3
    vf=LOCAL/'fceux-direct-001/validation.json'
    vm=json.loads(vf.read_text());assert vm['status']=='complete' and vm['world8_3_ready']==13185
    assert vm['hashes']['movie']==selected['direct-ordinary-no-fireworks']['row']['movie_sha256']
    assert sha(vf.parent/'trace.csv')==vm['trace_sha256']
    summary=dict(explicit_entries=1425,distinct_movie_hashes=len(hashes),runs=records,selected=selected,probes=probes,
        best_new_ready=13185,baseline_ready=13122,level_frames_later=63,
        best_no_fireworks_pole=12374,baseline_pole=12475,pole_frames_earlier=101,
        earliest_any_pole=12362,earliest_any_pole_fireworks=3,
        completed_noncontrol_entries=sum(bool(r['ready_frame']) for r in noncontrols),
        direct_engine5_noncontrol_entries=0,promoted=False,root_fceux_validation=vm,root_fceux_manifest_sha256=sha(vf),
        note='All search rows use a full13400 horizon. The ordinary pace control reaches the pole earlier yet reaches8-3 later. No direct engine5/Bill-assisted ending in this finite family. Root independently verified ordinary no-fireworks readiness13185 in pinned FCEUX; no full-game claim.',
        scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')})
    (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'comparison.csv',comparison)
    print('1425 entries;',len(hashes),'distinct movies; best no-fireworks ready13185; controls and hashes passed')


if __name__=='__main__':main()
