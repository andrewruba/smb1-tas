#!/usr/bin/env python3
"""Catalog E007 local runs and any completed selected-movie validation."""
import csv,hashlib,json,shutil
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
EXP=Path(__file__).resolve().parent
LOCAL=ROOT/'local/experiments/E007'
BATCHES=['contact-001','arrival-001','adapt-001','adapt-002','adapt-003','recovery-001']
WATCHES={'state':0x1d,'facing':0x33,'moving':0x45,'xpage':0x6d,'x':0x86,'xsub':0x400,'xspeed':0x57,'xforce':0x705,'y':0xce,'yhigh':0xb5,'yspeed':0x9f,'yforce':0x433,'ydummy':0x416,'collision':0x490,'side_timer':0x785,'engine':0xe,'camera_page':0x71a,'camera_x':0x71c}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_csv(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
 manifests=[];screen=[];unique=set();explicit=0
 for batch in BATCHES:
  path=LOCAL/batch;m=json.loads((path/'run.json').read_text())
  assert m['status']=='complete'
  rows=list(csv.DictReader((path/'results.csv').open()))
  counts=Counter(r['target_frame'] or 'missing' for r in rows[1:])
  manifests.append(dict(batch=batch,trials=len(rows)-1,source=m['source'],hashes_sha256=m['hashes_sha256'],wall_seconds=m['wall_seconds'],target_counts=dict(counts),results_sha256=sha(path/'results.csv'),observations_sha256=sha(path/'observations.csv')))
  explicit+=len(rows)-1;unique.update(m['candidate_sha256'].values())
  for r in rows:
   screen.append(dict(batch=batch,trial_id=r['trial_id'],target_frame=r['target_frame'],target_frames_earlier=r['target_frames_earlier'],x_page=r['x_page'],x_pixel=r['x_pixel'],x_subpixel=r['x_subpixel'],x_speed=r['x_speed'],area_pointer=r['area_pointer'],entrance_page=r['entrance_page'],ram_sha256=r['ram_sha256']))
 write_csv(EXP/'screening.csv',screen)
 contact=[]
 for r in csv.DictReader((LOCAL/'contact-001/observations.csv').open()):
  b=bytes.fromhex(r['ram_hex']);contact.append(dict(trial_id=r['trial_id'],frame=16163,**{k:b[a] for k,a in WATCHES.items()}))
 write_csv(EXP/'contact-states.csv',contact)
 selected=[('arrival-001','a16077-h32-b16135-n24','approach-hold24-tie.fm2',0),('recovery-001','s1-b16155-j16164-h2-a-o12','earlier-first-hop-one-late.fm2',-1)]
 (EXP/'candidates').mkdir(exist_ok=True)
 results=[]
 for batch,id,name,delta in selected:
  src=LOCAL/batch/'candidates'/f'{id}.fm2';shutil.copyfile(src,EXP/'candidates'/name)
  results.append(dict(attempt_id=id,recorded_at='2026-11-25',baseline_record='R000',candidate_path='candidates/'+name,search_commit=json.loads((LOCAL/batch/'run.json').read_text())['source']['commit'],parameters=batch,local_frames_saved='',next_section_frames_saved=delta,full_run_frames_saved='',finish_event='Raised-pipe next-room control-ready',verification='Headless observation only; full-run FCEUX replay pending',notes='Unchanged later movie input alignment; not a record claim.'))
 for result,label in zip(results,('tie','late')):
  path=EXP/f'validation-{label}.json'
  if path.exists():
   validation=json.loads(path.read_text())
   assert validation['status']=='complete' and validation['hashes']['movie']==sha(EXP/result['candidate_path'])
   result['verification']='Pinned FCEUX replay from original start through frame 19000'
   if validation['full_completion']:
    result['full_run_frames_saved']=17868-validation['published_convention_frame']
    result['notes']='Room 16354; water 16719; internal axe 17867; displayed finish 17868; ending 18757. Finish images byte-identical to calibrated baseline.'
   else:
    result['notes']='Room 16355 (1 late); no water target, axe or ending by 19000 with unchanged later inputs. Full-run saving unmeasured.'
 write_csv(EXP/'results.csv',results)
 keep={'baseline','a16075-h32-b16135-n25','a16076-h32-b16135-n25','a16077-h32-b16134-n24','a16077-h32-b16135-n24'}
 trace=[r for r in csv.DictReader((LOCAL/'contact-traces.csv').open()) if r['trial'] in keep and 16130<=int(r['frame'])<=16190]
 write_csv(EXP/'contact-traces.csv',trace)
 shutil.copyfile(LOCAL/'inspect-selection.lua',EXP/'inspect-selection.lua')
 result=dict(status='complete',explicit_trial_entries=explicit,distinct_candidate_movies=len(unique),baseline_rows=len(BATCHES),baseline_record='R000',shared_harness_changed=False,full_run_frames_saved=None,batches=manifests,script_sha256={p.name:sha(p) for p in EXP.iterdir() if p.suffix in ('.py','.lua')},candidate_sha256={p.name:sha(p) for p in (EXP/'candidates').glob('*.fm2')},note='Source working tree was dirty during parallel experiments; exact configs, shared-driver hashes and final experiment script hashes retained. Trace script reads RAM only; no game-state writes.')
 (EXP/'run-summary.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ('explicit_trial_entries','distinct_candidate_movies','baseline_rows')},indent=2))

if __name__=='__main__':main()
