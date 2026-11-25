#!/usr/bin/env python3
"""Retiming the waiting/landing sequence for altered Bill-phase setups."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def mod(name):
 s=importlib.util.spec_from_file_location(name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
g=mod('generate');c=mod('continue')
BASES=['p12148-l-n1','p12168-l-n1','p12172-l-n2','p12192-l-n4','j12145-s3-h9']
def generate():
 pads=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')]
 indexed={t['id']:t for f in ['steering','jumps'] for t in g.generate(f)['trials']}
 trials=[dict(id='noop',edits=[])]
 for index,name in enumerate(BASES):
  source=indexed[name];trials.append(dict(id=f's{index}-unchanged',edits=source['edits']))
  for delta in range(-6,7):
   for hopshift in range(-4,5):
    masks={}
    for edit in source['edits']:
     for f in range(edit['frame'],edit['frame']+edit['length']):masks[f]=edit['buttons']
    # Move the brake/wait/approach sequence as a unit. For positive
    # shifts, retain original lead-in frames before the delayed sequence.
    for f in range(min(12275,12275+delta),12501):
     masks[f]=pads[f-delta-1] if f>=12275+delta else pads[f-1]
    original=12318+delta;start=original+hopshift
    for f in range(min(original,start),max(original+6,start+6)):
     masks.setdefault(f,pads[f-1])
    for f in range(original,original+6):masks[f]=masks[f][:7]+'.'
    for f in range(start,start+6):masks[f]=masks[f][:7]+'A'
    trials.append(dict(id=f's{index}-d{delta+6}-j{hopshift+4}',edits=g.compress(masks)))
 assert len(trials)==591
 return dict(branch_frame=12120,end_frame=13250,target=c.TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
