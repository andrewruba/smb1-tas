#!/usr/bin/env python3
"""Rebuild E013 compact evidence from completed local input runs and FCEUX traces."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent;LOCAL=ROOT/'local/experiments/E013'
RUNS=['controls-001','approach-jumps-001','approach-steering-001','rescue-001','rescue-release-001','approach-continuation-001','approach-adapt-001','approach-contact-001','approach-contact-002','selected-continuation-001']
OBS=['controls-observed-003','approach-jumps-observed-002','approach-steering-observed-002','rescue-observe-002','rescue-release-observed-002']
CASES={'baseline':'fceux-baseline-001','upper-earlier':'fceux-upper-001','lower-phase-lead':'fceux-phase-001','early-left-survives':'fceux-left-001','early-seed-right':'fceux-right-001'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 out=HERE/'evidence';out.mkdir(exist_ok=True);catalog=[];screen=[];hashes=set()
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';rows=read(p/'results.csv');assert len(rows)==len(m['config']['trials'])+1
  noop=next(x for x in rows if x['trial_id']=='noop');assert noop['ram_sha256']==rows[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  hist={}
  for row in rows[1:]:
   key=row['target_frame'] or 'missing_or_no_target';hist[key]=hist.get(key,0)+1
   screen.append(dict(batch=name,trial_id=row['trial_id'],horizon=m['config']['end_frame'],target_frame=row['target_frame'],target_frames_earlier=row['target_frames_earlier'],world=row['world_index'],level=row['level_index'],x_page=row['x_page'],x=row['x_pixel'],x_sub=row['x_subpixel'],ram_sha256=row['ram_sha256']))
  hashes.update(m['candidate_sha256'].values())
  catalog.append(dict(name=name,entries=len(m['config']['trials']),branch=m['config']['branch_frame'],horizon=m['config']['end_frame'],target=m['config'].get('target'),target_histogram=hist,source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),baseline_restoration='passed'))
 observed=[];events=[];summaries=[]
 for name in OBS:
  p=LOCAL/name;m=json.loads((p/'observation.json').read_text());assert m['status']=='complete'
  for file,digest in m['outputs_sha256'].items():assert sha(p/file)==digest
  observed.append(dict(name=name,metadata=m))
  events.extend(dict(batch=name,**r) for r in read(p/'events.csv'));summaries.extend(dict(batch=name,**r) for r in read(p/'summary.csv'))
 validation={};checkpoints=[];all_rows={}
 for name,folder in CASES.items():
  p=LOCAL/folder;m=json.loads((p/'validation.json').read_text());assert m['status']=='complete' and sha(p/'trace.csv')==m['trace_sha256']
  rows=[{k:int(v) for k,v in r.items()} for r in read(p/'trace.csv')];all_rows[name]={r['frame']:r for r in rows};found=[]
  for row,nxt in zip(rows,rows[1:]):
   if row['world']!=7 or row['level']!=1:continue
   for i in range(3):
    if row[f'flag{i}'] and row[f'id{i}']==51 and row[f'state{i}']==0 and row[f'page{i}']*256+row[f'x{i}']==3056 and row[f'y{i}'] in [152,184]:
     if nxt[f'flag{i}'] and nxt[f'id{i}']==51 and nxt[f'state{i}']==1:
      found.append(dict(slot=i,source_y=row[f'y{i}'],initialization=row['frame'],accepted_flight=nxt['frame'],direction=nxt[f'dir{i}'],spawn_fraction=row[f'fraction{i}'],bill_x_at_acceptance=nxt[f'page{i}']*256+nxt[f'x{i}']+nxt[f'fraction{i}']/256,mario_x_at_acceptance=nxt['x_page']*256+nxt['x']+nxt['x_sub']/256))
  first=lambda pred:next((r['frame'] for r in rows if pred(r)),None)
  below=first(lambda r:r['world']==7 and r['level']==1 and r['mode']==1 and r['y_high']>1)
  loss=first(lambda r:r['mode']==1 and r['engine']==6)
  death=first(lambda r:r['mode']==1 and r['engine']==11)
  validation[name]=dict(local_output=str(p.relative_to(ROOT)),measurement=m,accepted_final_cannon_events=found,first_below_playfield=below,first_lose_life=loss,first_death_animation=death,world8_3_ready=m['world8_3_ready'])
  frames={12108,12199,12200,12222,12223,12224,12225,12228,12229,12231,12232,12233,12251,12280,12333,12334,12400,12470,12485,12589,12590,13122,13250}
  for row in rows:
   if row['frame'] in frames:
    entry={k:row[k] for k in ['frame','world','level','mode','task','engine','x_page','x','x_sub','y','y_high','camera_page','camera_x','cannon_timer2','cannon_timer3']}
    for i in range(3):
     for field in ['flag','id','state','dir','page','x','y','fraction']:entry[f'{field}{i}']=row[f'{field}{i}']
    checkpoints.append(dict(candidate=name,**entry))
 def billx(row,i):return row[f'page{i}']*256+row[f'x{i}']+row[f'fraction{i}']/256
 for frame in range(12225,12471):assert billx(all_rows['lower-phase-lead'][frame],0)-billx(all_rows['baseline'][frame],0)==0.5
 assert billx(all_rows['upper-earlier'][12251],2)-billx(all_rows['baseline'][12251],2)==33
 assert validation['baseline']['world8_3_ready']==13122
 assert all(v['world8_3_ready'] is None for k,v in validation.items() if k!='baseline')
 totals=dict(explicit_trial_entries=sum(x['entries'] for x in catalog),distinct_movie_hashes=len(hashes),run_count=len(catalog),runs=catalog,observation_passes=observed,note='Explicit counts include no-op controls and repeated horizons; observer replays/FCEUX are separate verification, not new input variations. Two input seeds: R000 and E010 early-left. death_frame is death-animation/game-over detection; below_playfield_frame and lose_life_frame expose pit failures. Blank death_frame alone does not prove survival.')
 assert totals['explicit_trial_entries']==3575
 (out/'run-summary.json').write_text(json.dumps(totals,indent=2)+'\n');(out/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
 write(out/'screening.csv',screen);write(out/'bill-events.csv',events);write(out/'event-summaries.csv',summaries);write(out/'fceux-checkpoints.csv',checkpoints)
 source=dict(plan_commit=catalog[0]['source']['commit'],scripts_sha256={str(p.relative_to(HERE)):sha(p) for p in HERE.rglob('*') if p.is_file() and p.suffix in ['.py','.lua']},movies_sha256={p.name:sha(p) for p in (HERE/'candidates').glob('*.fm2')},rom_sha256=catalog[0]['hashes']['rom'],shared_driver_sha256=catalog[0]['hashes']['driver'],shared_worker_sha256=catalog[0]['hashes']['worker'])
 (out/'sources.json').write_text(json.dumps(source,indent=2)+'\n')
 print(totals['explicit_trial_entries'],'entries;',len(hashes),'distinct movies; FCEUX event and failure checks passed')
if __name__=='__main__':main()
