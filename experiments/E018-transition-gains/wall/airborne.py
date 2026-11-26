#!/usr/bin/env python3
"""841 explicit entries: walljump hold, run switch, and landing-frame pipe input."""
import argparse
import itertools
import json
from pathlib import Path
from common import pads, compress, TARGET
ENTRY_MASKS = {'D': '..D.....', 'RD': 'R.D.....', 'RBD': 'R.D...B.'}
def generate():
    original = pads()
    trials = [dict(id='noop', edits=[])]
    for hold, switch, down, entry in itertools.product(range(2, 9), range(16174, 16182), range(16181, 16186), ENTRY_MASKS):
        # Clear old A in the edited window, then overlay the fresh hold while
        # preserving baseline horizontal recovery through the selected RB switch.
        m = {f: original[f-1][:7] + '.' for f in range(16164, 16189)}
        for f in range(16164, 16164 + hold):
            m[f] = m[f][:7] + 'A'
        for f in range(switch, down):
            m[f] = 'R.....B.'
        m[down] = ENTRY_MASKS[entry]
        for f in range(down + 1, 16189):
            m[f] = '........'
        # switch<=down ensures even a16185 pulse overwrites inherited D16184.
        assert switch <= down and all(m[f][2] == '.' for f in range(16164, down))
        trials.append(dict(id=f'air-h{hold}-s{switch}-d{down}-{entry}', edits=compress(m)))
    assert len(trials) == 841
    return dict(branch_frame=16160, end_frame=16420, target=TARGET, trials=trials)
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    with args.out.open('x') as f:
        json.dump(generate(), f, indent=2)
        f.write('\n')
