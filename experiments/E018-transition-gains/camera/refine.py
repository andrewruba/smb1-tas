#!/usr/bin/env python3
"""Refine four retained landing states with explicit force and coupled hop phases."""
import argparse
import hashlib
import json
from pathlib import Path
from common import HERE, TARGET, compress, pads, write_config

PARENTS = json.loads((HERE / 'refine-parents.json').read_text())


def seed(name):
    info = PARENTS[name]
    movie = HERE / info['movie']
    assert hashlib.sha256(movie.read_bytes()).hexdigest() == info['sha256']
    return movie


def generate(name):
    source = pads(seed(name))
    boost = PARENTS[name]['boost']
    trials = [dict(id='noop', edits=[])]
    for count in range(19):
        for hold in [1, 2, 3, 4]:
            for delta in [-1, 0, 1]:
                changes = {}
                for frame in range(7544, 7544 + count):
                    changes[frame] = 'R' + source[frame - 1][1:]
                for frame in range(boost + 2, boost + 10):
                    old = source[frame - 1]
                    changes[frame] = old[:7] + ('A' if frame < boost + 2 + hold else '.')
                start = boost + 28 + delta
                for frame in range(boost + 27, boost + 33):
                    old = source[frame - 1]
                    changes[frame] = old[:7] + ('A' if start <= frame < start + 3 else '.')
                if count == 0 and hold == 3 and delta == 0:
                    assert all(buttons == source[frame - 1] for frame, buttons in changes.items())
                trials.append(dict(id=f'c{count}-h{hold}-j{delta+1}', edits=compress(changes)))
    assert len(trials) == 229
    return dict(branch_frame=7543, end_frame=8000, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', choices=PARENTS, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_config(args.out, generate(args.seed))
