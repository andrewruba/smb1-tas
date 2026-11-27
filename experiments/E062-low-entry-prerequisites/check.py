#!/usr/bin/env python3
"""Verify the frozen E062 offline audit; never invoke an emulator."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def check():
    definition = json.loads((HERE / 'definition.json').read_text())
    assert definition['id'] == 'E062'
    assert definition['new_input_histories'] == 0
    assert definition['new_emulator_updates'] == 0
    for name, digest in definition['package_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    reports = []
    input_pins = {}
    for arm in ['contact', 'terrain', 'actor']:
        evidence = json.loads((HERE / arm / 'evidence.json').read_text())
        key = {'contact': 'hashes_sha256', 'terrain': 'inputs_sha256',
               'actor': 'pins_sha256'}[arm]
        for name, digest in evidence[key].items():
            assert input_pins.setdefault(name, digest) == digest, name
        result = subprocess.run([sys.executable, str(HERE / arm / 'check.py')],
                                cwd=ROOT, text=True, capture_output=True, timeout=60)
        assert result.returncode == 0, (arm, result.stdout, result.stderr)
        assert not result.stderr, (arm, result.stderr)
        reports.append({'arm': arm, 'report': result.stdout.strip()})
    return {'id': 'E062', 'status': 'three_offline_checks_passed',
            'new_input_histories': 0, 'new_emulator_updates': 0,
            'frozen_package_files': len(definition['package_sha256']),
            'unique_input_pins': len(input_pins),
            'reports': reports}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
