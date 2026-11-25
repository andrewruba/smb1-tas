#!/usr/bin/env python3
"""Rebuild compact earlier-history evidence from completed E014 local runs."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent;LOCAL=ROOT/'local/experiments/E014'
RUNS=['earlier-hops-001','earlier-hops-002','earlier-steering-001']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rs):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs)
def main():
 catalog=[];screen=[];events=[];checks=[];hashes=set();allstats=[]
 for name in RUNS:
  folder=LOCAL/name;run=json.loads((folder/'run.json').read_text());assert run['status']=='complete'
  obsdir=LOCAL/(name+'-observed');obs=json.loads((obsdir/'observation.json').read_text());assert obs['status']=='complete' and sha(folder/'run.json')==obs['source_run_sha256']
  for path,digest in obs['outputs_sha256'].items():assert sha(obsdir/path)==digest
  result=rows(folder/'results.csv');byid={r['trial_id']:r for r in result};assert byid['baseline']['ram_sha256']==byid['noop']['ram_sha256']
  assert run['candidate_sha256']['noop.fm2']==run['hashes_sha256']['movie']
  assert run['candidate_sha256']['r000.fm2']=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
  hashes.update(run['candidate_sha256'].values())
  sr=rows(obsdir/'summary.csv');cps=rows(obsdir/'checkpoints.csv');at={(r['trial_id'],int(r['frame'])):r for r in cps}
  right=[];free=[];near=[]
  for r in sr:
   if r['trial_id']=='baseline':continue
   c=at[(r['trial_id'],12223)];iscontrol=r['trial_id'] in ['noop','r000'];ram=byid[r['trial_id']]['ram_sha256']
   row=dict(batch=name,trial_id=r['trial_id'],control=iscontrol,movie_sha256=run['candidate_sha256'][r['trial_id']+'.fm2'],mario_x_12223=c['mario_x'],camera_12223=c['camera_x'],slot1_flag_12223=c['slot1_flag'],slot1_id_12223=c['slot1_id'],slot1_x_12223=c['slot1_x'],slot1_fraction_12223=c['slot1_fraction'],cannon3_timer_12223=c['cannon3_timer'],paratroopa_first_frame=r['paratroopa_first_frame'],paratroopa_first_slot=r['paratroopa_first_slot'],first_lower_right=r['first_lower_right'],slot1_last_clear=r['slot1_last_clear_12180_12230'],death_frame=r['death_frame'],below_playfield_frame=r['below_playfield_frame'],lose_life_frame=r['lose_life_frame'],ram_sha256=ram)
   screen.append(row)
   if not iscontrol:
    if r['first_lower_right']:right.append(int(r['first_lower_right']))
    if c['slot1_flag']=='0':free.append(float(c['mario_x']))
    if float(c['mario_x'])>=3097 and c['world']=='7' and c['level']=='1' and c['engine']=='8':near.append(row)
  chosen={'baseline','noop','r000','j12102-s3-h23','j12039-s1-h23','j11981-s2-h24','p12120-r-n1'}
  events.extend(dict(batch=name,**r) for r in rows(obsdir/'events.csv') if r['trial_id'] in chosen)
  checks.extend(dict(batch=name,**r) for r in cps if r['trial_id'] in chosen)
  stats=dict(earliest_noncontrol_lower_right=min(right) if right else None,largest_mario_x_with_slot1_empty=max(free) if free else None,right_safe_mario_states=len(near),right_safe_slot1_empty=sum(r['slot1_flag_12223']=='0' for r in near),minimum_cannon3_timer_among_right_safe=min([int(r['cannon3_timer_12223']) for r in near],default=None))
  allstats.append(stats)
  catalog.append(dict(name=name,entries=len(run['config']['trials']),run_sha256=sha(folder/'run.json'),results_sha256=sha(folder/'results.csv'),source=run['source'],hashes=run['hashes_sha256'],restoration='passed',observer=obs,screen_summary=stats))
 manifest=dict(entries=sum(x['entries'] for x in catalog),distinct_movie_hashes=len(hashes),seed='E013 upper-earlier',runs=catalog,scripts_sha256={f.name:sha(f) for f in HERE.glob('*.py')},note='Entries include repeated no-op seed and restoredR000 controls. Automatic baseline rows and observer replays are excluded. Horizon12280 screens cannot measure correct8-3 arrival.')
 assert manifest['entries']==1800
 (HERE/'run-summary.json').write_text(json.dumps(manifest,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-bill-events.csv',events);write(HERE/'selected-checkpoints.csv',checks)
 print(json.dumps({k:manifest[k] for k in ['entries','distinct_movie_hashes']}));print(json.dumps(allstats))
if __name__=='__main__':main()
