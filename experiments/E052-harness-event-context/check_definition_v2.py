#!/usr/bin/env python3
"""Verify fixed historical inputs and observation plan; never emulate."""
import hashlib
import importlib.util
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent

def check():
 d=json.loads((HERE/'definition-v2.json').read_text())
 for name,expected in d['files_sha256'].items():
  assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
 spec=importlib.util.spec_from_file_location('v3',ROOT/'scripts/try_inputs_v3.py')
 h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 _,lines,indices,inputs=h.h.read_movie(ROOT/d['movie'])
 total=dict(max_episodes=0,max_control_replays=0,max_emulated_frames=0,max_context_snapshots=0)
 for name,source in d['configs'].items():
  c=json.loads((HERE/name).read_text());old=json.loads((ROOT/source).read_text())
  legacy={k:v for k,v in c.items() if k!='event_context'};legacy['schema_version']=2
  if name=='children.json':
   old['trials']=[t for t in old['trials'] if t['id']=='hold-5']
   old['continuations'][0]['trials']=[t for t in old['continuations'][0]['trials'] if t['id'] in ['jump-16087-h6','jump-16090-h6']]
   old['limits']={'max_episodes':4,'max_emulated_frames':18626}
  assert legacy==old,'Only declared observer fields/subset may differ'
  job=h.validate_config(c,inputs);h.reference_files(job)
  for key,value in job['bounds'].items():total[key]+=value
  archived=ROOT/d['historical_runs'][name]
  manifest=json.loads((archived/'run.json').read_text())
  for filename,digest in manifest['outputs_sha256'].items():
   assert h.sha(archived/filename)==digest,filename
  for eid,content in h.exports(c,lines,indices).items():
   assert h.h.digest(content)==manifest['candidate_sha256'][eid+'.fm2'],eid
 assert total==d['aggregate_bounds'],total
 return d,total

if __name__=='__main__':
 d,total=check();print(json.dumps(dict(pins=len(d['files_sha256']),bounds=total,new_input_histories=0),sort_keys=True))
