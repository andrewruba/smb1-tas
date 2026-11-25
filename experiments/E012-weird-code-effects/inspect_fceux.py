#!/usr/bin/env python3
"""Reproduce a read-only full-start FCEUX check and screenshot of the wrong warp."""
import argparse,csv,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 tc=json.loads((ROOT/'toolchain.json').read_text());binary=Path(tc['fceux']['binary_path']);rom=ROOT/tc['baseline']['local_rom_path'];movie=Path(__file__).parent/'candidates/minus-world.fm2';worker=Path(__file__).with_suffix('.lua')
 assert sha(binary)==tc['fceux']['binary_sha256'];assert sha(rom)=='f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
 config=out/'config';config.mkdir();(config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
 qt=out/'qt-config/TasEmulators.org';qt.mkdir(parents=True);(qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
 cmd=[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(worker),str(rom)]
 with (out/'run.log').open('w') as f:subprocess.run(cmd,env=dict(os.environ,SMB1_WEIRD_OUT=str(out),FCEUX_CONFIG_DIR=str(config),XDG_CONFIG_HOME=str(out/'qt-config')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=55)
 assert (out/'complete.txt').read_text()=='ok\n'
 rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((out/'trace.csv').open())]
 ready=next((r['frame'] for r in rows if all(r[k]==v for k,v in dict(world=35,level=0,mode=1,task=3,engine=8,area_type=0,pointer=1,entrance=0).items())),None)
 result=dict(status='complete',hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,emulator=binary,worker=worker,driver=Path(__file__),trace=out/'trace.csv',screenshot=out/'frame-4100.png').items()},command=cmd,world_35_ready_frame=ready,settings={'PAL':0,'NewPPU':0},note='Unexpected destination reproduction, not a valid completion or time saving.')
 (out/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
