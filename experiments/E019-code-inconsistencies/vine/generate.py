#!/usr/bin/env python3
"""Finite E019 vine family definitions; no emulator launches."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['observe','approach','step','attach','corner','roof','touch','switch','highswitch']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if a.family=='observe':c={'branch_frame':6980,'end_frame':7140,'trials':[{'id':'noop','edits':[]}]}
if a.family=='approach':
 trials=[{'id':'noop','edits':[]}]
 def packed(m):
  result=[];start=min(m);last=m[start]
  for frame in range(start+1,max(m)+2):
   value=m.get(frame)
   if value!=last:result.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
  return result
 for brake in [20,28,36,44,52]:
  for jump in range(7072,7145,4):
   for hold in [8,24]:
    for direction in ['L','R']:
     masks={f:('.L......' if f<7040+brake else '........') for f in range(7040,7191)}
     for f in range(jump,jump+hold):masks[f]=('.L.....A' if direction=='L' else 'R......A')
     trials.append({'id':f'approach-b{brake}-j{jump}-h{hold}-{direction}','edits':packed(masks)})
 c={'branch_frame':7039,'end_frame':7190,'trials':trials}
if a.family=='step':
 trials=[{'id':'noop','edits':[]}]
 for delay in range(0,37,3):
  for duration in [4,8,12,16]:
   for hold in [24,40]:
    masks={f:'........' for f in range(7191,7301)}
    for f in masks:
     left=7200+delay<=f<7200+delay+duration;jump=7200<=f<7200+hold
     masks[f]=('.L' if left else '..')+'.....'+('A' if jump else '.')
    edits=[];start=7191;last=masks[start]
    for frame in range(start+1,7302):
     value=masks.get(frame)
     if value!=last:edits.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
    trials.append({'id':f'step-d{delay}-l{duration}-h{hold}','edits':edits})
 c={'branch_frame':7190,'end_frame':7300,'trials':trials}
if a.family=='attach':
 trials=[{'id':'noop','edits':[]}]
 for facing in ['L','RL']:
  for duration in range(8,41,4):
   for hold in [8,24,40]:
    masks={f:'........' for f in range(7301,7461)}
    masks[7309]=('.L......' if facing=='L' else 'RL......')
    for f in range(7310,7461):
     left=f<7310+duration;jump=f<7310+hold
     masks[f]=('.L' if left else '..')+'.....'+('A' if jump else '.')
    edits=[];start=7301;last=masks[start]
    for frame in range(start+1,7462):
     value=masks.get(frame)
     if value!=last:edits.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
    trials.append({'id':f'attach-{facing}-l{duration}-h{hold}','edits':edits})
 c={'branch_frame':7300,'end_frame':7460,'trials':trials}
if a.family=='corner':
 trials=[{'id':'noop','edits':[]}]
 for facing in ['L','RL']:
  for jump in range(7305,7325):
   for duration in [8,16,24,40]:
    for hold in [24,40]:
     masks={f:'........' for f in range(7301,7461)}
     for f in masks:
      left=f<jump+duration;ab=jump<=f<jump+hold
      masks[f]=('.L' if left else '..')+'.....'+('A' if ab else '.')
     masks[jump-1]='.L......' if facing=='L' else 'RL......'
     edits=[];start=7301;last=masks[start]
     for frame in range(start+1,7462):
      value=masks.get(frame)
      if value!=last:edits.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
     trials.append({'id':f'corner-{facing}-j{jump}-l{duration}-h{hold}','edits':edits})
 c={'branch_frame':7300,'end_frame':7460,'trials':trials}
if a.family=='roof':
 trials=[{'id':'noop','edits':[]}]
 for jump in range(7305,7321):
  for delay in [8,16,24,32]:
   for hold in [24,40]:
    masks={f:'........' for f in range(7301,7461)}
    for f in masks:
     direction='R.' if f<jump+delay else '.L' if f<jump+delay+20 else '..'
     masks[f]=direction+'.....'+('A' if jump<=f<jump+hold else '.')
    edits=[];start=7301;last=masks[start]
    for frame in range(start+1,7462):
     value=masks.get(frame)
     if value!=last:edits.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
    trials.append({'id':f'roof-j{jump}-d{delay}-h{hold}','edits':edits})
 c={'branch_frame':7300,'end_frame':7460,'trials':trials}
if a.family=='touch':
 trials=[{'id':'noop','edits':[]},{'id':'touch-left','edits':[{'frame':7461,'length':100,'buttons':'.L......'}]}]
 for pulse in range(7470,7502):
  for jump in [False,True]:
   masks={f:'.L......' for f in range(7461,7561)}
   masks[pulse]='RL......'
   if jump:
    for f in range(pulse+1,pulse+9):masks[f]='.L.....A'
   edits=[];start=7461;last=masks[start]
   for frame in range(start+1,7562):
    value=masks.get(frame)
    if value!=last:edits.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
   trials.append({'id':f'touch-p{pulse}-j{int(jump)}','edits':edits})
 c={'branch_frame':7460,'end_frame':7560,'trials':trials}
if a.family=='switch':
 trials=[{'id':'noop','edits':[]}]
 for bits in range(64):
  buttons=''.join(c if bits&(1<<i) else '.' for i,c in enumerate('RLDU'))+'..'+('B' if bits&16 else '.')+('A' if bits&32 else '.')
  for hold in [1,2,8,32]:
   trials.append({'id':f'switch-m{bits:02d}-h{hold}','edits':[
    {'frame':7500,'length':1,'buttons':'........'},
    {'frame':7501,'length':1,'buttons':'.L......'},
    {'frame':7502,'length':1,'buttons':'........'},
    {'frame':7503,'length':hold,'buttons':buttons},
    {'frame':7503+hold,'length':7701-7503-hold,'buttons':'........'}]})
 c={'branch_frame':7499,'end_frame':7700,'trials':trials}
if a.family=='highswitch':
 trials=[{'id':'noop','edits':[]}]
 for pulse in range(7515,7526):
  for mask in ['...U....','..D.....','RL.U....','RLDU....']:
   trials.append({'id':f'highswitch-p{pulse}-{mask.replace(".","n")}','edits':[
    {'frame':7500,'length':1,'buttons':'........'},
    {'frame':7501,'length':1,'buttons':'.L......'},
    {'frame':7502,'length':1,'buttons':'........'},
    {'frame':7503,'length':pulse-7503,'buttons':'...U....'},
    {'frame':pulse,'length':1,'buttons':mask},
    {'frame':pulse+1,'length':7900-pulse,'buttons':'........'}]})
 c={'branch_frame':7499,'end_frame':7900,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(c,indent=2)+'\n');print(len(c['trials']))
