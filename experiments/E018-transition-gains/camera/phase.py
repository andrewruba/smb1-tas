#!/usr/bin/env python3
"""New 4-mod-8 force class, coupled to landing and wrong-warp braking."""
import argparse
from pathlib import Path
from common import RETIMED, TARGET, compress, pads, write_config

SEED = RETIMED


def generate():
    source = pads(SEED)
    assert source[7066] == 'R.....BA'
    trials = [dict(id='noop', edits=[])]
    for coast in range(32):
        for hold in [18, 19]:
            for brake in [7152, 7153]:
                for lr in [7156, 7157]:
                    for down in [7161, 7162, 7163]:
                        changes = {7067: '.' + source[7066][1:]}
                        # Rebuild the whole window: do not retain the seed's five coasts.
                        changes.update({frame: 'R.....B' + ('A' if frame < 7105 + hold else '.')
                                        for frame in range(7105, 7146)})
                        for frame in range(7110, 7110 + coast):
                            changes[frame] = '..' + changes[frame][2:]
                        changes.update({frame: '......B.' for frame in range(7146, 7177)})
                        changes.update({frame: '.L....B.' for frame in range(brake, lr)})
                        changes[lr] = 'RL....B.'
                        changes.update({frame: '..D...B.' for frame in range(down, down + 2)})
                        trials.append(dict(id=f'c{coast}-h{hold}-b{brake}-lr{lr}-d{down}',
                                           edits=compress(changes)))
    assert len(trials) == 769
    return dict(branch_frame=7066, end_frame=8000, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_config(args.out, generate())
