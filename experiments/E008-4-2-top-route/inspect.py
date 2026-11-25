#!/usr/bin/env python3
"""Experiment-local read-only trace of R000 or the cited top-route movie."""
import argparse, hashlib, importlib.util, json, os, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('harness',ROOT/'scripts/try_inputs.py'); h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
p=argparse.ArgumentParser();p.add_argument('--movie',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--start',type=int,default=6580);p.add_argument('--end',type=int,default=8000);a=p.parse_args()
raw=a.movie.read_bytes();lines=raw.decode().splitlines();inputs=[]
for line in lines:
 if line.startswith('|'):
  v=line.split('|');inputs.append([int(v[1]),h.button_mask(v[2],True),h.button_mask(v[3] or '........',True)])
a.out.mkdir(parents=True,exist_ok=False)
rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua')
job={'rom':str(rom),'inputs':inputs,'start':a.start,'end':a.end,'out':str(a.out.resolve())}
(a.out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
with (a.out/'runner.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,E008_TRACE_JOB=str((a.out/'job.lua').resolve())),stdout=f,stderr=subprocess.STDOUT,check=True)
(a.out/'provenance.json').write_text(json.dumps({'movie_sha256':h.digest(raw),'rom_sha256':h.digest(rom.read_bytes()),'runner_sha256':h.digest(runner.read_bytes()),'script_sha256':h.digest(Path(__file__).read_bytes()),'worker_sha256':h.digest(worker.read_bytes()),'source':h.git_provenance(),'start':a.start,'end':a.end},indent=2)+'\n')
print(a.out)
