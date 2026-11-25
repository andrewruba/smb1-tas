#!/usr/bin/env python3
"""Catalog finite repairs built on the two-frame-earlier chain landing."""
import collections,csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['double-early-001','double-early-002','double-early-003','double-early-accelerate-001','double-early-top-001','double-early-reroute-001','double-early-finish-001']
SELECTED={'double-early-001':['f12100-h19-rb-s12160-h4','f12100-h15-rb-s12145-h16'],'double-early-accelerate-001':['f12100-h19-s12161-n3-l'],'double-early-top-001':['top-j12177-h20-lr','top-j12171-h14-rb'],'double-early-reroute-001':['top-j12177-h20-recover0','top-j12178-h6-recover1'],'double-early-finish-001':['plain-j12195-h10-l']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open()as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def observation(out,run):
 m=json.loads((out/'observation.json').read_text());assert m['status']=='complete'and m['source_run_sha256']==sha(run/'run.json')
 for file,digest in m['outputs_sha256'].items():assert sha(out/file)==digest
 return m

def main():
 runs=[];screen=[];checks=[];events=[];hashes=set();stomps=[]
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';rr=read(p/'results.csv');assert len(rr)==len(m['config']['trials'])+1
  n=next(r for r in rr if r['trial_id']=='noop');assert n['ram_sha256']==rr[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  o=LOCAL/(name+'-observed');om=observation(o,p);summaries=read(o/'summary.csv');summary={r['trial_id']:r for r in summaries}
  for r in rr[1:]:
   s=summary[r['trial_id']]
   screen.append(dict(batch=name,trial_id=r['trial_id'],horizon=m['config']['end_frame'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],ram_sha256=r['ram_sha256'],**{k:s[k]for k in ['end_x','end_y','end_y_high','end_speed','end_engine','first_lower_spawn','first_lower_right','first_lower_left','paratroopa_first_frame','paratroopa_first_slot','slot1_free_after12223','death_frame','below_playfield_frame','lose_life_frame']}))
  chosen=['baseline','noop','r000']+SELECTED.get(name,[])
  checks.extend(dict(batch=name,**r)for r in read(o/'checkpoints.csv')if r['trial_id']in chosen)
  events.extend(dict(batch=name,**r)for r in read(o/'events.csv')if r['trial_id']in chosen)
  hashes.update(m['candidate_sha256'].values());runs.append(dict(name=name,entries=len(m['config']['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observer=om,restoration='passed',right_lower_frames=dict(collections.Counter(r['first_lower_right']for r in summaries if r['trial_id']not in['baseline','noop','r000'])),paratroopa_slots=dict(collections.Counter(r['paratroopa_first_slot']for r in summaries if r['trial_id']not in['baseline','noop','r000']))))
  if name in RUNS[:3]:
   s=LOCAL/(name+'-stomps');sm=observation(s,p);sr=read(s/'summary.csv');stomps.append(dict(name=name,observer=sm,first_goomba_stomps=dict(collections.Counter(r['goomba0_stomp']for r in sr if r['trial_id']not in['baseline','noop','r000']))))
 probes=[]
 for name in ['double-early-top-probe-001','double-early-reroute-probe-001','double-early-finish-probe-001']:
  p=LOCAL/name;m=json.loads((p/'probe.json').read_text());assert m['status']=='complete'and sha(p/'trace.csv')==m['trace_sha256'];probes.append(dict(name=name,metadata=m))
 total=dict(explicit_entries=sum(r['entries']for r in runs),distinct_movies=len(hashes),runs=runs,stomp_observations=stomps,probes=probes,scripts_sha256={p.name:sha(p)for p in HERE.glob('*')if p.is_file()and p.suffix in['.py','.lua']},candidates_sha256={p.name:sha(p)for p in(HERE/'candidates').glob('early-chain-*.fm2')},note='Native partial-route screens only. No earlier useful lower Bill or correct8-3 arrival improvement. Three full-start native probes and all restore controls pass. Observer/probe replays are not new input trials; native evidence is not independent FCEUX verification.')
 assert total['explicit_entries']==4966
 (HERE/'early-run-summary.json').write_text(json.dumps(total,indent=2)+'\n');write(HERE/'early-screening.csv',screen);write(HERE/'early-selected-checkpoints.csv',checks);write(HERE/'early-selected-events.csv',events)
 print(total['explicit_entries'],'early-chain entries;',len(hashes),'distinct movies')
if __name__=='__main__':main()
