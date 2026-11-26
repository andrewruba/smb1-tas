#!/usr/bin/env python3
"""Finite E019 Start/pause schedules; suffix is shifted, not silently dropped."""
import argparse, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
s=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
def mask(v):return ''.join(c if v & (1 << (7-i)) else '.' for i,c in enumerate(h.BUTTONS))
def edits(rows):
 out=[]
 for f,m in rows:
  if out and out[-1]['buttons']==mask(m) and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=mask(m)))
 return out
def generate(family):
 _,_,_,inputs=h.read_movie(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
 pairs=([(12210,d) for d in (45,46,64)] if family=='pilot' else ([(12190,32767)] if family=='cycle' else [(p,d) for p in (12080,12190) for d in range(45,173)]))
 end=44960 if family=='cycle' else 12600
 trials=[dict(id='noop',edits=[])]
 for p,d in pairs:
  # Pause row p contributes no gameplay; unpause row p+d consumes original row p.
  rows=[(p,8)]+[(f,0) for f in range(p+1,p+d)]+[(p+d,inputs[p-1][1]|8)]
  rows += [(f,inputs[f-d-1][1]) for f in range(p+d+1,end+1)]
  trials.append(dict(id=f'p{p}-d{d}',edits=edits(rows)))
 return dict(branch_frame=min(p for p,d in pairs)-1,end_frame=end,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('family',choices=['pilot','grid','cycle']);p.add_argument('out',type=Path);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(generate(a.family),indent=2)+'\n')
