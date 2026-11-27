#!/usr/bin/env python3
"""One frozen E056 stair-pass diagnostic; no playback."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2'
WAITS = (512,)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def movie_bytes(wait):
    assert wait == 512
    lines = SOURCE.read_bytes().splitlines(keepends=True)
    indices = [i for i, row in enumerate(lines) if row.startswith(b'|')]
    assert len(indices) == 24429
    assert indices == list(range(indices[0], len(lines)))
    split = indices[7468] + 1
    inserted = [b'|0|........|||\n'] * wait
    for frame in range(7670, 7711):
        inserted[frame - 7470] = b'|0|.L......|||\n'
    for frame in range(7711, 7731):
        inserted[frame - 7470] = b'|0|R.......|||\n'
    for frame in range(7776, 7824):
        inserted[frame - 7470] = b'|0|.......A|||\n'
    return b''.join(lines[:split] + inserted + lines[split:])

if __name__ == '__main__':
    print(sha(SOURCE), hashlib.sha256(movie_bytes(512)).hexdigest())
