#!/usr/bin/env python3
"""Read-only preflight for the frozen recovery definition."""
import csv
import hashlib
import json
from pathlib import Path
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def check():
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    for name,raw in generate.build().items():
        assert (HERE/name).read_bytes() == raw, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'],plan['mutation_end'],plan['end_frame'],plan['explicit_entries']) == (16085,16133,16420,31)
    assert plan['launch_frames'] == list(generate.STARTS) and plan['hold_lengths'] == list(generate.HOLDS)
    assert plan['target'] == generate.TARGET and plan['conditional_entries'] == 0
    original = (HERE.parent/'observe.lua').read_text()
    old = 'assert(job.branch_frame==16036 and finish==16420 and #job.trials==4)'
    new = 'assert(job.branch_frame==16085 and finish==16420 and #job.trials==31)'
    assert original.count(old) == 1
    assert (HERE/'observe.lua').read_text() == original.replace(old,new)
    evidence = json.loads((HERE/'source-evidence.json').read_text())
    for name,digest in evidence['files_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    with (ROOT/evidence['historical_trace']).open() as f:
        historical = {int(r['frame']):r for r in csv.DictReader(f) if r['trial_id']=='hold-5'}
    for frame,fields in evidence['measured_states'].items():
        assert all(int(historical[int(frame)][k]) == v for k,v in fields.items())
    return pins


if __name__ == '__main__':
    print(f'E044 recovery: {len(check())} definition pins and 31 exact histories pass; no gameplay.')
