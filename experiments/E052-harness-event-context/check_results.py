#!/usr/bin/env python3
"""Recheck archived runs and regenerate compact regression evidence offline."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent

def load_module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):return list(csv.DictReader(path.open()))
def csv_text(data):
 out=io.StringIO();writer=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data);return out.getvalue()

def collect():
 definition,_=load_module(HERE/'check_definition_v2.py','definition_check').check()
 h=load_module(ROOT/'scripts/try_inputs_v3.py','v3_check')
 inputs=h.h.read_movie(ROOT/definition['movie'])[3]
 result=dict(kind='historical observer regression; no new controller histories',
  new_input_histories=0,definition_sha256=sha(HERE/'definition-v2.json'),runs={},
  source_sha256={str(p):sha(ROOT/p) for p in ['external/smb1-disassembly/src/prg.asm','external/smb1-disassembly/src/ram.asm','external/smb1-disassembly/src/defs.asm']})
 events_out=[];movies=set();totals={k:0 for k in ['episodes','control_replays','emulated_frames','comparison_frames','context_snapshots','context_events','historical_ram_pairs','historical_field_values']}
 context_by_run={}
 for config_name,output_name in [('failure.json','failure-002'),('children.json','children-001')]:
  run=ROOT/'local/experiments/E052'/output_name;manifest=json.loads((run/'run.json').read_text())
  assert manifest['status']=='complete' and manifest['source']['dirty'] is False
  assert manifest['source']['commit'].startswith('604e6ad')
  assert manifest['config']==json.loads((HERE/config_name).read_text())
  for name,value in manifest['outputs_sha256'].items():assert sha(run/name)==value,name
  for name,value in manifest['candidate_sha256'].items():assert sha(run/'candidates'/name)==value,name
  movies.update(manifest['candidate_sha256'].values())
  old=ROOT/definition['historical_runs'][config_name]
  oldmanifest=json.loads((old/'run.json').read_text())
  episodes=rows(run/'episodes.csv');events=rows(run/'milestones-raw.csv');families=rows(run/'families.csv')
  ids={r['episode_id'] for r in episodes}
  pairs,fields=0,0
  for filename in ['episodes.csv','milestones-raw.csv','milestones.csv','trace.csv']:
   historical=[r for r in rows(old/filename) if r['episode_id'] in ids]
   actual=rows(run/filename)
   assert len(actual)==len(historical),(filename,len(actual),len(historical))
   for a,b in zip(actual,historical):
    assert {k:a[k] for k in b}==b,(filename,a['episode_id'])
    fields+=len(b)
    if filename!='milestones.csv':pairs+=1  # Scored event duplicates raw RAM.
  for name,value in manifest['candidate_sha256'].items():assert oldmanifest['candidate_sha256'][name]==value
  job=h.validate_config(manifest['config'],inputs)
  h.validate_episode_schedule(job,episodes,events,families)
  h.validate_update_counts(job,episodes,manifest['counters'])
  context=rows(run/'context.csv');links=rows(run/'context-events.csv')
  data=h.validate_context(job,inputs,episodes,events,context,links,h.episode_overrides(manifest['config']),manifest['counters'])
  context_by_run[output_name]=data
  for link in links:events_out.append(dict(run=output_name,**link))
  summary=dict(manifest_sha256=sha(run/'run.json'),counters=manifest['counters'],
    historical_ram_pairs=pairs,historical_field_values=fields,candidate_sha256=manifest['candidate_sha256'],
    outputs_sha256=manifest['outputs_sha256'])
  result['runs'][output_name]=summary
  for key in manifest['counters']:totals[key]+=manifest['counters'][key]
  totals['historical_ram_pairs']+=pairs;totals['historical_field_values']+=fields
 result['totals']=totals;result['distinct_complete_movies']=len(movies)
 assert totals['emulated_frames']==29864 and totals['comparison_frames']==3473
 assert totals['context_snapshots']==159 and totals['context_events']==12
 assert len(movies)==5
 preflight=json.loads((ROOT/'local/experiments/E052/failure-001/run.json').read_text())
 assert preflight['status']=='failed' and preflight['error']=='Unsupported Lua job value' and preflight['outputs_sha256']=={}
 result['preflight_failure']=dict(manifest_sha256=sha(ROOT/'local/experiments/E052/failure-001/run.json'),emulator_launched=False,emulated_frames=0)
 data=context_by_run['failure-002'];eid='donor-four-one-inputs';decoded=[]
 for f in range(4284,4301):
  b=data[(eid,f)]
  decoded.append(dict(frame=f,ram_sha256=hashlib.sha256(b).hexdigest(),engine=b[14],counter=b[9],
   x_256=(b[109]*256+b[134])*256+b[1024],y=b[206],speed=b[87],vertical_speed=b[159],timer_control=b[0x747],
   player_bbox=json.dumps(list(b[0x4ac:0x4b0])),spiny_slot=2,spiny_active=b[17],spiny_id=b[24],
   spiny_x=b[112]*256+b[137],spiny_y=b[209],spiny_bbox=json.dumps(list(b[0x4b8:0x4bc]))))
 before=data[(eid,4290)];odd=data[(eid,4291)];hit=data[(eid,4292)]
 assert before[0x4af]==197 and before[0x4b9]==198
 assert odd[14]==8 and odd[9]==219 and odd[0x4af]==201
 assert hit[14]==11 and hit[9]==220 and hit[24]==18 and hit[17]==1
 assert hit[109]*256+hit[134]==491 and hit[206]==173
 assert hit[112]*256+hit[137]==497 and hit[209]==184
 assert list(hit[0x4ac:0x4b0])==[115,193,125,205] and list(hit[0x4b8:0x4bc])==[121,198,131,204]
 late=data[(eid,6285)]
 assert late[109]*256+late[134]==369
 result['diagnosis']=dict(failure_frame=4292,first_saved_geometric_overlap=4291,
    failure_counter=220,enemy_slot=2,enemy_id=18,late_five_slot_frame=6285,late_five_slot_x=369,
    limit='Full end-of-frame RAM plus verified source support Spiny contact on the next even collision update; no instruction hook was run.')
 return result,csv_text(events_out),csv_text(decoded)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');args=parser.parse_args()
 result,event_csv,window_csv=collect()
 generated={'evidence.json':json.dumps(result,indent=2)+'\n','context-events.csv':event_csv,'failure-window.csv':window_csv}
 for name,text in generated.items():
  if args.write:(HERE/name).write_text(text)
  else:assert (HERE/name).read_text()==text,name
 print(json.dumps(dict(**result['totals'],distinct_movies=result['distinct_complete_movies'],new_input_histories=0),sort_keys=True))
