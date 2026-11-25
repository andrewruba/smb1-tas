#!/usr/bin/env python3
"""Verify and preserve E017 wall evidence without executing emulator trials."""
import csv,hashlib,importlib,json,shutil
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).parent;LOCAL=ROOT/'local/experiments/E017'
GENERATORS=[('contact-001','generate',()),('top-001','run_top',()),('exit-hop-001','exit_hop',(True,)),('exit-hop-002','exit_hop',()),('exit-ground-001','exit_ground',(0,)),('exit-ground-002','exit_ground',(1,)),('late-restore-001','late_restore',()),('last-ground-001','last_ground',(0,)),('last-ground-002','last_ground',(1,)),('facing-approach-001','facing_approach',()),('force-residues-001','force_residues',())]
PINS={'rom':'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de','movie':'66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b','runner':'efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71','driver':'75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d','worker':'0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
SELECT={'contact-001':['baseline','contact-a2-b1-c1-h2','force-r16146'],'top-001':['baseline','top-f0-c0-s16180-d16183','top-f0-c0-s16180-d16184'],'exit-hop-002':['baseline','hop-j3587-h1-R-e3599'],'exit-ground-001':['baseline','ground-5-5-5'],'late-restore-001':['baseline','restore-s16162-long0-run16180'],'facing-approach-001':['baseline'],'force-residues-001':['baseline','residue-o1-n15']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.open()))
def write_csv(p,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256

def main():
 runs=[];screen=[];selected=[];unique=set();provenance={}
 assert sha(ROOT/'scripts/try_inputs.py')==PINS['driver'];assert sha(ROOT/'scripts/try_inputs.lua')==PINS['worker']
 for suffix,module,args in GENERATORS:
  name='wall-'+suffix;run=LOCAL/name;meta=json.loads((run/'run.json').read_text());config=importlib.import_module(module).generate(*args)
  assert meta['status']=='complete'and config==meta['config'],name
  for key,value in PINS.items():assert meta['hashes_sha256'][key]==value,(name,key)
  rows=read(run/'results.csv');assert len(rows)==len(config['trials'])+1 and rows[0]['trial_id']=='baseline'
  obsdir=LOCAL/(name+'-observed'+('-002'if suffix=='exit-hop-001'else''));obs=json.loads((obsdir/'observation.json').read_text())
  assert obs['source_run_sha256']==sha(run/'run.json')and obs['job_sha256']==sha(run/'job.lua')
  worker='observe.lua'if suffix.startswith('exit-')else'observe-raised.lua';driver=worker.replace('.lua','.py')
  assert obs['worker_sha256']==sha(HERE/worker)and obs['driver_sha256']==sha(HERE/driver)
  for filename,digest in obs['outputs_sha256'].items():assert sha(obsdir/filename)==digest
  summaries={r['trial_id']:r for r in read(obsdir/'summary.csv')};check=read(obsdir/'checkpoints.csv');checkmap={}
  for r in check:
   checkmap.setdefault(r['trial_id'],{})[int(r['frame'])]=r
   if r['trial_id']in SELECT.get(suffix,[]):selected.append(dict(run=name,**r))
  counts=Counter();moviehash={Path(k).stem:v for k,v in meta['candidate_sha256'].items()};unique.update(moviehash.values())
  for row,t in zip(rows[1:],config['trials']):
   tid=t['id'];assert row['trial_id']==tid
   if not t['edits']:assert row['ram_sha256']==rows[0]['ram_sha256']
   counts[row['target_frame']or'none']+=1
   s=dict(run=name,trial_id=tid,movie_sha256=moviehash[tid],target_frame=row['target_frame'],valid_target_predicate=suffix!='exit-hop-001',**{k:v for k,v in summaries[tid].items()if k!='trial_id'})
   for f in [16164,16178,16183,3635]:
    r=checkmap.get(tid,{}).get(f)
    for field in ['x','speed','force','facing','moving','state','y','engine','camera']:
     s[field+str(f)]=''if r is None else x(r)if field=='x'else int(r['camera_page'])*256+int(r['camera_x'])if field=='camera'else r[field]
   screen.append(s);provenance.setdefault(moviehash[tid],[]).append(dict(run=name,trial_id=tid))
  runs.append(dict(name=name,entries=len(config['trials']),branch=config['branch_frame'],horizon=config['end_frame'],generator=module+'.py',generator_args=args,config_reproduction='exact',source=meta['source'],hashes=meta['hashes_sha256'],manifest_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),no_op_ram_control='passed',target_distribution=dict(counts),valid_target_predicate=suffix!='exit-hop-001',observer_path=str(obsdir.relative_to(ROOT)),observer=obs,observer_script=driver))
 evidence=HERE/'evidence';evidence.mkdir(exist_ok=True)
 write_csv(HERE/'screening.csv',screen);write_csv(evidence/'selected-checkpoints.csv',selected)
 probe=LOCAL/'wall-ground-lead-probe-001';pm=json.loads((probe/'inspection.json').read_text());assert sha(probe/'trace.csv')==pm['hashes']['trace']
 shutil.copyfile(probe/'trace.csv',evidence/'ground-recovery-lead-trace.csv')
 model=LOCAL/'wall-model-accounting-001';mm=json.loads((model/'model-report.json').read_text());assert mm['model_sha256']==sha(HERE/'ground_model.py')
 for filename in ['ranking.csv','model-report.json']:shutil.copyfile(model/filename,evidence/filename)
 failed=LOCAL/'wall-exit-hop-001-observed'
 failure=dict(path=str(failed.relative_to(ROOT)),stage='observer launch before observations',reason='Lua token spacing syntax error; corrected worker reran same finished job in -observed-002.',log_sha256=sha(failed/'runner.log'))
 shutil.copyfile(failed/'runner.log',evidence/'initial-observer-failure.log')
 retained={str(p.relative_to(HERE)):dict(sha256=sha(p),provenance=provenance.get(sha(p),[]))for p in sorted((HERE/'candidates').glob('*.fm2'))}
 assert all(p['provenance']for p in retained.values())
 total=sum(r['entries']for r in runs);assert total==5393 and total<=8000
 report=dict(explicit_entries=total,distinct_movie_hashes=len(unique),harness_runs=len(runs),model_cases=mm['model_cases'],adaptive_state_expansions=0,runs=runs,model=mm,retained_movies=retained,probe=dict(path=str(probe.relative_to(ROOT)),manifest=pm),diagnostic_failures=[failure],shared_harness_sha256={n:sha(ROOT/'scripts'/n)for n in ['try_inputs.py','try_inputs.lua']},scripts_sha256={p.name:sha(p)for p in sorted(HERE.glob('*.py'))},observer_workers_sha256={p.name:sha(p)for p in sorted(HERE.glob('*.lua'))},evidence_sha256={str(p.relative_to(HERE)):sha(p)for p in sorted(evidence.glob('*'))},screening_sha256=sha(HERE/'screening.csv'),note='No room or record gain. Explicit controls and repeated invalid/corrected target horizons count; automatic baselines, restoration replays, read-only observers/probes, and arithmetic model cases do not count as new input trials. Initial exit-hop predicate was wrong and is excluded from arrival comparisons. Retained FM2s are local diagnostic candidates, not promoted records.')
 (HERE/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k]for k in ['explicit_entries','distinct_movie_hashes','harness_runs','model_cases']}))
if __name__=='__main__':main()
