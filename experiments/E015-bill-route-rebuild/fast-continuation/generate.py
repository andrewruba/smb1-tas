#!/usr/bin/env python3
"""Repair the precise late landing without touching the cannon/Bill prefix."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = HERE.parent / 'speed/candidates/fast-cannon-approach.fm2'
SEED_SHA = 'd6a4fc5e22d8dca8dce9c9eb9447b2316a3a0f499031b0a6b0945af1292bba37'
TARGET = {'0x075f': 7, '0x075c': 2, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 1, '0x0750': 33, '0x0751': 8}


def compress(masks):
    result = []
    for frame, buttons in sorted(masks.items()):
        if result and result[-1]['buttons'] == buttons and result[-1]['frame'] + result[-1]['length'] == frame:
            result[-1]['length'] += 1
        else:
            result.append(dict(frame=frame, length=1, buttons=buttons))
    return result


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest() == SEED_SHA
    trials = [dict(id='noop', edits=[])]
    for start in range(12272, 12279):
        for length in range(1, 5):
            for both in [12287, 12288, 12289, 0]:
                masks = {frame: '........' for frame in range(12272, 12290)}
                for frame in range(start, start + length):
                    masks[frame] = '.L......'
                if both:
                    masks[both] = 'RL......'
                trials.append(dict(id=f'brake-s{start}-n{length}-both{both}', edits=compress(masks)))
    assert len(trials) == 113
    return dict(branch_frame=12271, end_frame=13250, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as file:
        file.write(json.dumps(generate(), indent=2) + '\n')
    print('113 entries')
