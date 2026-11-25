#!/usr/bin/env python3
"""Adjust the later braking fraction while preserving the ledge departure."""
import argparse
import hashlib
import json
from pathlib import Path
from generate import SEED, SEED_SHA, TARGET


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest() == SEED_SHA
    trials = [dict(id='noop', edits=[])]
    for start in range(12300, 12311):
        for length in range(1, 4):
            for name, mask in [('l', '.L......'), ('lr', 'RL......'), ('r', 'R.......'), ('n', '........')]:
                trials.append(dict(id=f'late-s{start}-n{length}-{name}',
                    edits=[dict(frame=start, length=length, buttons=mask)]))
    assert len(trials) == 133
    return dict(branch_frame=12289, end_frame=13250, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as file:
        file.write(json.dumps(generate(), indent=2) + '\n')
    print('133 entries')
