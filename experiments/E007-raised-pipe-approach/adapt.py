#!/usr/bin/env python3
"""E007 bounded continuation grid for distinct earlier-hop contact states."""
import argparse,itertools,json
from pathlib import Path
from generate import ROOT,TARGET,pads,approach,compress

SEEDS=[(16077,32,16135,25),(16075,32,16135,25),
       (16076,32,16135,25),(16077,32,16134,24)]

def generate(late=False):
 p=pads(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
 trials=[]
 for seed, (j1,h1,j2,h2) in enumerate(SEEDS):
  if late and seed==0:continue
  bounds=((16155,16156,16157,16158),(16164,16165),(2,),('a','ra'),range(12,17)) if late else ((0,16155,16156,16157,16158),range(16162,16166),(1,2),('a','ra','lra'),range(7,12))
  for brake,jump,hold,kind,offset in itertools.product(*bounds):
   masks=approach(p,j1,h1,j2,h2)
   # Move or remove the original brake, preserving A from the approach.
   masks[16157]='.'+masks[16157][1:]
   masks[16157]=masks[16157][0]+'.'+masks[16157][2:]
   if brake:masks[brake]=masks[brake][0]+'L'+masks[brake][2:]
   for f in range(16162,16201):masks[f]='........'
   for f in range(jump,jump+hold):masks[f]={'a':'.......A','ra':'R......A','lra':'RL.....A'}[kind]
   lr=jump+offset
   for f in range(jump+hold,lr):masks[f]='R.......'
   for f in range(lr,lr+7):masks[f]='RL......'
   masks[lr+9]='..D.....'
   trials.append(dict(id=f's{seed}-b{brake}-j{jump}-h{hold}-{kind}-o{offset}',edits=compress(masks)))
 return trials

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--late',action='store_true')
 args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=False)
 trials=generate(args.late)
 for i in range(0,len(trials),800):
  config=dict(branch_frame=16070,end_frame=16400,target=TARGET,trials=[dict(id='noop',edits=[])]+trials[i:i+800])
  (args.out/f'batch-{i//800+1:02d}.json').write_text(json.dumps(config,indent=2)+'\n')
 print(len(trials),'combinations plus',len(range(0,len(trials),800)),'no-op controls')
