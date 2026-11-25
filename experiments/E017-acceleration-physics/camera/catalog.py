#!/usr/bin/env python3
"""Reproduce E017 camera configs and retain compact input/physics evidence."""
import csv,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LOCAL=ROOT/'local/experiments/E017'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name):
 spec=importlib.util.spec_from_file_location('camera_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def write(p,rows):
 with p.open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
 configs={}
 for name in ['top','fast']:configs[f'camera-{name}-001']=load('generate').generate();configs[f'camera-continue-{name}-001']=load('continue').generate(name);configs[f'camera-pipe-{name}-001']=load('pipe').generate()
 for part in range(4):configs[f'camera-coast-00{part+1}']=load('coast').generate(part);configs[f'camera-low-00{part+1}']=load('low_jump').generate(part)
 configs['camera-warp-001']=load('warp').generate();configs['camera-jump-001']=load('jump').generate()
 if (HERE/'final_warp.py').exists():configs['camera-final-warp-001']=load('final_warp').generate()
 records=[];screen=[];checks=[];movies=set();force_phases={};found={}
 targets={'world':'3','level':'1','mode':'1','task':'3','engine':'8','pointer':'47','entrance':'0'}
 retained={sha(p):str(p.relative_to(HERE))for p in HERE.glob('candidates/*.fm2')}
 for name,expected in sorted(configs.items()):
  run=LOCAL/name;m=json.loads((run/'run.json').read_text());assert m['status']=='complete' and m['config']==expected,name
  assert (run/'complete.txt').read_text()=='ok\n'
  results=list(csv.DictReader((run/'results.csv').open()));assert len(results)==len(expected['trials'])+1
  base=results[0];assert base['trial_id']=='baseline'
  for result,trial in zip(results[1:],expected['trials']):
   assert result['trial_id']==trial['id']
   if not trial['edits']:assert result['ram_sha256']==base['ram_sha256'] and m['candidate_sha256'][trial['id']+'.fm2']==m['hashes_sha256']['movie']
  movies.update(m['candidate_sha256'].values())
  selected={t for t,h in m['candidate_sha256'].items()if h in retained}
  obsdir=LOCAL/(name+'-observed');obs=None;metrics={}
  if obsdir.exists():
   obs=json.loads((obsdir/'observation.json').read_text());assert obs['status']=='complete' and obs['source_run_sha256']==sha(run/'run.json')
   for f,h in obs['outputs_sha256'].items():assert sha(obsdir/f)==h
   first40={r['trial_id']:r['first40']for r in csv.DictReader((obsdir/'summary.csv').open())}
   for r in csv.DictReader((obsdir/'checkpoints.csv').open()):
    t=r['trial_id'];f=int(r['frame']);v=metrics.setdefault(t,dict(first40=first40[t],warp_ready='',pipe_entry='',pipe_x='',pipe_camera='',pipe_scroll='',pipe_pointer='',x6843='',y6843='',offset6843=''))
    if r['engine']=='3' and not v['pipe_entry']:
     v.update(pipe_entry=f,pipe_x=int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256,pipe_camera=int(r['camera_page'])*256+int(r['camera_x']),pipe_scroll=r['scroll'],pipe_pointer=r['pointer'])
    if not v['warp_ready'] and all(r[k]==value for k,value in targets.items()) and int(r['xpage'])<2:v['warp_ready']=f
    if f==6843:
     x=int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256;v.update(x6843=x,y6843=r['y'],offset6843=x-int(r['camera_page'])*256-int(r['camera_x']))
    if name.startswith('camera-coast-') and f==7141 and t.startswith('c'):
     c=int(t.split('-')[0][1:]);state={k:r[k]for k in ['xpage','x','xsub','y','camera_page','camera_x','speed','force']}
     if c in force_phases:assert force_phases[c]==state
     force_phases[c]=state
    if (t+'.fm2' in selected or t=='baseline') and (f in {6843,7105,7109,7110,7111,7141,7153,7157,7162,7163,7164,7165,7166,7212,7239,7240,7241,7714,7715,7933} or 6814<=f<=6835):checks.append(dict(batch=name,**r))
  for r in results[1:]:
   t=r['trial_id'];h=m['candidate_sha256'][t+'.fm2'];row=dict(batch=name,trial_id=t,movie_sha256=h,target_frame=r['target_frame'])
   for key in ['first40','warp_ready','pipe_entry','pipe_x','pipe_camera','pipe_scroll','pipe_pointer','x6843','y6843','offset6843']:row[key]=metrics.get(t,{}).get(key,'')
   screen.append(row)
   if h in retained:found.setdefault(retained[h],[]).append(dict(batch=name,trial_id=t,row=row))
  records.append(dict(name=name,entries=len(expected['trials']),source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),config_reproduction='exact',no_op_control='passed',observer=obs))
 assert len(screen)<=8000
 assert len(force_phases)==32 and {int(r['force'])for r in force_phases.values()}==set(range(0,256,8))
 assert len({tuple((k,v)for k,v in r.items()if k!='force')for r in force_phases.values()})==1
 write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'force-phases.csv',[dict(coast_frames=c,**r)for c,r in sorted(force_phases.items())])
 shared={f:sha(ROOT/'scripts'/f)for f in ['try_inputs.py','try_inputs.lua']};assert shared=={'try_inputs.py':'75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d','try_inputs.lua':'0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
 probes=[]
 for f in sorted(LOCAL.glob('camera-*-probe-*/probe.json')):
  data=json.loads(f.read_text());assert sha(f.parent/'trace.csv')==data['trace_sha256'];probes.append(dict(local_run=str(f.parent.relative_to(ROOT)),manifest=data))
 fceux=None
 fp=LOCAL/'fceux-camera-full-001'
 if (fp/'measurement.json').exists():
  measurement=json.loads((fp/'measurement.json').read_text());assert measurement['status']=='complete' and measurement['full_completion'] and measurement['published_convention_frame']==17868
  assert measurement['hashes']['movie']==sha(HERE/'candidates/coast-nine-frame-local.fm2') and sha(fp/'trace.csv')==measurement['trace_sha256']
  rows=[{k:int(v)for k,v in r.items()}for r in csv.DictReader((fp/'trace.csv').open())]
  predicates={'warp_area_ready':{'world':3,'level':1,'mode':1,'task':3,'engine':8,'area_type':1,'area_pointer':47,'entrance_page':0},'world8_1_ready':{'world':7,'level':0,'mode':1,'task':3,'engine':8,'area_type':1,'area_pointer':48,'entrance_page':0}}
  events={name:next(r['frame']for r in rows if all(r[k]==v for k,v in pred.items()))for name,pred in predicates.items()};assert events=={'warp_area_ready':7238,'world8_1_ready':7933}
  write(HERE/'fceux-checkpoints.csv',[r for r in rows if r['frame']in set(range(6814,6834))|{6843,7105,7141,7153,7157,7162,7163,7164,7211,7237,7238,7239,7932,7933,16719,17867,17868,18757}])
  verification=HERE.parent/'verification'
  archive=json.loads((verification/'camera-validation.json').read_text())
  assert archive['full_run']['measurement']==measurement
  assert archive['full_run']['visual_check']
  archive_files={str(p.relative_to(ROOT)):sha(p)for p in [verification/'camera-validation.json',verification/'camera-checkpoints.csv',verification/'camera_archive.py']}
  fceux=dict(local_run=str(fp.relative_to(ROOT)),measurement_sha256=sha(fp/'measurement.json'),measurement=measurement,observed_events=events,verification_files_sha256=archive_files,visual_check=archive['full_run']['visual_check'],note='Root original-start pinned FCEUX full replay; measured local improvement and calibrated full-run tie.')
 report=dict(root_independent_fceux=fceux,explicit_entries=len(screen),distinct_movie_hashes=len(movies),harness_runs=len(records),runs=records,selected=found,retained_movie_sha256={path:h for h,path in retained.items()},probes=probes,shared_harness_sha256=shared,scripts_sha256={p.name:sha(p)for p in HERE.glob('*.py')},observer_worker_sha256=sha(HERE/'observe.lua'),note='Configured controls and repeated horizons counted; read-only observers/probes excluded. Position-invariant force preparation confirmed. Canonical nine-frame movie independently completes in pinned FCEUX at the calibrated baseline endpoint; retimed suffix is section-validated only.')
 (HERE/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k]for k in ['explicit_entries','distinct_movie_hashes','harness_runs']}))
if __name__=='__main__':main()
