#!/usr/bin/env python3
"""Generate the predeclared E018 Stage B from retained controller-derived seeds."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from generate import ARM, ROOT, TARGET, compress


def generate(name):
    seeds = json.loads((ARM / 'stage-b-seeds.json').read_text())
    seed = seeds[name]
    movie = ROOT / seed['movie']
    assert hashlib.sha256(movie.read_bytes()).hexdigest() == seed['movie_sha256']
    assert seed['observed_gate']
    ground = seed['branch_frame']
    trials = [dict(id='noop', edits=[])]
    for count, facing, hold in itertools.product([1,2,3,4], ['R','LR'], [4,6,8,10,12,16]):
        prep = ground + count + 1
        hop = prep + 1
        last_left = max(hop + 8, hop + hold - 1)
        masks = {frame:'..D.....' for frame in range(ground+1,16601)}
        for frame in range(ground+1,prep):
            masks[frame] = '.L....B.'
        masks[prep] = 'R.......' if facing == 'R' else 'RL......'
        for frame in range(hop,hop+hold):
            masks[frame] = '.L.....A'
        for frame in range(hop+hold,last_left+1):
            masks[frame] = '.L......'
        trials.append(dict(id=f'{name}-b{count}-{facing}-h{hold}', edits=compress(masks)))
    assert len(trials) == 49
    return dict(branch_frame=ground, end_frame=16850, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', choices=['early-r','early-lr','late-r'], required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out', type=Path)
    group.add_argument('--check', action='store_true')
    args = parser.parse_args()
    config = generate(args.seed)
    if args.check:
        assert json.loads((ARM/f'stage-b-{args.seed}.json').read_text()) == config
        print(args.seed, 'exactly regenerates 49 entries; seed hash matches; no emulator invoked.')
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x') as file:
            json.dump(config,file,indent=2);file.write('\n')
        print('Wrote49 planned entries:',args.out)
