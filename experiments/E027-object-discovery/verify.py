#!/usr/bin/env python3
"""Pinned original-start FCEUX replay of selected E027 object diagnostics."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CASES={'lift':('lift-brake12-l',3658,3740,'2fb09bcfbfbacdd19237cd00563bf9d7ca7dcbdf1690b6e5690a1bebb1ba1453'),'carry':('carry-brake15647-h08',15642,15860,'7ee3c12ceac8346d66ca247b315d5e41c937de3828a02dac05f145dbd2a2256b')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('case',choices=CASES);p.add_argument('--out',type=Path,required=True);a=p.parse_args();id,first,last,expected=CASES[a.case]
 movie=HERE/'candidates'/(id+'.fm2');assert sha(movie)==expected
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 _,lines,_,inputs=h.read_movie(movie);assert inputs[0][0] in (1,2) and not any(x.startswith(b'savestate ') for x in lines)
 tc=json.loads((ROOT/'toolchain.json').read_text());binary=Path(tc['fceux']['binary_path']);rom=ROOT/tc['baseline']['local_rom_path'];worker=HERE/'verify.lua'
 assert sha(binary)==tc['fceux']['binary_sha256'];assert sha(rom)==h.ROM_SHA256
 out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E027';out.mkdir(parents=True,exist_ok=False)
 config=out/'config';config.mkdir();(config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
 qt=out/'qt-config/TasEmulators.org';qt.mkdir(parents=True);(qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
 cmd=[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(worker),str(rom)]
 m=dict(status='running',case=a.case,candidate=id,first=first,last=last,original_start=True,new_input_trials=0,command=cmd,settings=dict(PAL=0,NewPPU=0),hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,emulator=binary,worker=worker,driver=Path(__file__),source=ROOT/'external/smb1-disassembly/src/prg.asm',symbols=ROOT/'local/reference/smb1-disassembly/smb1.lua').items()})
 try:
  with (out/'run.log').open('w') as log:subprocess.run(cmd,env=dict(os.environ,E027_VERIFY_OUT=str(out),E027_VERIFY_FIRST=str(first),E027_VERIFY_LAST=str(last),FCEUX_CONFIG_DIR=str(config),XDG_CONFIG_HOME=str(out/'qt-config')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
  assert (out/'complete.txt').read_text()=='ok\n'
  with (out/'trace.csv').open() as f:rows=list(csv.DictReader(f))
  assert [int(r['frame']) for r in rows]==list(range(first,last+1))
  m.update(status='complete',output_sha256={f.name:sha(f) for f in out.glob('*.csv')})
 except Exception as e:m.update(status='failed',error=str(e));raise
 finally:(out/'validation.json').write_text(json.dumps(m,indent=2)+'\n')
 print(json.dumps(dict(status=m['status'],candidate=id,frames=last-first+1)))
if __name__=='__main__':main()
