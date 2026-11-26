#!/usr/bin/env python3
"""Finite object-discovery trials with complete per-frame diagnostic RAM reads."""
import argparse,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('family',choices=['lift-boundary','carry-boundary']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 config=HERE/(a.family+'.json');c=json.loads(config.read_text());movie=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=HERE/'run.lua'
 assert sha(movie)=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
 assert sha(rom)==h.ROM_SHA256
 assert sha(runner)=='efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71'
 _,lines,indices,inputs=h.read_movie(movie);job=h.validate_config(c,inputs)
 out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E027';out.mkdir(parents=True,exist_ok=False)
 job.update(rom=str(rom),out=str(out),inputs=inputs);(out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
 (out/'candidates').mkdir();candidates={}
 for t in c['trials']:
  f=out/'candidates'/(t['id']+'.fm2');f.write_bytes(h.edited_movie(lines,indices,t));candidates[t['id']]=sha(f)
 m=dict(status='running',family=a.family,explicit_entries=len(c['trials']),automatic_controls=2,branch_frame=c['branch_frame'],end_frame=c['end_frame'],parent_movie=str(movie.relative_to(ROOT)),candidate_sha256=candidates,hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,worker=worker,driver=Path(__file__),config=config,game_source=ROOT/'external/smb1-disassembly/src/prg.asm').items()},git=h.git_provenance(),controls='Direct and restored baseline compare all2048 CPU RAM bytes after every frame; each trial restores complete emulator state.')
 try:
  with (out/'run.log').open('w') as log:subprocess.run([str(runner),str(worker),str(rom)],env=dict(os.environ,E027_JOB=str(out/'job.lua')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
  assert (out/'complete.txt').read_text()=='ok\n';m.update(status='complete',output_sha256={f.name:sha(f) for f in out.glob('*.csv')},branch_ram_sha256=sha(out/'branch-ram.hex'))
 except Exception as e:m.update(status='failed',error=str(e));raise
 finally:(out/'run.json').write_text(json.dumps(m,indent=2)+'\n')
 print(json.dumps({k:m[k] for k in ['status','family','explicit_entries','automatic_controls','branch_frame','end_frame']}))
if __name__=='__main__':main()
