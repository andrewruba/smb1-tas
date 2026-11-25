#!/usr/bin/env python3
"""Catalog the lower-gravity setup and longer-hold continuation checks."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['double-gravity-001','double-gravity-002','double-long-gravity-001']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 runs=[];screen=[];checks=[];hashes=set();lowcount=0
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';r=read(p/'results.csv');n=next(x for x in r if x['trial_id']=='noop');assert n['ram_sha256']==r[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  observed=name+'-observed'+('-002'if name.startswith('double-gravity-')else'');o=LOCAL/observed;om=json.loads((o/'observation.json').read_text());assert om['status']=='complete' and om['source_run_sha256']==sha(p/'run.json')
  assert om['worker_sha256']==sha(HERE/'gravity_observe.lua')and om['driver_sha256']==sha(HERE/'gravity_observe.py')
  for f,digest in om['outputs_sha256'].items():assert sha(o/f)==digest
  summaries=read(o/'summary.csv');cp=read(o/'checkpoints.csv');low={x['trial_id'] for x in cp if x['frame']=='12108'and x['fall_gravity']=='96'}
  if name.startswith('double-gravity-'):lowcount+=len(low)
  for x in summaries:
   if x['trial_id']=='baseline':continue
   screen.append(dict(batch=name,movie_sha256=m['candidate_sha256'][x['trial_id']+'.fm2'],fall_gravity_96_at12108=int(x['trial_id']in low),**x))
   assert x['goomba0_gravity']!='96'
  selected=['baseline','noop','b12096-n9-j12105-h31','b12094-n9-j12103-h16']
  checks.extend(dict(batch=name,**x)for x in cp if x['trial_id']in selected)
  hashes.update(m['candidate_sha256'].values());runs.append(dict(name=name,entries=len(m['config']['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observer=om,restoration='passed'))
 assert lowcount==180 and sum(x['entries']for x in runs)==1075
 total=dict(explicit_entries=1075,distinct_movies=len(hashes),initial_variants_with_fall_gravity96_at12108=180,goomba0_stomps_with_gravity96=0,runs=runs,scripts_sha256={p.name:sha(p)for p in HERE.glob('*')if p.is_file()and p.suffix in ['.py','.lua']},note='Initial low-gravity runs observed with corrected metadata-only driver under -observed-002; first observation versions are ignored history. No ROM/RAM modifications; no full-run saving claimed.')
 (HERE/'gravity-run-summary.json').write_text(json.dumps(total,indent=2)+'\n');write(HERE/'gravity-screening.csv',screen);write(HERE/'gravity-selected-checkpoints.csv',checks);print('1075 gravity entries;',len(hashes),'unique movies;',lowcount,'initial low-gravity variants; none stomp G0 at gravity96')
if __name__=='__main__':main()
