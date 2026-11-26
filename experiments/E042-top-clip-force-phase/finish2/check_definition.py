#!/usr/bin/env python3
"""Check frozen one-entry suffix repair; never run gameplay."""
import csv,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def check():
 pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
 for name,digest in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
 subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
 p=json.loads((HERE/'plan.json').read_text())
 assert (p['explicit_new_histories'],p['conditional_histories'],p['preserved_prefix_through'],p['reference_suffix_from'])==(1,0,7237,7238)
 source=json.loads((HERE/'source-evidence.json').read_text());tables={}
 for item in source['sources']:
  for name,digest in item['files_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
  with (ROOT/item['path']/'trace.csv').open() as f:tables[item['id']]={int(r['frame']):r for r in csv.DictReader(f)}
 for frame in source['matching_arrival_frames']:
  assert all(tables['verified_e017'][frame][k]==tables['inherited_pipe'][frame][k]for k in source['matching_fields'])
 with (HERE/'evidence/comparison.csv').open() as f:
  for row in csv.DictReader(f):
   expected=tables[row['source']][int(row['frame'])]
   assert all(row[k]==expected[k]for k in row if k!='source')
 return pins
if __name__=='__main__':print(f'E042 finish2:{len(check())} pins pass; no gameplay.')
