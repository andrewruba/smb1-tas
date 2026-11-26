#!/usr/bin/env python3
"""Check the frozen E042 definition without running gameplay."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def check():
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name, digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    subprocess.run([sys.executable,str(HERE/'generate.py')],check=True)
    plan = json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'],plan['end_frame'],plan['explicit_entries']) == (6758,8000,9)
    assert plan['k_values'] == list(range(9)) and plan['conditional_entries'] == 0
    return pins


if __name__ == '__main__':
    print(f'E042: {len(check())} frozen pins checked; no gameplay executed.')
