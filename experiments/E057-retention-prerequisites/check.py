#!/usr/bin/env python3
"""Check frozen E057 source/retained-state artifacts; never run gameplay."""
import hashlib,json,subprocess,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check():
    definition=json.loads((HERE/'definition.json').read_text())
    for name,digest in definition['files_sha256'].items():
        assert sha(ROOT/name)==digest,name
    arms=[('turns','pins_sha256'),('cadence','pins'),('finalroom','input_sha256')]
    sources={};outputs=[];facts={}
    for name,key in arms:
        data=json.loads((HERE/name/'facts.json').read_text());facts[name]=data
        for path,digest in data[key].items():
            assert sources.setdefault(path,digest)==digest,path
            assert sha(ROOT/path)==digest,path
        p=subprocess.run([sys.executable,str(HERE/name/'audit.py')],cwd=ROOT,
                         text=True,capture_output=True,timeout=60)
        assert p.returncode==0,(name,p.stdout,p.stderr)
        assert not p.stderr,(name,p.stderr)
        outputs.append(dict(arm=name,summary=json.loads(p.stdout)))
    t,c,f=facts['turns'],facts['cadence'],facts['finalroom']
    assert t['conditional_old0_projection']['last_odd_collision']==8018
    assert c['new_emulated_frames']==c['new_input_histories']==0
    assert f['new_histories']==f['new_emulator_runs']==f['proposed_new_conditions']==0
    return dict(id='E057',status='verified_three_offline_checks',
        unique_source_pins=len(sources),frozen_package_pins=len(definition['files_sha256']),
        new_input_histories=0,new_emulator_runs=0,
        summaries=outputs,source_input_sha256=sources)

if __name__=='__main__':print(json.dumps(check(),indent=2))
