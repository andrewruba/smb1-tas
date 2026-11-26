#!/usr/bin/env python3
"""E025 coin gate experiment-only nesl trace/finite trial driver; controller inputs and RAM reads."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2');a=p.parse_args()
 c=json.loads(a.config.read_text());movie=a.movie.resolve();raw,lines,indices,inputs=h.read_movie(movie);job=h.validate_config(c,inputs)
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua');assert sha(rom)==h.ROM_SHA256
 job.update(rom=str(rom),out=str(out),inputs=inputs);(out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
 candidates=out/'candidates';candidates.mkdir()
 for t in c['trials']:(candidates/(t['id']+'.fm2')).write_bytes(h.edited_movie(lines,indices,t))
 m=dict(status='running',explicit_trials=len(c['trials']),automatic_controls=2,branch_frame=c['branch_frame'],end_frame=c['end_frame'],movie=str(movie),hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,worker=worker,driver=Path(__file__),config=a.config).items()},git=h.git_provenance())
 try:
  with (out/'run.log').open('w') as log:subprocess.run([str(runner),str(worker),str(rom)],env=dict(os.environ,SMB1_HARNESS_JOB=str(out/'job.lua')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=55)
  assert (out/'complete.txt').read_text()=='ok\n';m.update(status='complete',results_sha256=sha(out/'results.csv'),trace_sha256=sha(out/'trace.csv'))
 except Exception as e:m.update(status='failed',error=str(e));raise
 finally:(out/'run.json').write_text(json.dumps(m,indent=2)+'\n')
 print(json.dumps({k:m[k] for k in ['status','explicit_trials','automatic_controls','branch_frame','end_frame']}))
if __name__=='__main__':main()
