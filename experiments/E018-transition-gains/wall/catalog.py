#!/usr/bin/env python3
"""Verify and catalog completed E018 wall trials; never execute gameplay."""
import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path
from common import ROOT, BASE_SHA, sha
from airborne import generate as airborne
from early_ground import generate as early_ground
from upstream import generate as upstream
HERE=Path(__file__).parent
LOCAL=ROOT/'local/experiments/E018'
PINS={'movie':BASE_SHA,'rom':'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de','runner':'efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71','driver':'75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d','worker':'0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
SELECT={'upstream-001':['baseline','hold3-near-control','restore16162-h2-s16180-d16183-D','restore16162-h3-s16180-d16183-D','firsthop16075-h3-s16180-d16183-D','residue-o1-n15-h3-s16180-d16183-D'],'airborne-001':['baseline','air-h2-s16180-d16183-D','air-h3-s16180-d16183-D','air-h4-s16180-d16183-D','air-h5-s16180-d16183-D','air-h6-s16180-d16183-D','air-h7-s16180-d16183-D','air-h8-s16180-d16183-D','air-h6-s16174-d16184-D','air-h6-s16174-d16184-RD','air-h2-s16180-d16184-RD']}
def read(path):return list(csv.DictReader(path.open()))
def write_csv(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256

def main():
    families=[('airborne-001',airborne())]+[(f'early-ground-{i+1:03}',early_ground(i))for i in range(5)]+[('upstream-001',upstream())]
    runs=[];screen=[];selected=[];movie_hashes=set();provenance={};ground_classes={};ground_total=0
    for suffix,config in families:
        name='wall-'+suffix;run=LOCAL/name
        if not(run/'run.json').exists():continue
        meta=json.loads((run/'run.json').read_text());assert meta['status']=='complete'and meta['config']==config,name
        for k,v in PINS.items():assert meta['hashes_sha256'][k]==v,(name,k)
        rows=read(run/'results.csv');assert len(rows)==len(config['trials'])+1 and rows[0]['trial_id']=='baseline'
        obsdir=LOCAL/(name+'-observed');obs=json.loads((obsdir/'observation.json').read_text())
        assert obs['status']=='complete'and obs['source_run_sha256']==sha(run/'run.json')and obs['job_sha256']==sha(run/'job.lua')
        assert obs['worker_sha256']==sha(HERE/'observe.lua')and obs['driver_sha256']==sha(HERE/'observe.py')
        for n,v in obs['outputs_sha256'].items():assert sha(obsdir/n)==v
        summaries=read(obsdir/'summary.csv');assert [(r['trial_id'],r['target_frame'])for r in rows]==[(r['trial_id'],r['target_frame'])for r in summaries]
        summary={r['trial_id']:r for r in summaries};check=read(obsdir/'checkpoints.csv');by={}
        hashes={Path(n).stem:v for n,v in meta['candidate_sha256'].items()};movie_hashes.update(hashes.values())
        for r in check:
            tid=r['trial_id'];frame=int(r['frame']);by.setdefault(tid,{})[frame]=r
            if tid in SELECT.get(suffix,[]):selected.append(dict(run=name,**r))
            if suffix.startswith('early-ground')and frame==16178 and tid.startswith('early-'):
                ground_total+=1
                state={k:v for k,v in r.items()if k not in ['trial_id','frame','input_mask','before_state','before_engine','before_y','before_yspeed']}
                key=tuple(state.items())
                if key not in ground_classes:
                    ground_classes[key]=dict(run=name,trial_id=tid,movie_sha256=hashes[tid],member_count=0,**state)
                ground_classes[key]['member_count']+=1
        targets=Counter();pipes=Counter();air_entries=0
        for row,t in zip(rows[1:],config['trials']):
            tid=t['id'];assert row['trial_id']==tid
            if not t['edits']:assert row['ram_sha256']==rows[0]['ram_sha256']
            s=summary[tid];targets[s['target_frame']or'none']+=1;pipes[s['pipe_entry']or'none']+=1
            if s['pipe_entry']and s['pipe_before_state']!='0':air_entries+=1
            record=dict(run=name,movie_sha256=hashes[tid],**s)
            for f in [16168,16174,16178,16183]:
                r=by.get(tid,{}).get(f)
                for k in ['x','state','y','speed','force','absolute','facing','moving','collision','running_speed','running_timer']:
                    record[k+str(f)]=''if r is None else x(r)if k=='x'else r[k]
            screen.append(record);provenance.setdefault(hashes[tid],[]).append(dict(run=name,trial_id=tid))
        # Preserve the best actual-entry/room or highest-X16183 trial for each completed family.
        candidates=[r for r in screen if r['run']==name]
        best=sorted(candidates,key=lambda r:(int(r['target_frame']or 99999),int(r['pipe_entry']or 99999),-float(r['x16183']or 0),r['trial_id']))[0]
        if best['trial_id']not in SELECT.get(suffix,[]):
            selected.extend(dict(run=name,**r)for r in by[best['trial_id']].values())
        runs.append(dict(name=name,entries=len(config['trials']),branch=config['branch_frame'],horizon=config['end_frame'],source=meta['source'],hashes=meta['hashes_sha256'],manifest_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),config_reproduction='exact',no_op_ram_control='passed',target_distribution=dict(targets),pipe_distribution=dict(pipes),airborne_entry_count=air_entries,observer_path=str(obsdir.relative_to(ROOT)),observer=obs))
    assert sum(r['entries']for r in runs)<=5232
    assert sha(ROOT/'scripts/try_inputs.py')==PINS['driver']and sha(ROOT/'scripts/try_inputs.lua')==PINS['worker']
    evidence=HERE/'evidence';evidence.mkdir(exist_ok=True)
    write_csv(HERE/'screening.csv',screen);write_csv(evidence/'selected-checkpoints.csv',selected)
    classes=list(ground_classes.values())
    if classes:write_csv(evidence/'early-ground-state-classes.csv',classes)
    retained={str(p.relative_to(HERE)):dict(sha256=sha(p),provenance=provenance.get(sha(p),[]))for p in sorted((HERE/'candidates').glob('*.fm2'))}
    assert all(r['provenance']for r in retained.values())
    model_dir=LOCAL/'wall-tail-model-001';model=json.loads((model_dir/'model-report.json').read_text())
    assert model['driver_sha256']==sha(HERE/'tail_model.py')
    assert model['model_cases']==493776 and model['compared_frames']==20480 and model['distinct_model_states']==381
    assert model['executed_emulator_entries']==0 and model['predicted_distinct_endstate_leaders']==0
    for name,digest in model['outputs_sha256'].items():assert sha(model_dir/name)==digest
    for name in ['model-report.json','ranking.csv','seed-members.csv']:
        shutil.copyfile(model_dir/name,evidence/('tail-'+name))
    report=dict(explicit_entries=sum(r['entries']for r in runs),distinct_movie_hashes=len(movie_hashes),harness_runs=len(runs),arm_ceiling=5232,shared_reserve_used=0,model_cases=model['model_cases'],finite_model=model,runs=runs,retained_movies=retained,
        early_ground_state_classes=dict(observed_entries=ground_total,distinct_observed_field_tuples=len(classes),flat_ground_candidates=sum(r['state']=='0'and r['y']=='64'and r['collision']=='255'and r['engine']=='8'for r in classes),note='Every distinct post16178 observed field tuple is preserved, including slower states; these are not complete emulator-state equivalence classes. Representatives reconstruct through real input prefixes.'),
        shared_harness_sha256={n:sha(ROOT/'scripts'/n)for n in ['try_inputs.py','try_inputs.lua']},scripts_sha256={p.name:sha(p)for p in sorted(HERE.glob('*.py'))},observer_worker_sha256=sha(HERE/'observe.lua'),evidence_sha256={str(p.relative_to(HERE)):sha(p)for p in sorted(evidence.glob('*'))},screening_sha256=sha(HERE/'screening.csv'),
        observation_correction='LR is cleared at end of normal engine (prg.asm4143); the observer logs end-of-frame LR, not retained post-filter LR. Its initial manifest wording is overbroad. Before-frame state/UD/raw input are retained; direct LR and foot evidence use root FCEUX instruction snapshots.',
        note='Explicit controls and repeated horizons count. Baseline restoration and read-only observer replays do not count as new candidates. No local position or tied room is an actual timing gain. Root independently verifies selected decisive behavior in FCEUX; no shared tool or record changes.')
    (HERE/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['explicit_entries','distinct_movie_hashes','harness_runs','early_ground_state_classes']},indent=2))
if __name__=='__main__':main()
