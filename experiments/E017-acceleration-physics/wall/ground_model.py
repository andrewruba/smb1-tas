#!/usr/bin/env python3
"""Finite source arithmetic for one already-grounded, collision-free pipe segment."""
import argparse,csv,itertools,json,hashlib
from pathlib import Path
from last_ground import MASKS
from force_residues import generate as residues
from generate import compress,TARGET
ROOT=Path(__file__).resolve().parents[3]
FIELDS=['x256','speed','force','absolute','facing','moving','running_speed','running_timer','friction_hi','friction_lo','max_right']
def fromrow(r):
 s={k:int(r[k])for k in FIELDS if k!='x256'}
 s['x256']=(int(r['xpage'])*256+int(r['x']))*256+int(r['xsub'])
 if s['speed']>=128:s['speed']-=256
 assert tuple(int(r[k])for k in ['state','y','collision','engine'])==(0,64,255,8)
 return s
def step(old,pad):
 s=old.copy();s['running_timer']=max(0,s['running_timer']-1)
 raw=sum(1<<i for i,c in enumerate(pad)if c!='.');dirs=raw&3
 if raw&4 and dirs:dirs=0
 if dirs==s['moving']and(raw&64 or s['running_timer']):
  cap,friction=40,228
  if raw&64:s['running_timer']=10
 else:cap,friction=24,208 if s['running_speed']or s['absolute']>=33 else 152
 if s['facing']!=s['moving']:friction*=2
 s['max_right']=cap;s['friction_hi'],s['friction_lo']=divmod(friction,256)
 if s['absolute']>=28:s['running_speed']=s['absolute']
 elif raw&127:
  if raw&3==s['moving']:s['running_speed']=0
  elif s['absolute']<11:s['moving']=s['facing'];s['speed']=s['force']=0
 if dirs:s['facing']=dirs
 sign=1 if dirs&1 else -1 if dirs else -1 if s['speed']>0 else 1 if s['speed']<0 else 0
 if sign:
  change,s['force']=divmod(s['force']+sign*friction,256);s['speed']+=change
  s['speed']=min(cap,s['speed'])if sign>0 else max(-cap,s['speed'])
 s['absolute']=abs(s['speed']);s['x256']+=s['speed']*16
 if s['speed']:s['moving']=1 if s['speed']>0 else 2
 return s
def read(name):
 path=ROOT/'local/experiments/E017'/name/'checkpoints.csv'
 return path,list(csv.DictReader(path.open()))
def run(out):
 out.mkdir(exist_ok=False,parents=True);sources={};checked=0
 for part in [1,2]:
  p,rows=read(f'wall-last-ground-{part:03}-observed');sources[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
  by={}
  for r in rows:
   if r['trial_id'].startswith('last-')and 16178<=int(r['frame'])<=16183:by.setdefault(r['trial_id'],{})[int(r['frame'])]=r
  for tid,trace in by.items():
   state=fromrow(trace[16178]);codes=list(map(int,tid.split('-')[1:]))
   for f,pad in zip(range(16179,16184),[MASKS[c]for c in codes]+['..D.....']):
    state=step(state,pad);actual=fromrow(trace[f]);assert state==actual,(tid,f,state,actual);checked+=1
 p,rows=read('wall-force-residues-001-observed');sources[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
 seeds=[r for r in rows if r['trial_id'].startswith('residue-')and r['frame']=='16178'];assert len(seeds)==46
 config=residues();trials=[config['trials'][0],config['trials'][1]];edits={t['id']:t['edits']for t in config['trials']};screen=[];cases=0
 for r in seeds:
  seed=fromrow(r);ranked=[]
  for codes in itertools.product(range(6),repeat=4):
   s=seed
   for mask in [MASKS[c]for c in codes]+['..D.....']:s=step(s,mask)
   cases+=1;ranked.append((s['x256'],codes,s))
  ranked.sort(key=lambda t:(-t[0],t[1]));best=ranked[0];screen.append(dict(seed=r['trial_id'],best_x256=best[0],best_x=best[0]/256,best_codes='-'.join(map(str,best[1])),paths_above_near=sum(t[0]>623600 for t in ranked)))
  seen=set()
  for x,codes,state in ranked:
   if x<=int(2435.9375*256)or len(seen)>=16:break
   key=tuple(state[k]for k in FIELDS)
   if key in seen:continue
   seen.add(key);m={}
   for e in edits[r['trial_id']]:
    for f in range(e['frame'],e['frame']+e['length']):m[f]=e['buttons']
   m.update({16179+i:MASKS[c]for i,c in enumerate(codes)});trials.append(dict(id=r['trial_id']+'-model-'+'-'.join(map(str,codes)),edits=compress(m)))
 assert cases==59616
 with(out/'ranking.csv').open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(screen[0]),lineterminator='\n');w.writeheader();w.writerows(screen)
 report=dict(status='validated',compared_frames=checked,validation_sequences=1296,model_cases=cases,reachable_seeds=46,source_hashes_sha256=sources,best_x=max(r['best_x']for r in screen),generated_config_control_entries=2,selected_new_candidates=len(trials)-2,executed_emulator_entries=0,not_executed_reason='No predicted leader exceeded the existing near miss; generated config contains only the two controls and was not run.' if len(trials)==2 else 'This arithmetic model only generates configs; it does not execute emulator trials.',model_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),limitations='Only flat grounded movement; no collision, pipe, scrolling, enemy or future-room simulation.')
 (out/'model-report.json').write_text(json.dumps(report,indent=2)+'\n');(out/'config.json').write_text(json.dumps(dict(branch_frame=16070,end_frame=16420,target=TARGET,trials=trials),indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a=p.parse_args();run(a.out)
