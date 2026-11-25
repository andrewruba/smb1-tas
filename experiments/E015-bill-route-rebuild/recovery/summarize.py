#!/usr/bin/env python3
"""Compact evidence for E015's staged cannon-contact recovery searches."""
import csv,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['recovery-ledge-001','recovery-ledge-002','recovery-ledge-003','recovery-shape-001','recovery-shape-002','recovery-shape-003','recovery-shape-004','recovery-facing-001','recovery-facing-002','recovery-composed-001','recovery-ground-001']
SELECTED={'ledge-recovered-slot0':('recovery-ledge-002','ledge-j12206-h1-prelr2'),'ledge-recovered-distance':('recovery-ledge-002','ledge-j12206-h5-prelr2')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 records=[];screen=[];checks=[];events=[];hashes=set();(HERE/'candidates').mkdir(exist_ok=True)
 for name in RUNS:
  run=LOCAL/name;obs=LOCAL/(name+'-observed');m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());assert m['status']==o['status']=='complete'
  assert o['source_run_sha256']==sha(run/'run.json')
  for file,digest in o['outputs_sha256'].items():assert sha(obs/file)==digest
  results=read(run/'results.csv');assert results[0]['ram_sha256']==next(r for r in results if r['trial_id']=='noop')['ram_sha256']
  assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie'];hashes.update(m['candidate_sha256'].values())
  cp=read(obs/'checkpoints.csv');at={r['trial_id']:r for r in cp if r['frame']=='12223'};summaries={r['trial_id']:r for r in read(obs/'summary.csv')}
  for row in results[1:]:
   ident=row['trial_id'];s=summaries[ident];c=at[ident]
   screen.append(dict(batch=name,trial_id=ident,movie_sha256=m['candidate_sha256'][ident+'.fm2'],ram_sha256=row['ram_sha256'],mario_x12223=c['mario_x'],mario_y12223=c['mario_y'],camera12223=c['camera_x'],cannon3_timer12223=c['cannon3_timer'],slot1_free12223=s['slot1_free_after12223'],slot1_id12223=c['slot1_id'],paratroopa_frame=s['paratroopa_first_frame'],paratroopa_slot=s['paratroopa_first_slot'],lower_right=s['first_lower_right'],end_x=s['end_x'],end_y=s['end_y'],end_y_high=s['end_y_high'],below_frame=s['below_playfield_frame'],death_frame=s['death_frame']))
  selected_ids=[ident for batch,ident in SELECTED.values() if batch==name]
  if selected_ids:
   checks.extend(dict(batch=name,**r) for r in cp if r['trial_id'] in selected_ids+['baseline'])
   events.extend(dict(batch=name,**r) for r in read(obs/'events.csv') if r['trial_id'] in selected_ids+['baseline'])
  records.append(dict(name=name,entries=len(m['config']['trials']),branch=m['config']['branch_frame'],end=m['config']['end_frame'],source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),observer=o,restore_controls='passed'))
 selected={}
 for name,(batch,ident) in SELECTED.items():
  src=LOCAL/batch/'candidates'/f'{ident}.fm2';dst=HERE/'candidates'/f'{name}.fm2';shutil.copy2(src,dst)
  selected[name]=dict(batch=batch,trial_id=ident,sha256=sha(dst),row=next(r for r in screen if r['batch']==batch and r['trial_id']==ident))
 total=sum(r['entries'] for r in records);assert total==6559
 free=[r for r in screen if r['slot1_free12223']=='1'];assert max(float(r['mario_x12223']) for r in free)==3054
 assert min(int(r['lower_right']) for r in screen if r['lower_right'])==12225
 summary=dict(explicit_entries=total,distinct_movie_hashes=len(hashes),runs=records,selected=selected,earliest_lower_right=12225,max_mario_x_with_slot1_free12223=3054,seed_x12223=3042.9375,local_x_recovery_pixels=11.0625,notes='All runs end12280; no next-level or full-run saving measured. Observers rerun identical inputs and are not new trials. Slot0 reassignment achieved by recovered h1/h2 jump, but delayed to12230; slot1lowerallocation12232 rejects12233. No independent FCEUX in this sub-arm.')
 probe=LOCAL/'recovery-physics-001';pm=json.loads((probe/'probe.json').read_text());assert pm['status']=='complete' and sha(probe/'trace.csv')==pm['trace_sha256'];summary['physics_probe']=pm;shutil.copy2(probe/'trace.csv',HERE/'physics-checkpoints.csv')
 summary['scripts_sha256']={p.name:sha(p) for p in HERE.glob('*.py')};summary['composed_config_sha256']=sha(HERE/'composed.json');summary['composed_sources_sha256']=sha(HERE/'composed-sources.json')
 (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'selected-bill-events.csv',events)
 print(total,'entries;',len(hashes),'distinctmovies; evidence and controls passed')
if __name__=='__main__':main()
