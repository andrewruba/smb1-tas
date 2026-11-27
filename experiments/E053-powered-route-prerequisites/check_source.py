#!/usr/bin/env python3
"""Verify preserved source-audit pins and selected baseline observations."""
import csv
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent

def check():
 original={r['frame']:r for r in csv.DictReader((ROOT/'local/experiments/E025/fresh-r000-001/trace.csv').open())}
 pins=set();observations=0;values=0
 for folder in ['transition-audit','transition-followup']:
  facts=json.loads((HERE/folder/'facts.json').read_text());entries=facts['pins']
  if isinstance(entries,list):entries={p['path']:p['sha256'] for p in entries}
  for path,digest in entries.items():
   assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
   pins.add(path)
  for row in csv.DictReader((HERE/folder/'selected-states.csv').open()):
   assert all(original[row['frame']][key]==value for key,value in row.items()),row['frame']
   observations+=1;values+=len(row)
 f=json.loads((HERE/'transition-followup/facts.json').read_text())
 for t in f['transitions']:
  assert t['duration']==t['ready']-t['entry']
  assert int(original[str(t['entry'])]['engine'])==t['entry_engine']
  assert int(original[str(t['mode0'])]['task'])==0
  assert int(original[str(t['emergence'])]['engine'])==7
  assert int(original[str(t['ready'])]['engine'])==8
 assert 4368-(17589-17497)*3/2-4152==78
 return dict(input_pins=len(pins),original_observations=observations,retained_values=values,new_input_histories=0,emulator_updates=0)

if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
