#!/usr/bin/env python3
"""Rebuild compact evidence for completed pipe trials; never run gameplay."""
import argparse,csv,hashlib,importlib.util,io,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMMIT='8e3f6261399522c152b1eeaa9f557161893d4ccf'
SELECT={'k1':'c9-b7153-lr7157-d7163','k2':'c3-b7153-lr7157-d7163'}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def load(path):return json.loads(path.read_text())
def rows(path):
 with path.open() as f:yield from csv.DictReader(f)
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def csv_bytes(rs):
 out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def build():
 definition=load(HERE/'definition.json');pins=definition['files_sha256']
 rel=str(HERE.relative_to(ROOT))
 assert (HERE/'definition.json').read_bytes()==subprocess.check_output(['git','show',COMMIT+':'+rel+'/definition.json'],cwd=ROOT)
 for name,digest in pins.items():
  if name==rel+'/README.md':raw=subprocess.check_output(['git','show',COMMIT+':'+name],cwd=ROOT);actual=hashlib.sha256(raw).hexdigest()
  else:actual=sha(ROOT/name)
  assert actual==digest,name
 generator=module('e042_pipe_catalog_generator',HERE/'generate.py')
 for name,raw in generator.build().items():assert (HERE/name).read_bytes()==raw,name
 manifest=load(HERE/'inputs.json');plan=load(HERE/'plan.json')
 h=module('e042_pipe_catalog_harness',ROOT/'scripts/try_inputs.py')
 entries=[];checkpoints=[];sources=[];selected=[];files={};outcomes=[]
 controlrows=list(rows(HERE/'evidence/controls.csv'))
 for family in ('k1','k2'):
  run=ROOT/f'local/experiments/E042/pipe-{family}-001';obs=ROOT/f'local/experiments/E042/pipe-{family}-observed-001'
  m,o=load(run/'run.json'),load(obs/'observation.json')
  assert m['status']==o['status']=='complete' and m['source']==dict(commit=COMMIT,dirty=True)
  assert o['source_run_sha256']==sha(run/'run.json') and o['job_reconstructed']
  assert o['driver_sha256']==pins[rel+'/observe.py'] and o['worker_sha256']==pins['experiments/E026-collision-discovery/observe.lua']
  assert o['runner_sha256']==pins['external/nesl/build/nesl']
  for name,digest in o['outputs_sha256'].items():assert sha(obs/name)==digest,name
  parent=next(p for p in plan['parents'] if p['id']==family)
  cp=HERE/f'configs/{family}.json';config=load(cp)
  assert config==m['config'] and sha(cp)==m['hashes_sha256']['config']
  assert Path(m['movie']).resolve()==ROOT/parent['path'] and parent['sha256']==m['hashes_sha256']['movie']==sha(ROOT/parent['path'])
  for key,name in [('driver','scripts/try_inputs.py'),('worker','scripts/try_inputs.lua'),('runner','external/nesl/build/nesl'),('rom','roms/Super Mario Bros. (Japan, USA).nes')]:assert m['hashes_sha256'][key]==pins[name]
  _,lines,indices,inputs=h.read_movie(ROOT/parent['path'])
  job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs)
  assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n' and o['job_sha256']==sha(run/'job.lua')
  expected={r['trial_id']:r for r in manifest['movies'] if r['family']==family}
  assert len(expected)==865
  for name,item in expected.items():assert item['sha256']==m['candidate_sha256'][name+'.fm2']==sha(run/'candidates'/(name+'.fm2'))
  results={r['trial_id']:r for r in rows(run/'results.csv')}
  original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
  terminal={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
  assert original==terminal and len(terminal)==866
  for name,ram in terminal.items():assert len(bytes.fromhex(ram))==2048 and hashlib.sha256(bytes.fromhex(ram)).hexdigest()==results[name]['ram_sha256']
  assert o['historical_values']==510 and o['historical_mismatches']==0 and o['anchor_values']==90882
  assert o['coast_geometry_values']==664320 and o['terminal_ram_pairs']==o['target_frame_pairs']==866
  controls={r['frame']:r for r in controlrows if r['trial_id']==family};seen_controls=set();counts={};warps={};targets={}
  fields=[k for k in next(iter(controls.values())) if k not in ('trial_id','frame')]
  assert len(fields)==51
  selected_name=SELECT[family];selected_frames={7110,7141,7152,7153,7157,7160,7161,7162,7163,7164,7237,7238,7714,7933,8000}
  for r in rows(obs/'checkpoints.csv'):
   name=r['trial_id'];f=r['frame'];counts[name]=counts.get(name,0)+1
   if name=='baseline' and f in controls:
    assert all(r[k]==controls[f][k] for k in fields);seen_controls.add(f)
   if all(int(r[k])==v for k,v in plan['correct_warp_predicate'].items()):warps.setdefault(name,f)
   if all(int(r[k])==v for k,v in plan['target_observer_predicate'].items()):targets.setdefault(name,f)
   if name in ('baseline',selected_name) and int(f) in selected_frames:checkpoints.append(dict(family=family,**r))
  assert len(seen_controls)==10 and len(counts)==866 and set(counts.values())=={891}
  assert warps==o['first_correct_warp_frames'] and targets==o['first_target_frames']
  events={r['trial_id']:r for r in rows(obs/'events.csv')};assert set(events)==set(counts)
  for name,e in events.items():
   assert e['correct_warp']==warps.get(name,'') and e['correct_8_1']==targets.get(name,'')==results[name]['target_frame']
   if name!='baseline':entries.append(dict(family=family,**e,movie_sha256=expected[name]['sha256'],terminal_ram_sha256=results[name]['ram_sha256']))
  good=[e for e in events.values() if e['correct_warp']]
  assert len(good)==(4 if family=='k1' else 8)
  assert all(e['source_entry']=='7163' and e['entry_camera']=='1216' and e['entry_scroll']=='0' and e['correct_warp']=='7238' and e['correct_8_1']=='7933' for e in good)
  early=[e for e in events.values() if e['source_entry'] and int(e['source_entry'])<7163]
  assert len(early)==(256 if family=='k1' else 296) and not any(e['correct_warp'] for e in early)
  movie=run/'candidates'/(selected_name+'.fm2');name=f'candidates/{family}-restored-tie.fm2';files[name]=movie.read_bytes()
  selected.append(dict(family=family,trial_id=selected_name,path=str((HERE/name).relative_to(ROOT)),sha256=sha(movie),reason='Fewest changed input rows among this parent’s successful restored ties; no new timing gain.'))
  assert len(expected[selected_name]['changed_frames'])==min(len(expected[e['trial_id']]['changed_frames']) for e in good)
  outcomes.append(dict(family=family,explicit_entries=865,correct_warps=len(good),earlier_wrong_entries=len(early),earliest_correct_warp=7238,earliest_correct_8_1=7933))
  qs=[run/'run.json',run/'job.lua',run/'results.csv',run/'observations.csv',obs/'observation.json',obs/'checkpoints.csv',obs/'events.csv',obs/'terminal.csv',obs/'branch-ram.hex']
  sources.append(dict(family=family,source=m['source'],files_sha256={str(q.relative_to(ROOT)):sha(q) for q in qs}))
 assert len(entries)==1730 and len({e['movie_sha256'] for e in entries})==1728
 summary=dict(status='no_gain',id='E042',stage='pipe',source_commit=COMMIT,source_dirty=True,definition_pins=19,
  explicit_entries=1730,unique_histories=1728,harness_controls=4,observer_controls=4,
  historical_values=1020,full_anchor_values=181764,coast_geometry_values=1328640,full_terminal_ram_pairs=1732,target_frame_pairs=1732,
  correct_warp_entries=12,earlier_wrong_entries=552,outcomes=outcomes,selected=selected,sources=sources,
  interpretation='Twelve routes restore the correct warp at7238 and playable8-1 at7933. All enter7163 with camera1216/saved scroll0.552 earlier source entries load the wrong area. The fractional early leads are spent restoring entry alignment; no earlier correct-warp prefix qualifies for suffix retiming in this family. Native bounded result, not global impossibility; no new FCEUX run or full-run claim.')
 files['evidence/summary.json']=encode(summary);files['evidence/entries.csv']=csv_bytes(entries);files['evidence/selected-checkpoints.csv']=csv_bytes(checkpoints)
 return files
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
 for name,raw in build().items():
  path=HERE/name
  if a.write:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  else:assert path.read_bytes()==raw,name
 print('E042 pipe:19 pins,1730 exact histories,1020 old values,1732 RAM/target pairs and12 restored ties checked; no gameplay.')
