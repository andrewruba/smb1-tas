#!/usr/bin/env python3
"""Continue every distinct offset-preserving contact retained by the corrected grid."""
import argparse,csv,json
from pathlib import Path
from generate import ROOT,pads,compress
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
base=pads(ROOT/'local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2')
trials=[dict(id='noop',edits=[])]
for number,part in [(3,1),(4,2)]:
 cfg=json.loads((ROOT/f'local/experiments/E008/clip-configs-corrected/clip-{part}.json').read_text());byid={t['id']:t for t in cfg['trials']}
 for r in csv.DictReader((ROOT/f'local/experiments/E008/clip-00{number}/results.csv').open()):
  if r['trial_id'] in ['baseline','noop','j6774-h11-b8-t6790-e6800']:continue
  x=int(r['x_page'])*256+int(r['x_pixel'])+int(r['x_subpixel'])/256
  rel=x-int(r['camera_page'])*256-int(r['camera_pixel'])
  if r['area_pointer']!='47' or r['x_speed']!='40' or rel<132:continue
  for shift in [-1,0,1]:
   m={f:base[f+shift-1] for f in range(6844,7178)}
   trials.append(dict(id=r['trial_id']+f'-s{shift+1}',edits=byid[r['trial_id']]['edits']+compress(m)))
config=dict(branch_frame=6768,end_frame=7300,target={'0x075f':3,'0x075c':1,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':47,'0x0751':0},trials=trials)
a.out.write_text(json.dumps(config,indent=2)+'\n');print(len(trials))
