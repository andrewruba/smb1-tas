#!/usr/bin/env python3
"""Check frozen pipe inputs and dependencies; never run gameplay."""
import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def check():
 pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
 for name,digest in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
 subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
 p=json.loads((HERE/'plan.json').read_text())
 assert (p['branch_frame'],p['end_frame'],p['explicit_entries'],p['conditional_entries'])==(7109,8000,1730,0)
 return pins
if __name__=='__main__':print(f'E042 pipe:{len(check())} pins pass; no gameplay.')
