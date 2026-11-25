#!/usr/bin/env python3
"""Search coupled jump/steering states through the 8-2 slowdown; shared harness remains unchanged."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--width',type=int,default=256);p.add_argument('--per-bucket',type=int,default=6);p.add_argument('--speed-weight',type=int,default=3);a=p.parse_args()
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);movie=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua')
 raw,lines,indices,inputs=h.read_movie(movie);assert sha(rom)==h.ROM_SHA256
 job=dict(rom=str(rom),out=str(out),inputs=inputs,branch=11913,last=12030,actions=[0,1,2,3,64,65,66,67,128,129,130,131,192,193,194,195],width=a.width,per_bucket=a.per_bucket,speed_weight=a.speed_weight,keep=32)
 (out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
 with (out/'run.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_STARTUP_JOB=str(out/'job.lua')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=600)
 expanded,baseline=(out/'complete.txt').read_text().splitlines();rows=list(csv.DictReader((out/'paths.csv').open()));(out/'candidates').mkdir()
 for row in rows:
  masks=[int(m) for m in row['masks'].split()];assert len(masks)==job['last']-job['branch'];edits=[]
  for frame,mask in enumerate(masks,job['branch']+1):
   buttons=''.join(c if mask&(1<<(7-i)) else '.' for i,c in enumerate(h.BUTTONS))
   edits.append(dict(frame=frame,length=1,buttons=buttons))
  dest=out/'candidates'/('rank-'+row['rank']+'.fm2');dest.write_bytes(h.edited_movie(lines,indices,dict(edits=edits)))
 meta=dict(status='complete',expanded=int(expanded),baseline_x=float(baseline),best_x=float(rows[0]['x']),config={k:v for k,v in job.items() if k not in ['inputs','rom','out']},hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,driver=Path(__file__),worker=worker).items()},source=h.git_provenance(),outputs_sha256={f.name:sha(f) for f in out.glob('*.csv')},candidate_sha256={f.name:sha(f) for f in (out/'candidates').glob('*.fm2')},note='Input-only heuristic beam; full savestates restored per branch. RAM dedup and beam pruning do not establish exhaustiveness. Baseline final RAM repeats exactly. Adaptive expansions are separate from grid entries.')
 (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({k:meta[k] for k in ['expanded','baseline_x','best_x']}))
