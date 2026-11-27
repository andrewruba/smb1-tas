#!/usr/bin/env python3
"""Check the frozen E061 input family and local source/tool provenance."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    definition = json.loads((HERE / 'definition.json').read_text())
    assert definition['id'] == 'E061' and definition['new_input_histories'] == 160
    for name, digest in definition['hashes_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    subprocess.run(['python3', str(HERE / 'generate.py'), '--check'], check=True)
    subprocess.run(['python3', str(ROOT / 'scripts/try_inputs_v3.py'),
                    '--config', str(HERE / 'pilot.json'), '--check'], check=True)
    print('E061 definition and input-only bounds checked; no gameplay.')


if __name__ == '__main__':
    main()
