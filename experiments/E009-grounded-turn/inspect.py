#!/usr/bin/env python3
"""Replay selected E009 movies with extra read-only state observations."""
import argparse, hashlib, importlib.util, json, os, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('harness',ROOT/'scripts/try_inputs.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
p.add_argument('--out',type=Path,required=True)
p.add_argument('--start',type=int,default=16460);p.add_argument('--end',type=int,default=16585)
a=p.parse_args();a.out=a.out.resolve();a.movie=a.movie.resolve();a.out.mkdir(parents=True,exist_ok=False)
rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua')
assert sha(rom)==h.ROM_SHA256
raw,lines,indices,inputs=h.read_movie(a.movie)
job=dict(rom=str(rom),out=str(a.out),inputs=inputs,start=a.start,finish=a.end)
jobpath=a.out/'job.lua';jobpath.write_text('return '+h.lua_value(job)+'\n')
with (a.out/'runner.log').open('w') as log:
 subprocess.run([str(runner),str(worker)],env=dict(os.environ,E009_INSPECT_JOB=str(jobpath)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=90)
meta=dict(status='complete',movie=str(a.movie),start=a.start,end=a.end,source=h.git_provenance(),hashes={name:sha(path) for name,path in [('movie',a.movie),('rom',rom),('driver',Path(__file__)),('worker',worker),('runner',runner),('trace',a.out/'trace.csv')]})
(a.out/'inspection.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta,indent=2))
