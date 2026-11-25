#!/usr/bin/env python3
"""Try one capped-speed acceleration to align the inherited velocity fraction."""
import argparse
import hashlib
import json
from pathlib import Path
from generate import SEED, SEED_SHA, TARGET


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest() == SEED_SHA
    trials = [dict(id='noop', edits=[])]
    for frame in range(12270, 12275):
        for name, mask in [('r', 'R.......'), ('rb', 'R.....B.')]:
            trials.append(dict(id=f'fraction-f{frame}-{name}',
                edits=[dict(frame=frame, length=1, buttons=mask)]))
    assert len(trials) == 11
    return dict(branch_frame=12269, end_frame=13250, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as file:
        file.write(json.dumps(generate(), indent=2) + '\n')
    print('11 entries')
