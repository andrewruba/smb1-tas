#!/usr/bin/env python3
"""Validate and catalog the E016 real-shot synchronization arm."""
import collections,csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E016'
RUNS=['sync-ledge-001','sync-contact-001','sync-wall-001','sync-direct-001','sync-park-001','sync-launch-001']
SELECTED={RUNS[0]:['ledge-s12230-b10-w8','ledge-s12230-b12-w8','ledge-s12230-b10-w20'],RUNS[1]:['contact-s2-j12293-h32'],RUNS[2]:['wall-h1'],RUNS[3]:['direct-f1-j12376-h8','direct-f1-j12366-h16'],RUNS[4]:['park-fast-direct-lr1-b28','park-low-speed-top-lr0-b28'],RUNS[5]:['launch-parked-fast-s12449-r34-b2','launch-parked-fast-s12451-r34-b2','launch-parked-low-s12449-r34-b2']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open()as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 runs=[];screen=[];checks=[];events=[];hashes=set();targets=[]
 for name in RUNS:
  p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete';rr=read(p/'results.csv');assert len(rr)==len(m['config']['trials'])+1
  n=next(r for r in rr if r['trial_id']=='noop');assert n['ram_sha256']==rr[0]['ram_sha256'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  assert m['candidate_sha256']['r000.fm2']=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
  if name==RUNS[-1]:assert next(r for r in rr if r['trial_id']=='r000')['target_frame']=='13122'
  o=LOCAL/(name+'-observed');om=json.loads((o/'observation.json').read_text());assert om['status']=='complete'and om['source_run_sha256']==sha(p/'run.json')
  for file,digest in om['outputs_sha256'].items():assert sha(o/file)==digest
  summaries=read(o/'summary.csv');ss={r['trial_id']:r for r in summaries}
  for r in rr[1:]:
   s=ss[r['trial_id']];target=int(r['target_frame'])if r['target_frame']else None;death=int(s['death_frame'])if s['death_frame']else None
   screen.append(dict(batch=name,trial_id=r['trial_id'],horizon=m['config']['end_frame'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],target_frame=r['target_frame'],frames_later_than_r000=target-13122 if target else'',ram_sha256=r['ram_sha256'],death_before_target=int(death<target)if death and target else'0'if target else'',**{k:s.get(k,'')for k in ['end_x','end_y','end_y_high','end_speed','end_engine','first_lower_spawn','first_lower_right','first_lower_left','paratroopa_first_frame','paratroopa_first_slot','death_frame','below_playfield_frame','lose_life_frame','pole_engine4','pole_engine5','pole_clock4','pole_clock5','finish_max_x','first_fireworks']}))
   if target and r['trial_id']not in['r000','noop']:targets.append(dict(batch=name,trial_id=r['trial_id'],target_frame=target,pole_engine4=s.get('pole_engine4',''),pole_engine5=s.get('pole_engine5',''),pole_clock5=s.get('pole_clock5',''),fireworks=s.get('first_fireworks',''),movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2']))
  chosen=['baseline','noop','r000']+SELECTED.get(name,[])
  checks.extend(dict(batch=name,**r)for r in read(o/'checkpoints.csv')if r['trial_id']in chosen)
  events.extend(dict(batch=name,**r)for r in read(o/'events.csv')if r['trial_id']in chosen)
  hashes.update(m['candidate_sha256'].values());runs.append(dict(name=name,entries=len(m['config']['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observer=om,restoration='passed'))
 p=LOCAL/'sync-finish-probe-001';probe=json.loads((p/'probe.json').read_text());assert probe['status']=='complete'and probe['trace_sha256']==sha(p/'trace.csv')
 trace=read(p/'trace.csv');by={int(r['frame']):r for r in trace};assert by[12290]['enemy_id1']=='51'and by[12290]['enemy_dir1']=='1';assert by[12537]['enemy_state1']=='32';assert by[12541]['engine']=='5';assert ''.join(by[12541][k]for k in['timer_hundreds','timer_tens','timer_units'])=='335';assert by[12542]['fireworks']=='255';assert by[13185]['level']=='2'and by[13185]['engine']=='8';assert not any(r['engine']=='11'for r in trace if int(r['frame'])<=13185)
 timing=[];last={}
 for r in trace:
  if int(r['frame'])in[12229,12269,12275,12289,12290,12327,12344,12361,12393,12444,12449,12481,12482,12483,12537,12541,12542,13185,13285]or any(r[k]!=last.get(k)for k in['engine','star_flag_task','fireworks','level']):timing.append(r)
  last=r
 total=dict(explicit_entries=sum(r['entries']for r in runs),distinct_movies=len(hashes),runs=runs,targets=targets,native_full_start_probe=probe,scripts_sha256={p.name:sha(p)for p in HERE.glob('*')if p.is_file()and p.suffix in['.py','.lua']},candidates_sha256={p.name:sha(p)for p in(HERE/'candidates').glob('*.fm2')},best=dict(movie='candidates/synchronized-no-fireworks.fm2',sha256=sha(HERE/'candidates/synchronized-no-fireworks.fm2'),correct83_frame=13185,frames_later_than_r000=63,frames_earlier_than_e015_diagnostic=147,lower_bill_right=12290,bill_stomp=12537,pole_engine5=12541,clock_at_pole=335,fireworks_counter=255,classification='Actual delayed shot plus Bullet Bill flagpole glitch, castle-walk skip and no fireworks; no death before8-3 readiness',inherited_suffix_first_death=13285),waiting=dict(same_prefix_direct_base_arrival=12452,first_column_top=12361,taller_column_top=12393,ledge_left_frames=12,ledge_neutral_frames=8,post_taller_top_lr_frames=1,post_taller_top_left_reposition_frames=28,post_taller_top_neutral_frames=26,final_ground_run_frames=32,final_left_brake_frames=2,pole_entry_minus_direct_base_arrival=89,note='Different endpoints: the direct control reaches the base without flag entry. This is intentionally timed diagnostic synchronization, not natural-pace synchronization or an R000 gain.'),note='2192 explicit input entries, including configured controls. Observers and full-start native probes do not add trials. Shared harness unchanged. Parent owns independent FCEUX verification. The inherited8-3 suffix later dies; no full-run finish or record promotion claimed.')
 verification=HERE.parent/'verification/validation.json'
 evidence=json.loads(verification.read_text())
 independent=next(r for r in evidence['runs']if r['validation']['hashes']['movie']==total['best']['sha256'])
 assert independent['validation']['status']=='complete'and independent['measured']['world8_3_ready']==13185
 assert independent['measured']['first_engine4']is None and independent['measured']['first_engine5']==12541
 assert independent['measured']['pole_clock']==335 and independent['measured']['fireworks']==255 and independent['measured']['bill1_defeat']==12537
 assert independent['validation']['trace_sha256']==sha(ROOT/independent['local_run']/'trace.csv')
 total['independent_fceux']={'evidence':'../verification/validation.json','evidence_sha256':sha(verification),**independent}
 total['note']='2192 explicit input entries, including configured controls. Observers and full-start native probes do not add trials. Shared harness unchanged. Independent FCEUX confirms the section. The inherited 8-3 suffix later dies; no full-run finish or record promotion claimed.'
 assert total['explicit_entries']==2192
 (HERE/'run-summary.json').write_text(json.dumps(total,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'selected-events.csv',events);write(HERE/'timing.csv',timing)
 print(total['explicit_entries'],'entries;',len(hashes),'distinct movies;',len(targets),'noncontrol readiness successes')
if __name__=='__main__':main()
