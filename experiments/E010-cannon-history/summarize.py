#!/usr/bin/env python3
"""Catalog the completed E010 screens and read-only cannon probes."""
import csv,hashlib,json,shutil
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXP=Path(__file__).resolve().parent
LOCAL=ROOT/'local/experiments/E010'
BATCHES=['bill-001','level-001','earlier-001']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvwrite(p,rows):
 with p.open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
 batches=[];screen=[];unique=set();total=0
 for batch in BATCHES:
  p=LOCAL/batch;m=json.loads((p/'run.json').read_text());assert m['status']=='complete'
  rs=list(csv.DictReader((p/'results.csv').open()));total+=len(rs)-1
  unique.update(m['candidate_sha256'].values())
  batches.append(dict(batch=batch,explicit_entries=len(rs)-1,source=m['source'],hashes_sha256=m['hashes_sha256'],wall_seconds=m['wall_seconds'],target_counts=dict(Counter(r['target_frame']or'missing'for r in rs[1:])),results_sha256=sha(p/'results.csv'),observations_sha256=sha(p/'observations.csv')))
  for r in rs:
   screen.append(dict(batch=batch,trial_id=r['trial_id'],target_frame=r['target_frame'],target_frames_earlier=r['target_frames_earlier'],world=r['world_index'],level=r['level_index'],mode=r['mode'],task=r['mode_task'],x_page=r['x_page'],x_pixel=r['x_pixel'],x_subpixel=r['x_subpixel'],x_speed=r['x_speed'],camera_page=r['camera_page'],camera_x=r['camera_pixel'],area_pointer=r['area_pointer'],entrance_page=r['entrance_page'],ram_sha256=r['ram_sha256']))
 csvwrite(EXP/'screening.csv',screen)
 selected=[('bill-001','j12102-dp1-h20','early-bill-left.fm2'),('earlier-001','j11917-dp0-h19','hold19-tie.fm2')]
 (EXP/'candidates').mkdir(exist_ok=True)
 for batch,id,name in selected:shutil.copyfile(LOCAL/batch/'candidates'/f'{id}.fm2',EXP/'candidates'/name)
 probe_meta={};checkpoints=[];metrics=[]
 fields=['world','level','mode','task','engine','state','x_page','x','x_sub','x_speed','y','y_speed','camera_page','camera_x','interval','cannon_offset']
 fields += [n+str(i)for i in range(3)for n in('enemy_flag','enemy_id','enemy_state','enemy_page','enemy_x','enemy_y','enemy_dir')]
 fields += [n+str(i)for i in (2,3)for n in('cannon_page','cannon_x','cannon_y','cannon_timer')]
 fields += ['rng'+str(i)for i in range(4)]
 for name in ('baseline-probe-001','early-bill-probe-001'):
  p=LOCAL/name;meta=json.loads((p/'probe.json').read_text());assert meta['status']=='complete' and sha(p/'trace.csv')==meta['trace_sha256'];probe_meta[name]=meta
  rr={int(r['frame']):{k:int(v)for k,v in r.items()}for r in csv.DictReader((p/'trace.csv').open())}
  for frame in (12107,12108,12131,12175,12180,12181,12198,12199,12200,12218,12219,12223,12224,12225,12470,12471,12475,13122):
   if frame in rr:checkpoints.append(dict(probe=name,frame=frame,**{k:rr[frame][k]for k in fields}))
  load=next(f for f,r in rr.items()if r['cannon_page3']==11 and r['cannon_x3']==240 and r['cannon_y3']==192)
  spawn=next(f for f,r in rr.items()if r['enemy_flag0']==1 and r['enemy_id0']==51 and r['enemy_state0']==0 and (r['enemy_page0'],r['enemy_x0'],r['enemy_y0'])==(11,240,184))
  r=rr[spawn];n=rr[spawn+1];metrics.append(dict(probe=name,lower_cannon_load=load,timer_before_load=rr[load-1]['cannon_timer3'],timer_after_load=rr[load]['cannon_timer3'],slot0_lower_bill_initialization=spawn,mario_x_at_initialization=r['x_page']*256+r['x']+r['x_sub']/256,bill_direction_next_frame=n['enemy_dir0'],first_death_engine=next((f for f,q in rr.items()if q['engine']==11),''),note='Direction1=right;2=left. Initialization is diagnostic, not an arrival saving.'))
 csvwrite(EXP/'probe-checkpoints.csv',checkpoints);csvwrite(EXP/'cannon-metrics.csv',metrics)
 result=dict(status='complete',explicit_trial_entries=total,distinct_candidate_movies=len(unique),baseline_rows=3,baseline_record='R000',shared_harness_changed=False,batches=batches,probes=probe_meta,script_sha256={p.name:sha(p)for p in EXP.iterdir()if p.suffix in('.py','.lua')},candidate_sha256={p.name:sha(p)for p in(EXP/'candidates').glob('*.fm2')},note='Headless screening and read-only probes; exact configuration hashes retained; parallel work made source tree dirty. Full-run evidence recorded separately.')
 (EXP/'run-summary.json').write_text(json.dumps(result,indent=2)+'\n')
 results=[dict(attempt_id='j12102-dp1-h20',recorded_at='2026-11-25',baseline_record='R000',candidate_path='candidates/early-bill-left.fm2',search_commit=batches[0]['source']['commit'],parameters='Move A pulse 12102..12114 to 12103..12122; original steering retained',local_frames_saved='',next_section_frames_saved='',full_run_frames_saved='',finish_event='Slot0 lower-cannon Bill initialization / 8-3 readiness',verification='Headless grid and independent read-only replay',notes='Initialization 25 earlier (12199 vs 12224); Bill points left; candidate death engine 12219; no 8-3 target by 13250. No saved-run-time claim.'),dict(attempt_id='j11917-dp0-h19',recorded_at='2026-11-25',baseline_record='R000',candidate_path='candidates/hold19-tie.fm2',search_commit=batches[2]['source']['commit'],parameters='Add A at 11935; all other movie bytes unchanged',local_frames_saved='',next_section_frames_saved=0,full_run_frames_saved='',finish_event='8-3 control-ready',verification='Headless observation; FCEUX verification pending',notes='8-3 ready 13122; final 2 KiB RAM matches baseline at 13250.')]
 if (EXP/'validation.json').exists():
  validation=json.loads((EXP/'validation.json').read_text())
  assert validation['status']=='complete' and validation['full_completion']
  assert validation['hashes']['movie']==sha(EXP/'candidates/hold19-tie.fm2')
  results[1]['full_run_frames_saved']=17868-validation['published_convention_frame']
  results[1]['verification']='Full pinned FCEUX replay; finish images byte-identical to calibrated baseline'
  results[1]['notes']='8-3 ready 13122; internal axe 17867; displayed finish 17868; ending 18757. Full-run tie.'
 csvwrite(EXP/'results.csv',results)
 print(json.dumps({k:result[k]for k in('explicit_trial_entries','distinct_candidate_movies','baseline_rows')},indent=2))

if __name__=='__main__':main()
