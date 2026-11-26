#!/usr/bin/env python3
"""Check the frozen E040 definition without starting an emulator."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def check():
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
    plan=json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'],plan['end_frame'],plan['explicit_entries'])==(6814,6843,40)
    assert plan['conditional_entries']==0
    assert plan['prep_offsets']==[17,18,19] and plan['jump_holds']==[1,2,4]
    assert plan['harness_controls']==plan['observer_controls']==8
    return pins


if __name__=='__main__':
    pins=check()
    print(f'E040: {len(pins)} definition pins verified; no gameplay executed.')
