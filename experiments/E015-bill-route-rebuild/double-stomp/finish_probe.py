#!/usr/bin/env python3
"""Read-only cannon/enemy trace using the pinned headless core; no input search."""
import argparse, hashlib, importlib.util, json, os, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('try_inputs',ROOT/'scripts/try_inputs.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2');p.add_argument('--start',type=int,default=10900);p.add_argument('--end',type=int,default=13250);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 movie=a.movie.resolve();rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua')
 assert digest(rom)==h.ROM_SHA256
 _,_,_,inputs=h.read_movie(movie)
 watches={'world':0x75f,'level':0x75c,'mode':0x770,'task':0x772,'engine':0x0e,'state':0x1d,'x_page':0x6d,'x':0x86,'x_sub':0x400,'x_speed':0x57,'x_force':0x705,'y':0xce,'y_page':0xb5,'y_speed':0x9f,'facing':0x33,'moving':0x45,'camera_page':0x71a,'camera_x':0x71c,'cannon_offset':0x46a,'interval':0x77f,'area_pointer':0x750,'entrance_page':0x751,'area_type':0x74e,'warp_control':0x6d6,'side_timer':0x785,'scroll':0x6ff}
 watches.update({'timer_hundreds':0x7f8,'timer_tens':0x7f9,'timer_units':0x7fa,'fireworks':0x6d7,'star_flag_task':0x746,'pole_contact_y':0x70f})
 for i in range(6):
  for name,base in [('enemy_flag',0x0f),('enemy_id',0x16),('enemy_state',0x1e),('enemy_page',0x6e),('enemy_x',0x87),('enemy_y',0xcf),('enemy_dir',0x46),('cannon_page',0x46b),('cannon_x',0x471),('cannon_y',0x477),('cannon_timer',0x47d),('rng',0x7a7)]:watches[f'{name}{i}']=base+i
 job=dict(rom=str(rom),out=str(out),inputs=inputs,start_frame=a.start,end_frame=a.end,watches=[[k,v] for k,v in watches.items()])
 (out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
 with (out/'runner.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_CANNON_JOB=str(out/'job.lua')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90)
 meta={'status':'complete','movie_sha256':digest(movie),'rom_sha256':digest(rom),'runner_sha256':digest(runner),'script_sha256':digest(Path(__file__)),'worker_sha256':digest(worker),'trace_sha256':digest(out/'trace.csv'),'start_frame':a.start,'end_frame':a.end,'source':h.git_provenance(),'note':'Headless after-frame observation; no RAM writes; not certified FCEUX timing.'}
 (out/'probe.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta,indent=2))
if __name__=='__main__':main()
