#!/usr/bin/env python3
"""Check and compact the completed original-start full tie; never run gameplay."""
import argparse,csv,hashlib,importlib.util,io,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMMIT='3f8f9098b3dba246df06cdabd7f32b174d29f56d'
RUN=ROOT/'local/experiments/E042/fceux-local-suffix-finish-001'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):return json.loads(path.read_text())
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def csv_bytes(rows):
 out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return out.getvalue().encode()
def build():
 rel=str(HERE.relative_to(ROOT));definition=load(HERE/'definition.json');pins=definition['files_sha256']
 assert len(pins)==16
 assert (HERE/'definition.json').read_bytes()==subprocess.check_output(['git','show',COMMIT+':'+rel+'/definition.json'],cwd=ROOT)
 for name,digest in pins.items():
  raw=subprocess.check_output(['git','show',COMMIT+':'+name],cwd=ROOT) if name==rel+'/README.md' else (ROOT/name).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==digest,name
 spec=importlib.util.spec_from_file_location('e042_finish2_catalog_generator',HERE/'generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 for name,raw in g.build().items():assert (HERE/name).read_bytes()==raw,name
 inputs=load(HERE/'inputs.json');plan=load(HERE/'plan.json');toolchain=load(ROOT/'toolchain.json')
 m=load(RUN/'measurement.json');movie=ROOT/plan['candidate'];binary=Path(toolchain['fceux']['binary_path'])
 assert m['status']=='complete' and m['full_completion']
 assert (RUN/'complete.txt').read_text()=='axe=17867\nvictory=17867\nending=18757\n'
 assert m['source']==dict(commit=COMMIT,dirty=True)
 assert Path(m['movie'])==movie and m['input_rows']==17868 and m['last_active_row']==17849
 assert m['settings']==dict(PAL=0,NewPPU=0)
 expected_hashes=dict(movie=sha(movie),rom=pins['roms/Super Mario Bros. (Japan, USA).nes'],emulator=sha(binary),
  worker=pins['scripts/measure_timing.lua'],driver=pins['scripts/measure_timing.py'])
 assert m['hashes']==expected_hashes and expected_hashes['movie']==inputs['movie_sha256']
 assert expected_hashes['emulator']==toolchain['fceux']['binary_sha256']==plan['execution']['emulator_sha256']
 assert m['command']==[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(ROOT/'scripts/measure_timing.lua'),str(ROOT/'roms/Super Mario Bros. (Japan, USA).nes')]
 assert sha(RUN/'trace.csv')==m['trace_sha256']=='50381e3040597f4b7dd40f1ca178c1ebb5e11ccd284b1473cc8348186ea57efe'
 with (RUN/'events.csv').open()as f:events={r['event']:int(r['frame'])for r in csv.DictReader(f)}
 assert events==m['events']==dict(lua_start=0,axe_handler=17867,victory_transition=17867,late_ending=18757)
 assert m['published_convention_frame']==events['axe_handler']+1==17868 and m['underwater_ready_frame']==16719
 with (RUN/'trace.csv').open()as f:trace={int(r['frame']):r for r in csv.DictReader(f)}
 assert sorted(trace)==list(range(1,19001))
 predicates={
  'source_pipe':dict(world=3,level=1,mode=1,task=3,engine=3,area_type=2,area_pointer=47,entrance_page=0,x_page=5,y=128),
  'correct_warp':dict(world=3,level=1,mode=1,task=3,engine=8,area_type=1,area_pointer=47,entrance_page=0),
  'final_warp_pipe':dict(world=7,level=0,mode=1,task=3,engine=3,area_type=1,area_pointer=48,entrance_page=0),
  'correct_8_1':dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,area_pointer=48,entrance_page=0),
  'underwater':dict(world=7,level=3,mode=1,task=3,engine=8,area_type=0,area_pointer=2,entrance_page=0),
  'victory':dict(world=7,level=3,mode=2,task=0), 'late_ending':dict(world=7,level=3,mode=2,task=4,end_timer=0)}
 timings={name:next(f for f,r in trace.items()if all(int(r[k])==v for k,v in pred.items()))for name,pred in predicates.items()}
 assert timings==dict(source_pipe=7163,correct_warp=7238,final_warp_pipe=7723,correct_8_1=7933,underwater=16719,victory=17867,late_ending=18757)
 reference=load(ROOT/'experiments/E017-acceleration-physics/verification/camera-validation.json')['full_run']
 screenshots={q.name:sha(q)for q in sorted(RUN.glob('frame-*.png'))}
 assert len(screenshots)==6 and screenshots==reference['screenshots_sha256']
 # Original failed replays remain part of the immutable pre-execution provenance.
 for source in load(HERE/'source-evidence.json')['sources']:
  for name,digest in source['files_sha256'].items():assert sha(ROOT/name)==digest,name
 qs=[RUN/'measurement.json',RUN/'events.csv',RUN/'trace.csv',RUN/'complete.txt',ROOT/'toolchain.json',HERE/'definition.json']
 summary=dict(id='E042',stage='finish2',status='verified_full_tie',explicit_new_histories=1,definition_commit=COMMIT,definition_pins=16,
  movie=str(movie.relative_to(ROOT)),movie_sha256=sha(movie),original_start=True,additional_histories_beyond_definition=0,
  measurement=m,derived_timing=timings,full_run_frames_saved=0,screenshots_sha256=screenshots,
  screenshots_equal_verified_e017=True,
  visual_inspection=dict(reviewer='root',frames=[17867,17868,17869],observation='Sprites disappear on17868 and return on17869, matching E001 calibrated convention.'),
  source_files_sha256={str(q.relative_to(ROOT)):sha(q)for q in qs},
  conclusion='The new prefix is followed to actual full completion using the verified warp suffix. Displayed finish17868 ties R000/E017; no record promotion. Both earlier failed complete replays remain preserved. Dirty=true source provenance is retained and all16 frozen pins match.')
 checkpoints=[trace[f]for f in (7163,7237,7238,7723,7933,8026,8027,16719,17866,17867,17868,17869,18757)]
 results=[dict(status='verified_full_tie',explicit_entries=1,movie_sha256=sha(movie),source_commit=COMMIT,source_dirty=True,
  source_pipe=7163,correct_warp=7238,final_warp_pipe=7723,correct_8_1=7933,underwater=16719,axe_handler=17867,displayed_finish=17868,late_ending=18757,full_run_frames_saved=0)]
 return {'evidence/result.json':encode(summary),'evidence/checkpoints.csv':csv_bytes(checkpoints),'results.csv':csv_bytes(results)}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
 for name,raw in build().items():
  q=HERE/name
  if a.write:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
  else:assert q.read_bytes()==raw,name
 print('E042 finish2:16 historical pins, exact full movie/toolchain,19000-frame trace and6 matching endpoint captures checked; verified17868 tie. No gameplay.')
