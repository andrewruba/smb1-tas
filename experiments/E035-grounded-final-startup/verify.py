#!/usr/bin/env python3
"""Read-only original-start FCEUX replay of E035 diagnostic movies."""
import argparse,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--movie',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);p.add_argument('--capture',action='store_true');a=p.parse_args()
    movie=a.movie.resolve();out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E035'
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,_,inputs=h.read_movie(movie);assert inputs[0][0] in (1,2) and not any(x.startswith(b'savestate ') for x in lines)
    tc=json.loads((ROOT/'toolchain.json').read_text());binary=Path(tc['fceux']['binary_path']);rom=ROOT/tc['baseline']['local_rom_path'];worker=HERE/'verify.lua'
    assert sha(binary)==tc['fceux']['binary_sha256'] and sha(rom)==h.ROM_SHA256
    out.mkdir(parents=True,exist_ok=False);config=out/'config';config.mkdir();(config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt=out/'qt-config/TasEmulators.org';qt.mkdir(parents=True);(qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command=[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(worker),str(rom)]
    m=dict(status='running',movie=str(movie.relative_to(ROOT)),first=a.start,last=a.end,original_start=True,new_input_trials=0,command=command,settings=dict(PAL=0,NewPPU=0),
           hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,emulator=binary,driver=Path(__file__),worker=worker,game_source=ROOT/'external/smb1-disassembly/src/prg.asm').items()})
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run(command,env=dict(os.environ,E035_OUT=str(out),E035_START=str(a.start),E035_END=str(a.end),E035_CAPTURE='1' if a.capture else '0',FCEUX_CONFIG_DIR=str(config),XDG_CONFIG_HOME=str(out/'qt-config')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
        assert (out/'complete.txt').read_text()=='ok\n'
        m.update(status='complete',outputs={f.name:sha(f) for f in out.glob('*.csv')})
    except Exception as error:m.update(status='failed',error=str(error));raise
    finally:(out/'validation.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps({k:m[k] for k in ['status','movie','first','last']}))
if __name__=='__main__':main()
