#!/usr/bin/env python3
"""Reproduce acquisition evidence from the pinned completed native run."""
import argparse,csv,hashlib,importlib.util,io,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent

def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.open()))
def collect():
 d,job,movies=module(HERE/'check_definition.py','definition').check()
 h=module(ROOT/'scripts/try_inputs_v3.py','harness')
 run=ROOT/'local/experiments/E053/acquisition-001';m=json.loads((run/'run.json').read_text())
 assert m['status']=='complete' and m['source']['dirty'] is False and m['source']['commit'].startswith('85f7cc5')
 assert m['config']==json.loads((HERE/'config.json').read_text())
 for name,digest in m['outputs_sha256'].items():assert sha(run/name)==digest,name
 for eid,movie in movies.items():assert sha(run/'candidates'/(eid+'.fm2'))==hashlib.sha256(movie).hexdigest()==m['candidate_sha256'][eid+'.fm2']
 assert sha(HERE.parent/'candidates/catch-11636-setup.fm2')==m['candidate_sha256']['catch-11636.fm2']
 ep=rows(run/'episodes.csv');ev=rows(run/'milestones-raw.csv');links=rows(run/'context-events.csv')
 inputs=h.h.read_movie(ROOT/d['movie'])[3]
 h.validate_episode_schedule(job,ep,ev,rows(run/'families.csv'));h.validate_update_counts(job,ep,m['counters'])
 observed=h.validate_context(job,inputs,ep,ev,rows(run/'context.csv'),links,h.episode_overrides(m['config']),m['counters'])
 for row in rows(run/'trace.csv'):
  key=(row['episode_id'],int(row['frame']));data=bytes.fromhex(row['ram_hex'])
  if key in observed:assert observed[key]==data
  observed[key]=data
 for row in ep:observed[(row['episode_id'],int(row['end_frame']))]=bytes.fromhex(row['terminal_ram_hex'])
 expected={'baseline':{'mushroom_collectible':11639},'catch-11636':{'mushroom_collectible':11639,'growth_started':11651,'powered_control':11710},'catch-11637':{'mushroom_collectible':11639}}
 for eid,events in expected.items():assert {r['milestone_id']:int(r['frame']) for r in ev if r['episode_id']==eid}==events
 assert all(r['first_failure_frame']=='' for r in ep)
 counts=dict(episodes=3,control_replays=1,emulated_frames=12087,comparison_frames=119,context_snapshots=80,context_events=5)
 assert m['counters']==counts
 baseline={r['frame']:r for r in csv.DictReader((ROOT/'local/experiments/E025/fresh-r000-001/trace.csv').open())}
 fields={'world':0x75f,'level':0x75c,'mode':0x770,'task':0x772,'engine':14,'state':29,'area_type':0x74e,'area_pointer':0x750,'entrance':0x751,'x_page':109,'x':134,'x_sub':1024,'speed':87,'force':0x705,'y':206,'y_high':181,'y_speed':159,'facing':51,'camera_page':0x71a,'camera_x':0x71c,'collision':0x490,'interval':0x77f,'player_size':0x754,'player_status':0x756}
 comparisons=0
 for (eid,f),b in observed.items():
  if eid=='baseline':
   for name,address in fields.items():assert int(baseline[str(f)][name])==b[address],(f,name)
   comparisons+=len(fields)
 checkpoints=[]
 selected=[11611,11621,11635,11639,11641,11643,11651,11710,11711,11716,11722,11730]
 for eid in expected:
  for f in selected:
   b=observed[(eid,f)]
   checkpoints.append(dict(episode_id=eid,frame=f,ram_sha256=hashlib.sha256(b).hexdigest(),x_256=(b[109]*256+b[134])*256+b[1024],y=b[206],speed=b[87],force=b[0x705],engine=b[14],state=b[29],status=b[0x756],size=b[0x754],previous_ab=b[13],counter=b[9],interval=b[0x77f],timer_control=b[0x747],collision=b[0x490],side_timer=b[0x785],slot5_id=b[27],slot5_state=b[35]))
 primary=observed[('catch-11636',11730)];base=observed[('baseline',11730)]
 x=lambda b:(b[109]*256+b[134])*256+b[1024]
 assert x(base)-x(primary)==68288 #266.75px exact.
 assert observed[('catch-11636',11710)][13]==128
 result=dict(kind='two controller-only acquisition diagnostics; no verified timing gain',
   manifest_sha256=sha(run/'run.json'),definition_sha256=sha(HERE/'definition.json'),counters=counts,
   outputs_sha256=m['outputs_sha256'],candidate_sha256=m['candidate_sha256'],
   historical_baseline_field_comparisons=comparisons,events=expected,
   primary_end_x_256=x(primary),baseline_end_x_256=x(base),gap_256=x(base)-x(primary),
   growth_cleanup_frame=11710,first_normal_control_update=11711,
   previous_ab_at_cleanup=128,limitation='Setup-only native observation. No input changes after horizon; no complete continuation, FCEUX replay or timing gain claimed.')
 out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(checkpoints[0]),lineterminator='\n');w.writeheader();w.writerows(checkpoints)
 return result,out.getvalue()

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
 result,table=collect()
 for name,text in [('evidence.json',json.dumps(result,indent=2)+'\n'),('checkpoints.csv',table)]:
  if args.write:(HERE/name).write_text(text)
  else:assert (HERE/name).read_text()==text,name
 print(json.dumps(dict(counters=result['counters'],baseline_fields=result['historical_baseline_field_comparisons'],gap_pixels=result['gap_256']/256,verified_time_saved=None),sort_keys=True))
