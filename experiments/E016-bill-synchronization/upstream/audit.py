#!/usr/bin/env python3
"""Catalog bounded E016 upstream trials and verify stored evidence hashes."""
import csv,hashlib,json,importlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E016'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,data):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
def main():
 runs=[];screen=[];distinct=set();originals={};pin=None
 generators={
 'upstream-bill-001':('generate',()),'upstream-repair-001':('repair',(0,)),
 'upstream-repair-002':('repair',(1,)),'upstream-fraction-001':('fraction_repair',('fraction',)),
 'upstream-hold-001':('fraction_repair',('hold',)),'upstream-fraction-fine-001':('fraction_fine',()),
 'upstream-turn-001':('restore_turn',()),'upstream-compose-001':('compose',()),
 'upstream-buzzy-001':('buzzy',()),'upstream-buzzy-repair-001':('buzzy_repair',()),
 'upstream-buzzy-space-001':('buzzy_space',()),'upstream-buzzy-strong-001':('buzzy_space_strong',()),
 'upstream-buzzy-continue-001':('buzzy_continue',())}

 for path in sorted(LOCAL.glob('upstream-*/run.json')):
  d=json.loads(path.read_text());assert d['status']=='complete';folder=path.parent;n=len(d['config']['trials']);assert n<=1000
  module,args=generators[folder.name];assert importlib.import_module(module).generate(*args)==d['config']
  h=d['hashes_sha256'];current={k:h[k] for k in ['rom','movie','runner','driver','worker']}
  if pin is None:pin=current
  assert current==pin
  for key,path_now in [('rom',Path(d['rom'])),('movie',Path(d['movie'])),('runner',Path(d['runner'])),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:assert sha(path_now)==h[key]
  raw=rows(folder/'observations.csv');assert len(raw)==n+1
  base=next(r for r in raw if r['trial_id']=='baseline');noop=next(r for r in raw if r['trial_id']=='noop');assert base['ram_hex']==noop['ram_hex']
  assert d['candidate_sha256']['noop.fm2']==h['movie'];distinct.update(d['candidate_sha256'].values())
  for name,digest in d['candidate_sha256'].items():originals.setdefault(digest,[]).append(dict(run=folder.name,trial=name[:-4]))
  for r in raw:
   b=bytes.fromhex(r['ram_hex']);screen.append(dict(run=folder.name,trial_id=r['trial_id'],end_frame=d['config']['end_frame'],x=b[0x6d]*256+b[0x86]+b[0x400]/256,y=b[0xce],y_page=b[0xb5],engine=b[14],state=b[0x1d],speed=b[0x57],cannon1=b[0x47e],cannon3=b[0x480],ram_sha256=hashlib.sha256(b).hexdigest(),movie_sha256=d['candidate_sha256'].get(r['trial_id']+'.fm2',h['movie'])))
  runs.append(dict(folder=folder.name,entries=n,distinct_movies=len(set(d['candidate_sha256'].values())),branch_frame=d['config']['branch_frame'],end_frame=d['config']['end_frame'],source=d['source'],run_sha256=sha(path),config_sha256=h['config'],results_sha256=sha(folder/'results.csv'),observations_sha256=sha(folder/'observations.csv')))
 observers=[];cannons=[];checkpoints=[]
 selected={'upstream-turn-001':{'p11890-n3-l'},'upstream-compose-001':{'bill-j11542-h25-p11890-g9'},'upstream-repair-001':{'skip-j11612-h1-s11637-n1'}}
 for path in sorted(LOCAL.glob('upstream-*/observation.json')):
  d=json.loads(path.read_text());assert d['status']=='complete';folder=path.parent;run=Path(d['source_run']);assert sha(run/'run.json')==d['source_run_sha256'];assert sha(run/'job.lua')==d['job_sha256']
  for name,digest in d['outputs_sha256'].items():assert sha(folder/name)==digest
  observers.append(dict(folder=folder.name,manifest_sha256=sha(path),manifest=d))
  if 'cannons-' in folder.name:
   for r in rows(folder/'summary.csv'):cannons.append(dict(observer=folder.name,**r))
  for r in rows(folder/'checkpoints.csv'):
   if run.name in selected and r['trial_id'] in selected[run.name]|{'baseline'}:checkpoints.append(dict(observer=folder.name,**r))
 probes=[]
 for path in sorted(LOCAL.glob('upstream-*/probe.json')):
  d=json.loads(path.read_text());assert d['status']=='complete';assert sha(path.parent/'trace.csv')==d['trace_sha256'];probes.append(dict(folder=path.parent.name,manifest_sha256=sha(path),manifest=d))
 retained=[]
 for path in sorted((HERE/'candidates').glob('*.fm2')):
  digest=sha(path);assert digest in originals;retained.append(dict(path=str(path.relative_to(ROOT)),sha256=digest,originals=originals[digest]))
 write(HERE/'screening.csv',screen);write(HERE/'cannon-screening.csv',cannons)
 # Different observers use different checkpoint columns: retain their exact rows in JSON.
 (HERE/'selected-checkpoints.json').write_text(json.dumps(checkpoints,indent=2)+'\n')
 summary=dict(status='complete',entries=sum(r['entries'] for r in runs),distinct_movie_hashes=len(distinct),run_count=len(runs),observer_count=len(observers),probe_count=len(probes),shared_hashes_sha256=pin,source_sha256=sha(ROOT/'external/smb1-disassembly/src/prg.asm'),runs=runs,observers=observers,probes=probes,retained=retained,scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')},observer_lua_sha256=sha(HERE/'observe.lua'),outputs_sha256={p.name:sha(p) for p in HERE.glob('*.csv')},selected_checkpoints_sha256=sha(HERE/'selected-checkpoints.json'),generator_reproduction='All13 generated configurations exactly match recorded configurations',result='Input-only near-full-speed slot3 paratroopa achieved through transient lower Bill12207/rejection12208. Preserving Goomba1 produces accepted lower rightward flight12225, tying R000, and upper12243. No earlier useful lower Bill or full-run improvement claimed. Parent independently verified both final seeds in FCEUX through12300; see ../verification/upstream-validation.json.')
 (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary['entries'],'entries;',summary['distinct_movie_hashes'],'distinct movies;',len(runs),'runs;',len(observers),'observers;',len(probes),'probes; hashes and baseline controls passed')
if __name__=='__main__':main()
