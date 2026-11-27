#!/usr/bin/env python3
"""Generate the bounded final-stair descent screen for each pinned parent."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'local/experiments/E080/generated'
E047 = ROOT / 'experiments/E047-flag-moving-direction/candidates'
PARENTS = {
    'stock': (ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2',
              '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'),
    'phase': (E047 / 'phase-six-grab-right.fm2',
              'ca4132c42fbb83e5ea327ee9d523e0ba6cb10bdc4deb2648b0ec44c9e88e3a54'),
    'lead': (E047 / 'early-phase-four-grab-right.fm2',
             '7139965e7cb93b21e54b50b6564e998510848c4f53748298e360e41202b92620'),
}
BRANCH, EDIT_END, END = 1212, 1275, 1292
RUN = {'0x075f': 0, '0x075c': 0, '0x0770': 1, '0x0772': 3, '0x074e': 1,
       '0x006d': 12, '0x00b5': 1}


def parent_masks(name):
    path, expected = PARENTS[name]
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise SystemExit(f'Parent movie hash mismatch: {path}')
    return [line.split('|')[2] for line in data.decode().splitlines() if line.startswith('|')]


def config(name):
    masks = parent_masks(name)
    final_jumps = [(0, 0), *product(range(1226, 1245), (1, 2, 3, 5))]
    trials = []
    for first_hold, (takeoff, hold) in product((0, 1, 2, 3, 4, 6, 8), final_jumps):
        edits = []
        for frame in range(BRANCH + 1, EDIT_END + 1):
            pressed = frame <= BRANCH + first_hold or takeoff <= frame < takeoff + hold
            old = masks[frame - 1]
            new = old[:7] + ('A' if pressed else '.')
            if new != old:
                edits.append(dict(frame=frame, length=1, buttons=new))
        trials.append(dict(id=f'stair{first_hold}-j{takeoff}-h{hold}', edits=edits))
    assert len(trials) == 539
    definitions = [
        ('near_stair_support', 1226, 1245,
         {**RUN, '0x006d': 11, '0x000e': 8, '0x001d': 0, '0x00ce': {'min': 48, 'max': 80}}),
        ('flag_base_side', 1273, 1290,
         {**RUN, '0x000e': 8, '0x0086': {'min': 74, 'max': 96}, '0x0785': 16}),
        ('flag_grab', 1270, END, {**RUN, '0x000e': {'min': 4, 'max': 5}, '0x001d': 3}),
        ('engine_five', 1270, END, {**RUN, '0x000e': 5}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=key, kind='diagnostic', start_frame=first, end_frame=last,
                                 when=conditions) for key, first, last, conditions in definitions],
                references={}, continuations=[], watches={'flag_grab_y': '0x070f'},
                trace_windows=[dict(start_frame=1276, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('parent', choices=PARENTS)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f'stair-{args.parent}.json').open('x') as stream:
        stream.write(json.dumps(config(args.parent), indent=2) + '\n')
