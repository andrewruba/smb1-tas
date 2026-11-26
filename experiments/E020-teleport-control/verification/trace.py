#!/usr/bin/env python3
"""Read-only original-start FCEUX acceleration and instruction trace for E020."""
import argparse,csv,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--movie',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=17868);p.add_argument('--capture-all',action='store_true');a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 tc=json.loads((ROOT/'toolchain.json').read_text());binary=Path(tc['fceux']['binary_path']);rom=ROOT/tc['baseline']['local_rom_path'];worker=Path(__file__).with_suffix('.lua');movie=a.movie.resolve()
 assert sha(binary)==tc['fceux']['binary_sha256'];assert sha(rom)=='f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de';assert 0<a.start<a.end;assert not a.capture_all or a.end-a.start<=300
 config=out/'config';config.mkdir();(config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
 qt=out/'qt-config/TasEmulators.org';qt.mkdir(parents=True);(qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
 cmd=[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(worker),str(rom)]
 m=dict(status='running',movie=str(movie),start_frame=a.start,end_frame=a.end,hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,emulator=binary,worker=worker,driver=Path(__file__)).items()},command=cmd,settings={'PAL':0,'NewPPU':0},capture_all=a.capture_all)
 try:
  with (out/'run.log').open('w') as f:subprocess.run(cmd,env=dict(os.environ,SMB1_E020_OUT=str(out),SMB1_E020_START=str(a.start),SMB1_E020_END=str(a.end),SMB1_E020_CAPTURE_ALL='1' if a.capture_all else '0',FCEUX_CONFIG_DIR=str(config),XDG_CONFIG_HOME=str(out/'qt-config')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=55)
  assert (out/'complete.txt').read_text()=='ok\n';rows=[{k:int(v) for k,v in x.items()} for x in csv.DictReader((out/'trace.csv').open())]
  assert [x['frame'] for x in rows]==list(range(a.start,a.end+1))
  ready=next((x['frame'] for x in rows if x['world']==7 and x['level']==3 and x['mode']==2),None)
  m.update(status='complete',trace_sha256=sha(out/'trace.csv'),internal_victory=ready,hooks_sha256=sha(out/'hooks.csv'),screenshots_sha256={f.name:sha(f) for f in out.glob('*.png')})
 except Exception as ex:m.update(status='failed',error=str(ex));raise
 finally:(out/'validation.json').write_text(json.dumps(m,indent=2)+'\n')
 print(json.dumps({k:m[k] for k in ['status','internal_victory','trace_sha256']},indent=2))
