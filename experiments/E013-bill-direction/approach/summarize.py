#!/usr/bin/env python3
"""Catalog the finite approach and continuation batches from their local outputs."""
import csv,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mod(name):
 s=importlib.util.spec_from_file_location(name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
runs=[('approach-jumps-001','generate','jumps'),('approach-steering-001','generate','steering'),('approach-continuation-001','continue',None),('approach-adapt-001','adapt',None),('approach-contact-001','adapt_contact',0),('approach-contact-002','adapt_contact',1)]
summary={'plan_commit':'dd34d4bcbe2a3ab786691da208fc008bc65413de','runs':[]};allrows=[];movies=set()
for name,module,param in runs:
 p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete'
 module=mod(module);config=module.generate() if param is None else module.generate(param);assert config==m['config']
 rows=list(csv.DictReader((p/'results.csv').open()));assert len(rows)==len(config['trials'])+1
 hist={}
 for row in rows[1:]:
  key=row['target_frame'] or 'missing';hist[key]=hist.get(key,0)+1
  allrows.append(dict(batch=name,trial_id=row['trial_id'],target_frame=row['target_frame'],target_frames_earlier=row['target_frames_earlier'],world=row['world_index'],level=row['level_index'],x_page=row['x_page'],x=row['x_pixel'],x_sub=row['x_subpixel'],ram_sha256=row['ram_sha256']))
 movies.update(m['candidate_sha256'].values())
 summary['runs'].append(dict(path=str(p.relative_to(ROOT)),entries=len(config['trials']),horizon=config['end_frame'],target=config.get('target'),explicit_target_histogram=hist,run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),hashes=m['hashes_sha256'],source=m['source'],baseline_restore='passed'))
summary['explicit_entries']=sum(x['entries'] for x in summary['runs']);summary['distinct_movie_hashes']=len(movies)
summary['script_sha256']={p.name:sha(p) for p in HERE.glob('*.py')}
summary['interpretation']='Initial runs have no target; missing there is intentional. Downstream grids require correct8-3 control-ready. No local Bill phase or wrong route is counted as saved completion time.'
summary['probes']=[]
checkpoints=[]
for name in ['approach-fraction-probe-001','approach-upper-probe-001']:
 p=LOCAL/name;manifest=json.loads((p/'probe.json').read_text());assert manifest['status']=='complete';assert sha(p/'trace.csv')==manifest['trace_sha256']
 summary['probes'].append(dict(path=str(p.relative_to(ROOT)),**manifest))
 for row in csv.DictReader((p/'trace.csv').open()):
  if int(row['frame']) in [12248,12268,12280,12310,12317,12318,12320,12330,12350,12400,12450,12490]:
   checkpoints.append(dict(batch=name,**{k:row[k] for k in ['frame','world','level','engine','state','x_page','x','x_sub','y','y_page','y_speed']}))
with (HERE/'landing-checkpoints.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(checkpoints[0]),lineterminator='\n');w.writeheader();w.writerows(checkpoints)
summary['event_observers']=[]
for name in ['approach-jumps-observed-002','approach-steering-observed-002']:
 p=LOCAL/name;manifest=json.loads((p/'observation.json').read_text());assert manifest['status']=='complete'
 assert all(sha(p/filename)==digest for filename,digest in manifest['outputs_sha256'].items())
 summary['event_observers'].append(dict(path=str(p.relative_to(ROOT)),manifest_sha256=sha(p/'observation.json'),**manifest))
(HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with (HERE/'screening.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(allrows[0]),lineterminator='\n');w.writeheader();w.writerows(allrows)
selected=[]
for name in ['approach-jumps-observed-002','approach-steering-observed-002']:
 p=LOCAL/name/'events.csv'
 for row in csv.DictReader(p.open()):
  if row['trial_id'] in ['baseline','j12145-s3-h9']+mod('continue').IDS:
   selected.append(dict(batch=name,**row))
with (HERE/'selected-bill-events.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(selected[0]),lineterminator='\n');w.writeheader();w.writerows(selected)
print(summary['explicit_entries'],'entries;',summary['distinct_movie_hashes'],'distinct movies')
