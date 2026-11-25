#!/usr/bin/env python3
"""Catalog the independently rebuilt real-slot0 route through8-3 and its timing cost."""
import collections,csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['double-slot0-contact-001','double-slot0-landing-001','double-slot0-stairs-001','double-slot0-wall-001','double-slot0-wall3-001','double-slot0-wait-001','double-slot0-depart-001','double-slot0-bounce-001','double-slot0-ascending-001','double-slot0-micro-001']
SELECTED={RUNS[0]:['contact-j12270-h20-tail21','contact-j12270-h20-tail25'],RUNS[1]:['land-j12258-h32-t25-l12297-n','land-j12258-h32-t25-l12298-n'],RUNS[3]:['wall-l12298-h6-p12357-n1-n'],RUNS[4]:['wall3-s1-h6-p12397-n1-lr'],RUNS[5]:['wait25-n-h3'],RUNS[6]:['depart-p16-r28-b0'],RUNS[7]:['depart-p13-r32-b0'],RUNS[8]:['rising-j12524-h4-r12535','rising-j12524-h4-r12540'],RUNS[9]:['micro-j12523-p12524-n1-n-r12537']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open()as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 runs=[];screen=[];checks=[];events=[];hashes=set();targets=[]
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';rr=read(p/'results.csv');assert len(rr)==len(m['config']['trials'])+1
  n=next(r for r in rr if r['trial_id']=='noop');assert n['ram_sha256']==rr[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  r000=next(r for r in rr if r['trial_id']=='r000');assert r000['target_frame']=='13122'
  o=LOCAL/(name+'-observed');om=json.loads((o/'observation.json').read_text());assert om['status']=='complete'and om['source_run_sha256']==sha(p/'run.json')
  for file,digest in om['outputs_sha256'].items():assert sha(o/file)==digest
  summaries=read(o/'summary.csv');ss={r['trial_id']:r for r in summaries};ev=read(o/'events.csv')
  for r in rr[1:]:
   s=ss[r['trial_id']]
   screen.append(dict(batch=name,trial_id=r['trial_id'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],target_frame=r['target_frame'],frames_later_than_r000=int(r['target_frame'])-13122 if r['target_frame']else'',ram_sha256=r['ram_sha256'],**{k:s[k]for k in ['end_x','end_y','end_y_high','end_speed','end_engine','first_lower_spawn','first_lower_right','first_lower_left','paratroopa_first_frame','paratroopa_first_slot','death_frame','below_playfield_frame','lose_life_frame']}))
   if r['target_frame']and r['trial_id']not in['r000','noop']:targets.append(dict(batch=name,trial_id=r['trial_id'],target_frame=int(r['target_frame']),movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2']))
  chosen=['baseline','noop','r000']+SELECTED.get(name,[])
  for r in read(o/'checkpoints.csv'):
   if r['trial_id']in chosen:r.setdefault('mario_state','');checks.append(dict(batch=name,**r))
  events.extend(dict(batch=name,**r)for r in ev if r['trial_id']in chosen)
  hashes.update(m['candidate_sha256'].values());runs.append(dict(name=name,entries=len(m['config']['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observer=om,restoration='passed',noncontrol_targets=dict(collections.Counter(r['target_frame']for r in rr if r['trial_id']not in['baseline','noop','r000']and r['target_frame'])),noncontrol_lower_bill_defeats=sum(1 for r in ev if r['trial_id']not in['baseline','noop','r000']and r['source_y']=='184'and r['defeated_frame'])))
 probes=[]
 for p in sorted(LOCAL.glob('double-slot0-*')):
  if not(p/'probe.json').is_file():continue
  m=json.loads((p/'probe.json').read_text());assert m['status']=='complete'and sha(p/'trace.csv')==m['trace_sha256'];probes.append(dict(name=p.name,metadata=m))
 timing=[]
 for name in ['double-reference-finish-timing-001','double-slot0-finish-timing-001','double-slot0-ascending-probe-002']:
  p=LOCAL/name;m=json.loads((p/'probe.json').read_text());assert m['trace_sha256']==sha(p/'trace.csv');last={}
  for r in read(p/'trace.csv'):
   if int(r['frame'])in[12471,12475,12521,12525,12539,12540,12543,13332,13353]or any(r[k]!=last.get(k)for k in['engine','star_flag_task','fireworks','level']):timing.append(dict(probe=name,**r))
   last=r
 total=dict(explicit_entries=sum(r['entries']for r in runs),distinct_movies=len(hashes),runs=runs,probes=probes,targets=targets,scripts_sha256={p.name:sha(p)for p in HERE.glob('*')if p.is_file()and p.suffix in['.py','.lua']},candidates_sha256={p.name:sha(p)for p in(HERE/'candidates').glob('slot0-*.fm2')},best=dict(movie='candidates/slot0-completed.fm2',sha256=sha(HERE/'candidates/slot0-completed.fm2'),correct83_frame=13332,frames_later_than_r000=210,lower_bill_right=12275,bill_stomp=12521,pole_engine5=12525,clock_at_pole=336,fireworks_count=6,classification='Bullet Bill flagpole glitch with castle-walk skip; six fireworks; no death'),alternate=dict(movie='candidates/slot0-ascending-ordinary.fm2',correct83_frame=13353,bill_stomp=12525,pole_engine4=12543,clock_at_pole=335,classification='Ascending Bill stomp followed by ordinary flag descent/castle walk; no fireworks'),note='Separate from9502 earlier short-screen entries. All ten runs score correct8-3 through13400 and match R00013122. Native observer replays/probes are not new input trials. Parent owns independent FCEUX validation; no record improvement claimed.')
 micro_rr={r['trial_id']:r for r in read(LOCAL/RUNS[-1]/'results.csv')}
 micro=[];classes=collections.Counter()
 for row in read(LOCAL/(RUNS[-1]+'-observed')/'summary.csv'):
  if row['trial_id']=='baseline':continue
  row=dict(row);trial=row.pop('trial_id');kind='ordinary'if row['pole_engine4']else'bbskip'if row['pole_engine5']else'none'
  micro.append(dict(trial_id=trial,target_frame=micro_rr[trial]['target_frame'],classification=kind,**row))
  if trial not in['noop','r000']:classes[(kind,row['pole_clock5'],row['first_fireworks'])]+=1
 assert classes==collections.Counter({('none','',''):336,('ordinary','335','255'):282,('ordinary','336','6'):12})
 total['micro_entry_outcomes']=[dict(classification=k[0],pole_clock=k[1],fireworks=k[2],count=v)for k,v in sorted(classes.items())]
 write(HERE/'micro-pole-outcomes.csv',micro)
 total['micro_pole_outcomes_sha256']=sha(HERE/'micro-pole-outcomes.csv')
 assert total['explicit_entries']==4988
 (HERE/'continuation-run-summary.json').write_text(json.dumps(total,indent=2)+'\n');write(HERE/'continuation-screening.csv',screen);write(HERE/'continuation-selected-checkpoints.csv',checks);write(HERE/'continuation-selected-events.csv',events);write(HERE/'continuation-timing.csv',timing)
 print(total['explicit_entries'],'continuation entries;',len(hashes),'distinct movies;',len(targets),'noncontrol8-3 successes')
if __name__=='__main__':main()
