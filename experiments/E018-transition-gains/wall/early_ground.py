#!/usr/bin/env python3
"""8^4 first-grounded-frame masks; five batches totaling4101 explicit entries."""
import argparse
import itertools
import json
from pathlib import Path
from common import compress, TARGET, pads
MASKS = ['........', '.L......', 'R.......', 'RL......', '......B.', '.L....B.', 'R.....B.', 'RL....B.']
def generate(part):
    pads()  # Pin the parent even though all edited masks are explicit.
    assert 0 <= part < 5
    tuples = list(itertools.product(range(8), repeat=4))[part*900:(part+1)*900]
    trials = [dict(id='noop', edits=[])]
    for codes in tuples:
        m = {16175+i: MASKS[c] for i, c in enumerate(codes)}
        m[16179] = 'RL......'
        m.update({f: 'R.....B.' for f in range(16180, 16183)})
        m[16183] = '..D.....'
        m.update({f: '........' for f in range(16184, 16189)})
        trials.append(dict(id='early-' + '-'.join(map(str, codes)), edits=compress(m)))
    assert len(trials) == (901 if part < 4 else 497)
    return dict(branch_frame=16174, end_frame=16420, target=TARGET, trials=trials)
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--part', type=int, choices=range(5), required=True)
    args = p.parse_args()
    with args.out.open('x') as f:
        json.dump(generate(args.part), f, indent=2)
        f.write('\n')
