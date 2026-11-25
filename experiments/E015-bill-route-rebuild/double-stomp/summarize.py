#!/usr/bin/env python3
"""Compact evidence for the double-Goomba route and successive repairs."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['double-001','double-002','double-003','double-accelerate-001','double-continue-001']
SELECTED={'double-001':['f12102-h17-rb-s12160-h4'],'double-accelerate-001':['first12102-h17-s12159-n4-l'],'double-continue-001':['plain-j12200-h10-rb']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 runs=[];screen=[];events=[];checks=[];hashes=set()
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';rr=read(p/'results.csv');assert len(rr)==len(m['config']['trials'])+1
  n=next(r for r in rr if r['trial_id']=='noop');assert n['ram_sha256']==rr[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  o=LOCAL/(name+'-observed');om=json.loads((o/'observation.json').read_text());assert om['status']=='complete'
  for f,digest in om['outputs_sha256'].items():assert sha(o/f)==digest
  summary={r['trial_id']:r for r in read(o/'summary.csv')}
  for r in rr[1:]:
   s=summary[r['trial_id']]
   screen.append(dict(batch=name,trial_id=r['trial_id'],horizon=m['config']['end_frame'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],ram_sha256=r['ram_sha256'],**{k:s[k] for k in ['end_x','end_y','end_y_high','end_speed','end_engine','first_lower_spawn','first_lower_right','first_lower_left','paratroopa_first_frame','paratroopa_first_slot','slot1_free_after12223','death_frame','below_playfield_frame','lose_life_frame']}))
  selected=['baseline','noop']+SELECTED.get(name,[])
  events.extend(dict(batch=name,**r) for r in read(o/'events.csv') if r['trial_id'] in selected)
  checks.extend(dict(batch=name,**r) for r in read(o/'checkpoints.csv') if r['trial_id'] in selected)
  hashes.update(m['candidate_sha256'].values());runs.append(dict(name=name,entries=len(m['config']['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observer=om,restoration='passed'))
 probes=[]
 for name in ['double-probe-001','double-probe-002','double-probe-003','double-probe-004']:
  p=LOCAL/name;m=json.loads((p/'probe.json').read_text());assert m['status']=='complete' and sha(p/'trace.csv')==m['trace_sha256'];probes.append(dict(name=name,metadata=m))
 total=dict(explicit_entries=sum(r['entries'] for r in runs),distinct_movies=len(hashes),runs=runs,probes=probes,scripts_sha256={str(p.relative_to(HERE)):sha(p) for p in HERE.glob('*.py')},observer_worker_sha256=sha(HERE/'observe.lua'),screens_worker_sha256=sha(HERE/'screens.lua'),candidates_sha256={p.name:sha(p) for p in (HERE/'candidates').glob('*.fm2')},note='No correct8-3 target here; short state/topology screens only. Observer/probe replays are not new input trials. Full FCEUX verification remains for parent experiment.')
 assert total['explicit_entries']==3461
 write(HERE/'screening.csv',screen);write(HERE/'selected-events.csv',events);write(HERE/'selected-checkpoints.csv',checks)
 (HERE/'run-summary.json').write_text(json.dumps(total,indent=2)+'\n');print(total['explicit_entries'],'entries',len(hashes),'distinct movies')
if __name__=='__main__':main()
