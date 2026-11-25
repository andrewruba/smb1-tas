#!/usr/bin/env python3
"""Rebuild compact E014 evidence from the completed, named local runs."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / 'local/experiments/E014'
RUNS = ['contact-001','contact-002','steering-001','steering-002','steering-003','steering-004','earlier-hops-001','earlier-hops-002','earlier-steering-001','parser-001','parser-002','joint-001','joint-002','selected-continuation-001']
FCEUX = {'redirect-paratroopa':'fceux-redirect-001','free-slot-stalled':'fceux-free-001','delayed-paratroopa':'fceux-delay-001'}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))

def write(path, rows):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)

def main():
    out = HERE / 'evidence'; out.mkdir(exist_ok=True)
    runs, screen, events, checks, hashes = [], [], [], [], set()
    for name in RUNS:
        folder = LOCAL/name
        meta = json.loads((folder/'run.json').read_text())
        assert meta['status'] == 'complete'
        rows = read(folder/'results.csv')
        noop = next(row for row in rows if row['trial_id']=='noop')
        assert noop['ram_sha256'] == rows[0]['ram_sha256']
        assert meta['candidate_sha256']['noop.fm2'] == meta['hashes_sha256']['movie']
        hashes.update(meta['candidate_sha256'].values())
        observed = LOCAL/(name+'-observed' if name.startswith('earlier-') else name+'-observed-001')
        manifest = json.loads((observed/'observation.json').read_text())
        assert manifest['status']=='complete'
        assert manifest['source_run_sha256']==sha(folder/'run.json')
        assert manifest['driver_sha256']==sha(HERE/'observe.py')
        assert manifest['worker_sha256']==sha(HERE/'observe.lua')
        for file, digest in manifest['outputs_sha256'].items():
            assert sha(observed/file)==digest
        summaries = {r['trial_id']:r for r in read(observed/'summary.csv')}
        checkpoints = read(observed/'checkpoints.csv')
        at12223 = {r['trial_id']:r for r in checkpoints if r['frame']=='12223'}
        at12222 = {r['trial_id']:r for r in checkpoints if r['frame']=='12222'}
        for row in rows[1:]:
            ident = row['trial_id']; summary = summaries[ident]; check = at12223[ident]
            screen.append(dict(batch=name,trial_id=ident,horizon=meta['config']['end_frame'],cannon3_timer_before_input12223=at12222[ident]['cannon3_timer'],slot1_flag_before_input12223=at12222[ident]['slot1_flag'],movie_sha256=meta['candidate_sha256'][ident+'.fm2'],target_frame=row['target_frame'],ram_sha256=row['ram_sha256'],**{k:summary[k] for k in ['first_lower_spawn','first_lower_right','first_lower_left','first_upper_right','slot1_free_after12223','paratroopa_first_frame','paratroopa_first_slot','slot1_last_clear_12180_12230','below_playfield_frame','lose_life_frame','death_frame']},**{k:check[k] for k in ['world','level','mode','engine','mario_x','mario_y','mario_y_high','camera_x','cannon3_timer','slot1_flag','slot1_id','slot1_x','enemy_data_offset','area_parser_task']}))
        events.extend(dict(batch=name,**row) for row in read(observed/'events.csv'))
        if name=='selected-continuation-001':
            checks.extend(checkpoints)
        runs.append(dict(name=name,entries=len(meta['config']['trials']),branch=meta['config']['branch_frame'],horizon=meta['config']['end_frame'],target=meta['config'].get('target'),source=meta['source'],hashes=meta['hashes_sha256'],run_sha256=sha(folder/'run.json'),results_sha256=sha(folder/'results.csv'),observer=manifest,baseline_restoration='passed'))
    free = [r for r in screen if r['slot1_free_after12223']=='1' and r['world']=='7' and r['level']=='1' and r['mode']=='1' and r['engine']=='8']
    accepted = [int(r['first_lower_right']) for r in screen if r['first_lower_right']]
    assert min(accepted)==12225
    assert max(float(r['mario_x']) for r in free)==3042.9375
    assert sum(r['entries'] for r in runs)==8767 and len(hashes)==7619
    assert all(not r['target_frame'] for r in screen if r['batch']=='selected-continuation-001' and r['trial_id']!='noop')
    assert next(r for r in screen if r['batch']=='selected-continuation-001' and r['trial_id']=='noop')['target_frame']=='13122'
    validation, fchecks = {}, []
    for name, directory in FCEUX.items():
        folder = LOCAL/directory; meta=json.loads((folder/'validation.json').read_text())
        assert meta['status']=='complete' and meta['world8_3_ready'] is None
        assert sha(folder/'trace.csv')==meta['trace_sha256']
        assert sha(HERE/'candidates'/f'{name}.fm2')==meta['hashes']['movie']
        rows=[{k:int(v) for k,v in r.items()} for r in read(folder/'trace.csv')]
        shot_events=[]
        for row,nxt in zip(rows,rows[1:]):
            if row['world']!=7 or row['level']!=1:continue
            for slot in range(3):
                if row[f'flag{slot}'] and row[f'id{slot}']==51 and row[f'state{slot}']==0 and row[f'page{slot}']*256+row[f'x{slot}']==3056 and row[f'y{slot}'] in [152,184]:
                    shot_events.append(dict(slot=slot,source_y=row[f'y{slot}'],initialization=row['frame'],accepted_flight=nxt['frame'] if nxt[f'flag{slot}'] and nxt[f'id{slot}']==51 and nxt[f'state{slot}']==1 else None,direction=nxt[f'dir{slot}'] if nxt[f'flag{slot}'] and nxt[f'id{slot}']==51 and nxt[f'state{slot}']==1 else None))
        first=lambda pred:next((r['frame'] for r in rows if pred(r)),None)
        validation[name]=dict(measurement=meta,final_cannon_allocations=shot_events,first_below_playfield=first(lambda r:r['world']==7 and r['level']==1 and r['mode']==1 and r['y_high']>1),first_death_animation=first(lambda r:r['mode']==1 and r['engine']==11),first_lose_life=first(lambda r:r['mode']==1 and r['engine']==6))
        for row in rows:
            if row['frame'] in [12199,12207,12208,12211,12215,12222,12223,12224,12225,12232,12233,12280,12334,12400,12470,12590,13122,13250]:
                fchecks.append(dict(candidate=name,**row))
    total=dict(explicit_trial_entries=8767,distinct_movie_hashes=7619,run_count=len(runs),earliest_accepted_lower_right=12225,max_mario_x_with_slot1_empty_at12223=3042.9375,active_empty_slot_entries=len(free),runs=runs,note='Counts include repeated/no-op controls and horizons; observers and FCEUX are verification, not additional input trials. Only selected-continuation-001 tests8-3. Slot1 occupancy is after-frame, not exact pre-cannon state. Full dumps remain ignored local evidence.')
    (out/'run-summary.json').write_text(json.dumps(total,indent=2)+'\n')
    (out/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    write(out/'screening.csv',screen); write(out/'bill-events.csv',events); write(out/'selected-checkpoints.csv',checks); write(out/'fceux-checkpoints.csv',fchecks)
    sources=dict(plan_commit=runs[0]['source']['commit'],scripts_sha256={str(p.relative_to(HERE)):sha(p) for p in HERE.rglob('*') if p.is_file() and p.suffix in ['.py','.lua']},movies_sha256={p.name:sha(p) for p in (HERE/'candidates').glob('*.fm2')},shared_driver_sha256=runs[0]['hashes']['driver'],shared_worker_sha256=runs[0]['hashes']['worker'],fceux_inspector_sha256={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'experiments/E013-bill-direction/inspect_fceux.py',ROOT/'experiments/E013-bill-direction/inspect_fceux.lua']},reference_fceux_validation='local/experiments/E013/fceux-baseline-001/validation.json',reference_fceux_validation_sha256=sha(ROOT/'local/experiments/E013/fceux-baseline-001/validation.json'))
    (out/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    print('8767 entries; 7619 distinct movies; slot, event, hash and selected timing checks passed.')
if __name__=='__main__':main()
