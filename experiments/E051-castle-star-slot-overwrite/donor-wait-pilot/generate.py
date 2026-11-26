#!/usr/bin/env python3
"""Pure byte-preserving generation of the four frozen E051 donor histories."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2'
WAITS = (0, 384, 512, 640)
INSERT_AFTER = 7469
NEUTRAL = b'|0|........|||\n'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def movie_bytes(wait):
    assert wait in WAITS
    original = SOURCE.read_bytes()
    lines = original.splitlines(keepends=True)
    indices = [i for i, row in enumerate(lines) if row.startswith(b'|')]
    assert len(indices) == 24429
    assert indices == list(range(indices[0], len(lines))), 'Unexpected non-input movie tail'
    inputs = [lines[i] for i in indices]
    assert all(row.endswith(b'\n') and not row.endswith(b'\r\n') for row in inputs)
    assert all(len(row.rstrip(b'\n').split(b'|')) == 6 for row in inputs)
    assert all(row.split(b'|')[1] == b'0' and row.split(b'|')[3:] == [b'', b'', b'\n'] for row in inputs)
    split = indices[INSERT_AFTER - 1] + 1
    return b''.join(lines[:split]) + NEUTRAL * wait + b''.join(lines[split:])


if __name__ == '__main__':
    for wait in WAITS:
        data = movie_bytes(wait)
        print(f'wait-{wait}: {24429 + wait} rows; sha256={hashlib.sha256(data).hexdigest()}')
