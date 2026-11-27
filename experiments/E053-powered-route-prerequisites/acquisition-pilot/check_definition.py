#!/usr/bin/env python3
import hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent

def check():
 d=json.loads((HERE/'definition.json').read_text())
 for path,digest in d['files_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs_v3.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 _,lines,indices,inputs=h.h.read_movie(ROOT/d['movie'])
 c=json.loads((HERE/'config.json').read_text());job=h.validate_config(c,inputs)
 assert job['bounds']==d['bounds']
 for trial in c['trials']:
  rows=set(f for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length']))
  assert rows==set(range(11612,11731))
 assert c['trials'][0]['edits'][4]['buttons']=='RL......'
 return d,job,h.exports(c,lines,indices)

if __name__=='__main__':
 d,j,m=check();print(json.dumps(dict(pins=len(d['files_sha256']),bounds=j['bounds'],complete_movies=len(m),new_input_histories=2),sort_keys=True))
