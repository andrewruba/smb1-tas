#!/usr/bin/env python3
"""Verify pinned audit inputs and recompute offline evidence; no emulation."""
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

definition = json.loads((HERE / 'definition.json').read_text())
for name, digest in definition['audit_inputs_and_scripts_sha256'].items():
    assert sha(ROOT / name) == digest, name
pins = {}
for name in ['warp-selector/facts.json', 'ending-clock/facts.json',
             'route-state/facts.json', 'route-state/room-predicate-facts.json',
             'normal-four-two-slots/facts.json']:
    data = json.loads((HERE / name).read_text())
    for path, digest in data.get('pins', data.get('sha256', {})).items():
        assert sha(ROOT / path) == digest, path
        if path in pins:
            assert pins[path] == digest, path
        pins[path] = digest

warp = json.loads((HERE / 'warp-selector/facts.json').read_text())
assert sha(HERE / 'warp-selector/selected-states.csv') == warp['selected_states_sha256']
with (HERE / 'warp-selector/selected-states.csv').open() as stream:
    assert len(list(csv.DictReader(stream))) == 19

checks = [
    ('ending-clock/check.py', ['ending-clock/facts.json', 'ending-clock/ending-gates.csv']),
    ('route-state/audit.py', ['route-state/facts.json']),
    ('route-state/check_room_predicates.py', ['route-state/room-predicate-facts.json']),
    ('normal-four-two-slots/audit.py', ['normal-four-two-slots/facts.json',
        'normal-four-two-slots/selected-slots.csv',
        'normal-four-two-slots/slot-events.csv',
        'normal-four-two-slots/e017-vine-approach.csv']),
]
for script, outputs in checks:
    with tempfile.TemporaryDirectory(prefix='smb-e054-') as directory:
        result = subprocess.run([sys.executable, str(HERE / script), directory],
                                cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
        for output in outputs:
            assert (Path(directory) / Path(output).name).read_bytes() == (HERE / output).read_bytes(), output
        print(script + ': reproduced ' + str(len(outputs)) + ' artifacts')
print(json.dumps({'unique_pinned_inputs': len(pins), 'new_histories': 0,
                  'new_emulator_runs': 0, 'changed_arrival_scores': 0}))
