#!/usr/bin/env python3
"""Finite heuristic route repair; input movies only, no RAM writes."""
import argparse,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('level',choices=['two-one','three-one','five-two']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 branch,world,level,layers,name={'two-one':(8852,1,0,128,'fast-obstacle-jump'),'three-one':(18665,2,0,96,'staircase-placement'),'five-two':(35672,4,1,128,'gap-landing')}[a.level]
 movie=ROOT/f'experiments/E021-other-vines/{a.level}/candidates/{name}.fm2';rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua')
 _,lines,indices,inputs=h.read_movie(movie);assert sha(rom)==h.ROM_SHA256
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 job=dict(rom=str(rom),out=str(out),inputs=inputs,branch=branch,world=world,level=level,layers=layers,chunk=8,last=branch+layers*8,width=32,per_bucket=2,neutral_tail=1600,actions=[h.button_mask(v) for v in ['R.....B.','R.....BA','R.......','R......A','........','......B.','RL....B.','RL....BA']])
 (out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
 meta=dict(status='running',movie=str(movie),config={k:v for k,v in job.items() if k not in ('rom','out','inputs')},hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,worker=worker,driver=Path(__file__)).items()},git=h.git_provenance())
 try:
  with (out/'run.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_E021_FINISH_JOB=str(out/'job.lua')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  assert (out/'complete.txt').read_text()=='ok\n';result=json.loads((out/'result.json').read_text())
  assert result['expanded']<=layers*32*8
  if (out/'path.txt').exists():
   masks=[int(x) for x in (out/'path.txt').read_text().split()];assert len(masks)==result['last_frame']-branch
   edits=[dict(frame=branch+i+1,length=1,buttons=''.join(c if mask&(1<<(7-n)) else '.' for n,c in enumerate(h.BUTTONS))) for i,mask in enumerate(masks)]
   candidate=out/'candidate.fm2';candidate.write_bytes(h.edited_movie(lines,indices,dict(edits=edits)));meta['candidate_sha256']=sha(candidate)
  meta.update(status='complete',result=result,outputs_sha256={f.name:sha(f) for f in out.glob('*.csv')},result_sha256=sha(out/'result.json'))
 except Exception as ex:meta.update(status='failed',error=str(ex));raise
 finally:(out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
 print(json.dumps(result))
if __name__=='__main__':main()
