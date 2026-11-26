#!/usr/bin/env python3
"""Check the frozen continuation before gameplay."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def check():
    pins=json.loads((HERE/'continuation-definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,str(HERE/'continuation.py')],check=True)
    plan=json.loads((HERE/'continuation-plan.json').read_text())
    assert (plan['branch_frame'],plan['end_frame'],plan['explicit_entries'])==(6790,6843,195)
    assert plan['conditional_entries']==0
    return pins


if __name__=='__main__':
    print(f'E041 continuation:{len(check())} frozen pins pass; no gameplay executed.')
