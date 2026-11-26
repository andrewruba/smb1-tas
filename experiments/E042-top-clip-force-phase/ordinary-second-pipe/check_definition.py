#!/usr/bin/env python3
"""Check frozen second-pipe definition without gameplay."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def check():
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for name,digest in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
    p=json.loads((HERE/'plan.json').read_text())
    assert (p['branch_frame'],p['end_frame'],p['explicit_entries'],p['conditional_entries'])==(7082,8000,2,0)
    original=(ROOT/'experiments/E042-top-clip-force-phase/direct-recovery/geometry/observe.lua').read_text()
    expected=original.replace('read-only RAM snapshots6843–6916','read-only RAM snapshots7083–7141').replace('if f>=6843 and f<=6916','if f>=7083 and f<=7141')
    assert (HERE/'observe.lua').read_text()==expected
    return pins
if __name__=='__main__':print(f'E042 second pipe:{len(check())} frozen pins pass; no gameplay.')
