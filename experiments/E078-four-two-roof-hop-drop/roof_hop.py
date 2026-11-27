#!/usr/bin/env python3
"""Define a roof hop that can carry downward speed beyond the 4-2 roof."""

import hashlib
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'local/experiments/E078/generated'
PARENT = ROOT / ('experiments/E017-acceleration-physics/camera/candidates/'
                 'coast-nine-frame-retimed.fm2')
PARENT_SHA = 'd813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d'
BRANCH, END = 7598, 7668
RUN, LEFT = 'R.....B.', '.L....B.'
NEUTRAL = '........'
PREP = {'run': RUN, 'left': LEFT, 'both': 'RL......'}
WARP_ROOM = {'0x075f': 3, '0x075c': 1, '0x0770': 1, '0x0772': 3,
             '0x000e': 8, '0x074e': 1, '0x0750': 47, '0x0751': 0,
             '0x06d6': 6, '0x006d': 3, '0x00b5': 1}


def policy(takeoff, hold, prep, brake_delay):
    prep_frame = takeoff - 1
    brake_frame = takeoff + brake_delay
    pad_schedule = [(BRANCH + 1, RUN)]
    if prep != 'run':
        pad_schedule.append((prep_frame, PREP[prep]))
    pad_schedule.append((takeoff, '.......A'))
    release = takeoff + hold
    if release < brake_frame:
        pad_schedule.append((release, NEUTRAL))
    if brake_frame < release:
        pad_schedule.append((brake_frame, '.L....BA'))
    pad_schedule.append((max(release, brake_frame), LEFT))
    return [dict(frame=start, length=stop - start, buttons=mask)
            for (start, mask), (stop, _) in zip(pad_schedule, pad_schedule[1:] + [(END + 1, '')])]


def config(prep):
    trials = [dict(id=f'{prep}-j{jump}-h{hold}-b{delay}',
                   edits=policy(jump, hold, prep, delay))
              for jump, hold, delay in product(range(7604, 7618), range(1, 4), range(1, 19))]
    assert len(trials) == 756
    air = {'0x001d': {'min': 1, 'max': 2}, '0x009f': {'min': 0, 'max': 4}}
    definitions = {
        'past_roof_edge': {**air, '0x0086': {'min': 189, 'max': 209},
                           '0x00ce': {'min': 33, 'max': 39}},
        'under_roof_edge': {**air, '0x0086': {'min': 170, 'max': 209},
                            '0x00ce': {'min': 56, 'max': 63}},
        'right_pipe_support': {'0x001d': 0, '0x0086': {'min': 148, 'max': 191}, '0x00ce': 128},
        'lower_support': {'0x001d': 0, '0x0086': {'min': 115, 'max': 222},
                          '0x00ce': {'min': 144, 'max': 192}},
    }
    milestones = [dict(id=name, kind='diagnostic', start_frame=7620, end_frame=END,
                       when={**WARP_ROOM, **conditions}) for name, conditions in definitions.items()]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == '__main__':
    if hashlib.sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise SystemExit('Retimed E017 movie SHA-256 mismatch')
    OUT.mkdir(parents=True, exist_ok=True)
    for prep in PREP:
        with (OUT / f'roof-hop-{prep}.json').open('x') as output:
            output.write(json.dumps(config(prep), indent=2) + '\n')
    print('Defined 2268 edited controller histories')
