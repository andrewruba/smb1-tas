#!/usr/bin/env python3
"""Repair paratroopa contact before the waiting sequence for selected Bill setups."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def mod(name):
 s=importlib.util.spec_from_file_location(name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
g=mod('generate');c=mod('continue')
BASES=['p12168-l-n1','p12148-l-n1','j12145-s3-h9']
def generate(part):
 pads=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')]
 indexed={t['id']:t for f in ['steering','jumps'] for t in g.generate(f)['trials']}
 controls=[dict(id='noop',edits=[])]+[dict(id=f's{i}-unchanged',edits=indexed[name]['edits']) for i,name in enumerate(BASES)]
 trials=[]
 for index,name in enumerate(BASES):
  for jumpdelta in range(-3,4):
   for hold in [1,2,4,8,12,16,20,21,22,24,26,28]:
    for waitdelta in range(-2,3):
     masks={}
     for edit in indexed[name]['edits']:
      for f in range(edit['frame'],edit['frame']+edit['length']):masks[f]=edit['buttons']
     for f in range(min(12275,12275+waitdelta),12501):
      masks[f]=pads[f-waitdelta-1] if f>=12275+waitdelta else '........'
     start=12248+jumpdelta
     for f in range(min(12248,start),max(12269,start+hold)):masks.setdefault(f,pads[f-1])
     for f in range(12248,12269):masks[f]=masks[f][:7]+'.'
     for f in range(start,start+hold):masks[f]=masks[f][:7]+'A'
     trials.append(dict(id=f's{index}-j{jumpdelta+3}-h{hold}-w{waitdelta+2}',edits=g.compress(masks)))
 assert len(trials)==1260
 return dict(branch_frame=12120,end_frame=13250,target=c.TARGET,trials=controls+trials[part*630:(part+1)*630])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,choices=[0,1],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
