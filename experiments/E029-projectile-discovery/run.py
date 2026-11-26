#!/usr/bin/env python3
"""Finite controller trials with per-frame RAM observations and full-state controls."""
import argparse,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('family',choices=['ground','air','bowser-observe']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    plan=json.loads((HERE/'plan.json').read_text())[a.family];movie=ROOT/plan['parent'];assert sha(movie)==plan['parent_sha256']
    config_path=HERE/(a.family+'.json');assert sha(config_path)==plan['config_sha256'];config=json.loads(config_path.read_text())
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(movie);job=h.validate_config(config,inputs)
    runner=ROOT/'external/nesl/build/nesl';rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes';worker=HERE/'run.lua'
    assert sha(rom)==h.ROM_SHA256
    assert sha(runner)=='efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71'
    out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E029';out.mkdir(parents=True,exist_ok=False)
    job.update(inputs=inputs,rom=str(rom),out=str(out));(out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
    (out/'candidates').mkdir()
    for t in config['trials']:
        data=h.edited_movie(lines,indices,t);assert hashlib.sha256(data).hexdigest()==plan['candidates'][t['id']]
        (out/'candidates'/(t['id']+'.fm2')).write_bytes(data)
    m=dict(status='running',family=a.family,explicit_entries=len(config['trials']),automatic_controls=2,
           branch=config['branch_frame'],end=config['end_frame'],parent=plan['parent'],git=h.git_provenance(),
           hashes={k:sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,worker=worker,driver=Path(__file__),config=config_path).items()})
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run([str(runner),str(worker),str(rom)],env=dict(os.environ,SMB1_HARNESS_JOB=str(out/'job.lua')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
        assert (out/'complete.txt').read_text()=='ok\n'
        m.update(status='complete',outputs={f.name:sha(f) for f in out.glob('*.csv')})
    except Exception as error:m.update(status='failed',error=str(error));raise
    finally:(out/'run.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps({k:m[k] for k in ['status','family','explicit_entries','branch','end']}))
if __name__=='__main__':main()
