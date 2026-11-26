#!/usr/bin/env python3
"""Check only the frozen four-entry definition; never start an emulator."""
import hashlib
import json
from pathlib import Path
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def check():
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name, expected in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    for name, expected in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    for name, raw in generate.build().items():
        assert (HERE/name).read_bytes() == raw, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'], plan['end_frame'], plan['explicit_entries'], plan['conditional_entries']) == (4797, 4900, 4, 0)
    source = (ROOT/'experiments/E042-top-clip-force-phase/direct-recovery/geometry/observe.lua').read_text()
    expected = source.replace('read-only RAM snapshots6843–6916', 'read-only RAM snapshots4798–4900').replace('if f>=6843 and f<=6916', 'if f>=4798 and f<=4900')
    assert (HERE/'observe.lua').read_text() == expected
    return pins


if __name__ == '__main__':
    print(f'E043 running pipe: {len(check())} pins pass; no gameplay.')
