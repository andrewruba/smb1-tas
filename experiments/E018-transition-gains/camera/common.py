"""Pinned parents and input helpers for the E018 camera arm; no emulator launch."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PREVIOUS = ROOT / 'experiments/E017-acceleration-physics/camera'
PREFIX = PREVIOUS / 'candidates/coast-nine-frame-local.fm2'
RETIMED = PREVIOUS / 'candidates/coast-nine-frame-retimed.fm2'
PARENTS = {
    PREFIX: '6550aed18e37b3edd61326edebd36cd5212c7ce662443a80a0624e4690020695',
    RETIMED: 'd813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d',
}
TARGET = {'0x075f': 7, '0x075c': 0, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 1, '0x0750': 48, '0x0751': 0}


def pads(path):
    data = path.read_bytes()
    if path in PARENTS:
        assert hashlib.sha256(data).hexdigest() == PARENTS[path], path
    return [line.split('|')[2] for line in data.decode().splitlines()
            if line.startswith('|')]


def compress(changes):
    edits = []
    for frame, buttons in sorted(changes.items()):
        assert len(buttons) == 8
        if (edits and edits[-1]['buttons'] == buttons
                and edits[-1]['frame'] + edits[-1]['length'] == frame):
            edits[-1]['length'] += 1
        else:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
    return edits


def write_config(path, config):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        stream.write(json.dumps(config, indent=2) + '\n')
