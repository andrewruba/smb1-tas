#!/usr/bin/env python3
"""Define the finite E042 pipe phase/brake family; never run gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENTS={
 'k1':('experiments/E042-top-clip-force-phase/ledge2/candidates/k1-a6983.fm2','122c0f2dc0517a824022754923f1fd373c14ec9ed8f811a93c45e671a57b7b86'),
 'k2':('experiments/E042-top-clip-force-phase/ledge2/candidates/k2-a6983.fm2','f7beb0a28fad47d8d3f2625ca788fa08f39c65bd106bddca4c69dce2fb79d556')}
PINS={p:s for p,s in PARENTS.values()}
PINS['scripts/try_inputs.py']='75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
TARGET={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0}
ANCHOR='c5-b7153-lr7157-d7163'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def compress(masks):
 edits=[]
 for frame,buttons in sorted(masks.items()):
  if edits and edits[-1]['frame']+edits[-1]['length']==frame and edits[-1]['buttons']==buttons:edits[-1]['length']+=1
  else:edits.append(dict(frame=frame,length=1,buttons=buttons))
 return edits
def build():
 for path,digest in PINS.items():assert sha((ROOT/path).read_bytes())==digest,path
 spec=importlib.util.spec_from_file_location('e042_pipe_harness',ROOT/'scripts/try_inputs.py')
 h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 files,configs,movies,parents={ },[],[],[]
 for family,(path,digest) in PARENTS.items():
  raw,lines,indices,inputs=h.read_movie(ROOT/path)
  assert len(inputs)==17868 and not any(r[0] for r in inputs[7107:8000])
  pads={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(7110,7177)}
  assert all(pads[f][0]==('.' if f<7115 else 'R') and pads[f][1]=='.' for f in range(7110,7141))
  assert pads[7145]=='R.....BA'
  trials=[dict(id='noop',edits=[])]
  for coast in range(32):
   for brake in (7152,7153,7154):
    for lr in (7156,7157,7158):
     for down in (7161,7162,7163):
      masks={f:('.' if f<7110+coast else 'R')+pads[f][1:] for f in range(7110,7141)}
      masks.update({f:'......B.' for f in range(7146,7177)})
      for f in range(brake,lr):masks[f]='.L....B.'
      masks[lr]='RL....B.'
      for f in range(down,down+2):masks[f]='..D...B.'
      trials.append(dict(id=f'c{coast}-b{brake}-lr{lr}-d{down}',edits=compress(masks)))
  assert len(trials)==865
  config=dict(branch_frame=7109,end_frame=8000,target=TARGET,trials=trials)
  h.validate_config(config,inputs)
  cp=f'configs/{family}.json';files[cp]=encode(config)
  configs.append(dict(family=family,path=cp,sha256=sha(files[cp]),parent=path,explicit_entries=865))
  parents.append(dict(family=family,path=path,sha256=digest,exact_inherited_anchor=ANCHOR))
  hashes=[]
  for trial in trials:
   output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True)
   allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
   changed=[]
   for i,(before,new) in enumerate(zip(lines,after)):
    if i not in allowed:assert before==new
    else:
     a,b=before.split(b'|'),new.split(b'|');assert a[:2]==b[:2] and a[3:]==b[3:]
   for f in range(7110,7177):
    a=lines[indices[f-1]].split(b'|')[2];b=after[indices[f-1]].split(b'|')[2]
    if a!=b:changed.append(f)
    if f<=7140:assert a[1:]==b[1:]
    elif f<=7145:assert a==b
   if trial['id'] in ('noop',ANCHOR):assert output==raw
   digest_out=sha(output);hashes.append(digest_out)
   movies.append(dict(family=family,trial_id=trial['id'],sha256=digest_out,changed_frames=changed))
  assert len(set(hashes))==864 and hashes.count(digest)==2
 assert len({m['sha256'] for m in movies})==1728
 files['inputs.json']=encode(dict(schema_version=1,experiment='E042-pipe-brake',status='defined_not_run',
  branch_frame=7109,end_frame=8000,target=TARGET,families=2,explicit_entries=1730,unique_histories=1728,
  exact_anchor_duplicates=2,source_pins=PINS,generator_sha256=sha(Path(__file__).read_bytes()),
  parents=parents,configs=configs,movies=movies,
  preservation='Only Right7110–7140 and complete controller1 masks7146–7176 change. A7145, every other row, controller2, reset commands, headers and original-start prefix remain identical to the separate full parent.'))
 return files
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
 files=build()
 if a.write:
  assert all(not (HERE/n).exists() for n in files)
  for n,raw in files.items():
   q=HERE/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 else:
  for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
 print('E042 pipe:1730 exact entries/1728 distinct movies; both complete inherited anchors match. No gameplay.')
