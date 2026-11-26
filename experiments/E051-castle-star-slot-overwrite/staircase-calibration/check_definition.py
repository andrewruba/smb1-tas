#!/usr/bin/env python3
"""Validate exact attributed controller transplant; never start an emulator."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location('e051_harness', ROOT / 'scripts/try_inputs_v2.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def main():
    definition = json.loads((HERE / 'definition.json').read_text())
    for name, digest in definition['files_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    config = json.loads((HERE / 'config.json').read_text())
    _, lines, indices, inputs = h.h.read_movie(ROOT / definition['parent_movie'])
    job = h.validate_config(config, inputs)
    trial = config['trials'][0]
    exported = h.export_episode(lines, indices, trial)
    actual_rows = [line.split(b'|') for line in exported.splitlines() if line.startswith(b'|')]
    original_rows = [line.split(b'|') for line in lines if line.startswith(b'|')]
    donor_rows = [line.split('|') for line in (ROOT / definition['source_movie']).read_text().splitlines()
                  if line.startswith('|')]
    assert len(actual_rows) == len(original_rows) == 17868
    for frame, (actual, original) in enumerate(zip(actual_rows, original_rows), 1):
        assert actual[1] == original[1] and actual[3] == original[3]
        if 3982 <= frame <= 6400:
            expected = donor_rows[frame + 1155 - 1][2]
            assert h.h.button_mask(actual[2].decode(), True) == h.h.button_mask(expected, True)
        else:
            assert actual[2] == original[2]
    assert job['bounds']['max_emulated_frames'] == 11238
    print(json.dumps({'status': 'pass', 'source_pins': len(definition['files_sha256']),
                      'new_histories': 1, 'changed_P1_rows': 2419,
                      'candidate_sha256': hashlib.sha256(exported).hexdigest(),
                      'bounds': job['bounds'], 'emulation': False}, indent=2))


if __name__ == '__main__':
    main()
