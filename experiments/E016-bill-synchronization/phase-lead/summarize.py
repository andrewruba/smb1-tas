#!/usr/bin/env python3
"""Audit bounded phase-lead repairs and preserve compact evidence."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LOCAL=ROOT/'local/experiments/E016'
RUNS=['phase-ground-001','phase-tail-001','phase-second-001','phase-third-001','phase-fourth-001','phase-top-001','phase-final-001']
SELECTED={
 'first-floor-repaired':('phase-ground-001','ground-c0-lr12289-n1-l12291-j12320'),
 'second-floor-repaired':('phase-tail-001','tail-h6-s1'),
 'third-floor-a':('phase-second-001','second-j12342-h10-s3'),
 'third-floor-b':('phase-second-001','second-j12342-h11-s4'),
 'top-floor-repaired':('phase-fourth-001','fourth-a-h6-s2-early'),
 'accelerated-top-parent':('phase-top-001','top-h4-p12392-n1-R'),
 'phase-lead-complete':('phase-top-001','top-h4-p12388-n1-R')}
EXPECTED={'driver':'75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d','worker':'0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 screen=[];checks=[];records=[];hashes=set()
 for name in RUNS:
  run=LOCAL/name;obs=LOCAL/(name+'-observed');m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text())
  assert m['status']==o['status']=='complete' and (run/'complete.txt').read_text()==(obs/'complete.txt').read_text()=='ok\n'
  assert o['source_run_sha256']==sha(run/'run.json') and o['job_sha256']==sha(run/'job.lua')
  for f,h in o['outputs_sha256'].items():assert sha(obs/f)==h
  for k,h in EXPECTED.items():assert m['hashes_sha256'][k]==h
  results=read(run/'results.csv');summaries={r['trial_id']:r for r in read(obs/'summary.csv')}
  assert len(results)==len(m['config']['trials'])+1 and len(m['config']['trials'])<=1000
  base=results[0];noop=next(r for r in results if r['trial_id']=='noop')
  assert base['trial_id']=='baseline' and noop['ram_sha256']==base['ram_sha256'] and noop['target_frame']==base['target_frame']
  assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  hashes.update(m['candidate_sha256'].values())
  for r in results[1:]:
   s=summaries[r['trial_id']];screen.append(dict(batch=name,trial_id=r['trial_id'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],ready_frame=r['target_frame'],pole_engine4=s['pole_engine4'],pole_engine5=s['pole_engine5'],pole_clock4=s['pole_clock4'],pole_clock5=s['pole_clock5'],first_fireworks=s['first_fireworks'],finish_max_x=s['finish_max_x'],below_playfield_frame=s['below_playfield_frame'],ram_sha256=r['ram_sha256']))
  ids=[ident for batch,ident in SELECTED.values() if batch==name]
  frames={12288,12289,12317,12318,12319,12320,12340,12341,12342,12362,12364,12366,12384,12386,12388,12390,12392,12396,12400,12402,12416,12418,12420,12460,12468,12470,12472,12474,12476,12478,12484,12490,12500,13122,13400}
  checks.extend(dict(batch=name,**r) for r in read(obs/'checkpoints.csv') if r['trial_id'] in ids and int(r['frame']) in frames)
  records.append(dict(name=name,entries=len(m['config']['trials']),branch=m['config']['branch_frame'],horizon=m['config']['end_frame'],hashes=m['hashes_sha256'],source=m['source'],run_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),observer=o,controls='passed'))
 assert sum(r['entries'] for r in records)==966
 assert sha(ROOT/'scripts/try_inputs.py')==EXPECTED['driver'] and sha(ROOT/'scripts/try_inputs.lua')==EXPECTED['worker']
 selected={}
 for name,(batch,ident) in SELECTED.items():
  row=next(r for r in screen if r['batch']==batch and r['trial_id']==ident)
  assert sha(HERE/'candidates'/(name+'.fm2'))==row['movie_sha256'];selected[name]=dict(batch=batch,trial_id=ident,row=row)
 assert min(int(r['ready_frame']) for r in screen if r['ready_frame'])==13122
 probes={};physics=[]
 for name in ['phase-first-floor-probe-001','phase-third-floor-probe-001','phase-top-floor-probe-001','phase-complete-probe-001']:
  path=LOCAL/name;m=json.loads((path/'probe.json').read_text());assert sha(path/'trace.csv')==m['trace_sha256'];probes[name]=m
  frames=set(range(12317,12321))|set(range(12340,12344))|set(range(12361,12367))|set(range(12383,12403))|set(range(12468,12486))
  physics.extend(dict(probe=name,**r) for r in read(path/'trace.csv') if int(r['frame']) in frames)
 validation=LOCAL/'fceux-phase-lead-001/validation.json';v=json.loads(validation.read_text())
 assert v['status']=='complete' and v['world8_3_ready']==13122 and v['hashes']['movie']==selected['phase-lead-complete']['row']['movie_sha256']
 assert sha(validation.parent/'trace.csv')==v['trace_sha256']
 archive=HERE.parent/'verification/phase-validation.json';a=json.loads(archive.read_text());full=a['full_run']['measurement']
 assert full['status']=='complete' and full['full_completion'] and full['published_convention_frame']==17868
 assert full['events']['axe_handler']==17867 and full['underwater_ready_frame']==16719 and full['events']['late_ending']==18757
 assert full['hashes']['movie']==selected['phase-lead-complete']['row']['movie_sha256']
 assert sha(ROOT/a['full_run']['local_run']/'trace.csv')==full['trace_sha256']
 assert a['phase_comparison']['all_deltas_pixels']==0.5
 summary=dict(explicit_entries=966,distinct_movie_hashes=len(hashes),runs=records,selected=selected,probes=probes,best_ready_frame=13122,reference_ready_frame=13122,promoted=False,shared_harness_unchanged=True,root_fceux_validation=v,root_fceux_manifest_sha256=sha(validation),root_full_validation=full,root_validation_archive_sha256=sha(archive),verification_artifacts_sha256={q.name:sha(q) for q in archive.parent.glob('phase-*') if q.is_file()},note='Input-only repair retained the existing +0.5px lower Bill phase and completed8-3 on the reference boundary. No earlier boundary among966 explicit entries; all full13400 horizons. Root FCEUX independently confirms8-3 tie and full calibrated completion17868, also tied; the root visually confirmed the display endpoint.',scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')},observer_worker_sha256=sha(HERE/'observe.lua'))
 (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'physics-checkpoints.csv',physics)
 print('966 explicit entries;',len(hashes),'distinct movies; selected hashes, no-op RAM, observer controls, FCEUX readiness, shared harness passed')
if __name__=='__main__':main()
