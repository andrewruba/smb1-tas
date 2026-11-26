#!/usr/bin/env python3
"""Check frozen first-hop definition without gameplay."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def check():
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
    p=json.loads((HERE/'plan.json').read_text())
    assert (p['branch_frame'],p['end_frame'],p['explicit_entries'],p['conditional_entries'])==(6843,8000,7,0)
    return pins
if __name__=='__main__':print(f'E042 direct hop:{len(check())} frozen pins pass; no gameplay.')
