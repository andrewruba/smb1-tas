#!/usr/bin/env python3
"""Two fixed E051 diagnostic waits with one A-only jump; no execution."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2'
WAITS = (512, 768)
NEUTRAL = b'|0|........|||\n'
JUMP = b'|0|.......A|||\n'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def movie_bytes(wait):
    assert wait in WAITS
    lines = SOURCE.read_bytes().splitlines(keepends=True)
    indices = [i for i, row in enumerate(lines) if row.startswith(b'|')]
    assert len(indices) == 24429
    assert indices == list(range(indices[0], len(lines)))
    split = indices[7468] + 1
    inserted = [NEUTRAL] * wait
    for frame in range(7688, 7712):
        index = frame - 7470
        assert 0 <= index < wait
        inserted[index] = JUMP
    return b''.join(lines[:split] + inserted + lines[split:])


if __name__ == '__main__':
    for wait in WAITS:
        print(f'wait-{wait}-a7688-h24: {24429+wait} rows; sha256={hashlib.sha256(movie_bytes(wait)).hexdigest()}')
