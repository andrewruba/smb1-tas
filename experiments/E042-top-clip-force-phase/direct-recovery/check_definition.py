#!/usr/bin/env python3
"""Check the frozen direct-landing recovery inputs; never run gameplay."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def check():
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
    p=json.loads((HERE/'plan.json').read_text())
    assert (p['end_frame'],p['mutation_end'],p['explicit_entries'],p['conditional_entries'])==(8000,6843,12,0)
    assert len(p['parents'])==4 and {r['branch_frame'] for r in p['parents']}=={6790,6791}
    return pins
if __name__=='__main__':print(f'E042 direct recovery:{len(check())} frozen pins pass; no gameplay.')
