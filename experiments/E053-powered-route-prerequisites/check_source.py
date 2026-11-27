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
 for relative in ['acquisition-source/source-facts.json','acquisition-source/cannon-dependency-pins.json','acquisition-source/cannon-contact-appendix-pins.json','powered-geometry/facts.json']:
  facts=json.loads((HERE/relative).read_text())
  for path,digest in facts['pins'].items():
   assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
   pins.add(path)
 for row in csv.DictReader((HERE/'acquisition-source/baseline-states.csv').open()):
  assert all(original[row['frame']][key]==value for key,value in row.items()),row['frame']
  observations+=1;values+=len(row)
 # Generous joint bound: instant player cap, perfect shot, best enemy fraction,
 # big-player box, and up to26 rising post-bounce updates. No new position writer.
 acceptance=11710+((3097*256-412128)+639)//640
 assert acceptance==12305
 possible=[]
 for flight in range(1,400):
  bill=(3056*256+255+384*flight)//256
  bounce_max=(bill+11)*256+255
  travel=max(0,(3446*256-bounce_max+639)//640)
  if travel<=26:possible.append((acceptance+flight-1+travel,flight,travel))
 assert min(possible)==(12539,209,26)
 geometry=json.loads((HERE/'powered-geometry/facts.json').read_text())
 bound=geometry['contact_bound'];assert bound['start_x_256']==411856
 x,raw=bound['start_x_256'],5
 for step in range(1,744):
  raw=min(40,raw+2);x+=raw*16
  if step==742:assert x<3446*256
 assert x>=3446*256 and bound['earliest_contact']==11730+743
 f=json.loads((HERE/'transition-followup/facts.json').read_text())
 for t in f['transitions']:
  assert t['duration']==t['ready']-t['entry']
  assert int(original[str(t['entry'])]['engine'])==t['entry_engine']
  assert int(original[str(t['mode0'])]['task'])==0
  assert int(original[str(t['emergence'])]['engine'])==7
  assert int(original[str(t['ready'])]['engine'])==8
 assert 4368-(17589-17497)*3/2-4152==78
 return dict(input_pins=len(pins),original_observations=observations,retained_values=values,new_input_histories=0,emulator_updates=0,optimistic_ordinary_bill_flag=12539)

if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
