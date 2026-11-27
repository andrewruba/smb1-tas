#!/usr/bin/env python3
"""Generate finite elevated approaches to the second-room 8-4 pipe."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'local/experiments/E081/generated'
PARENT = ROOT / ('experiments/E044-upstream-paratroopa/recovery/candidates/'
                 'jump-16090-h6.fm2')
PARENT_SHA256 = '0b5ed75e1ef7592c3955883f1b06d2487a736ddc9fe693de20d264da10ffc538'
BASELINE_SHA256 = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
REFERENCE = 'experiments/E038-raised-pipe-input-beam/evidence/source-run.json'
REFERENCE_SHA256 = '03607296fc73bd0cc36be47ad19941f195387aed499099fbb6d7e545ce5f8ee6'
BRANCH, END = 16113, 16420
NEUTRAL, RUN, BRAKE, BOTH = '........', 'R.....B.', '.L....B.', 'RL......'
DOWN, MOVING_DOWN = '..D.....', 'R.D...B.'

APPROACHES = {
    'early': (16114, ()),
    'forward': (16115, (RUN,)),
    'reverse': (16115, (BRAKE,)),
    'lip': (16116, (BRAKE, NEUTRAL)),
}

WALLJUMPS = {
    'immediate-a': (16164, None, NEUTRAL),
    'immediate-lr': (16164, None, 'RL....B.'),
    'immediate-r': (16164, None, RUN),
    'delayed-idle': (16165, NEUTRAL, NEUTRAL),
    'delayed-left': (16165, BRAKE, NEUTRAL),
    'delayed-run': (16165, RUN, RUN),
}

CASTLE = {'0x075f': 7, '0x075c': 3, '0x0770': 1, '0x0772': 3,
          '0x074e': 3, '0x0750': 101}
ACTIVE = {**CASTLE, '0x000e': 8, '0x00b5': 1, '0x006d': 9}
WALL_GROUND = {**ACTIVE, '0x001d': 0, '0x00ce': 96,
               '0x0086': {'min': 115, 'max': 119}}
WALL_INTERIOR = {**WALL_GROUND, '0x0086': {'min': 116, 'max': 119}}
PIPE = {**ACTIVE, '0x000e': 3, '0x0751': 12, '0x00ce': 64,
        '0x0086': {'min': 132, 'max': 140}}
FISH = {**CASTLE, '0x000e': 8, '0x0751': 12, '0x006d': 12}


def masks(approach, approach_hold, walljump, wall_hold, restart, pulse_frame, pulse):
    approach_frame, prep = APPROACHES[approach]
    wall_frame, wait, launch = WALLJUMPS[walljump]
    pads = {frame: RUN if frame <= 16163 else NEUTRAL
            for frame in range(BRANCH + 1, 16186)}
    for frame, pad in enumerate(prep, BRANCH + 1):
        pads[frame] = pad
    for frame in range(approach_frame, approach_frame + approach_hold):
        pads[frame] = RUN[:-1] + 'A'

    if wait is not None:
        pads[16164] = wait
    for frame in range(wall_frame + restart, 16183):
        pads[frame] = BOTH if 16175 <= frame <= 16179 else RUN
    pads[wall_frame] = launch
    for frame in range(wall_frame, wall_frame + wall_hold):
        pads[frame] = pads[frame][:-1] + 'A'

    pads[pulse_frame] = pulse
    for frame in range(pulse_frame + 1, 16186):
        pads[frame] = DOWN
    return tuple(pads.values())


def edits(pads):
    frame = BRANCH + 1
    plan = []
    for pad, group in groupby(pads):
        length = sum(1 for _ in group)
        plan.append(dict(frame=frame, length=length, buttons=pad))
        frame += length
    return plan


def events():
    yield dict(id='wall_support_16163', kind='diagnostic', start_frame=16163,
               end_frame=16163, when=WALL_GROUND)
    yield dict(id='inner_wall_support', kind='diagnostic', start_frame=16163,
               end_frame=16164, when=WALL_INTERIOR)
    yield dict(id='two_update_support', kind='diagnostic', start_frame=16164,
               end_frame=16164, when=WALL_GROUND, previous=WALL_INTERIOR)
    yield dict(id='accepted_walljump', kind='diagnostic', start_frame=16164,
               end_frame=16165, previous=WALL_GROUND,
               when={**ACTIVE, '0x001d': 1, '0x009f': {'min': 251, 'max': 255}})
    yield dict(id='high_at_side_gate', kind='diagnostic', start_frame=16168,
               end_frame=16168,
               when={**ACTIVE, '0x00ce': {'min': 64, 'max': 71},
                     '0x0086': {'min': 115, 'max': 131}, '0x0490': 255})
    yield dict(id='airborne_approach_16182', kind='diagnostic',
               start_frame=16182, end_frame=16182,
               when={**ACTIVE, '0x001d': {'min': 1, 'max': 2},
                     '0x0086': {'min': 129, 'max': 140},
                     '0x00ce': {'min': 59, 'max': 68},
                     '0x009f': {'min': 0, 'max': 5}})
    yield dict(id='raised_top_support', kind='diagnostic', start_frame=16163,
               end_frame=16185,
               when={**ACTIVE, '0x001d': 0, '0x00ce': 64,
                     '0x0086': {'min': 116, 'max': 140}})
    yield dict(id='pipe_entry', kind='diagnostic', start_frame=16164,
               end_frame=16190, when=PIPE)
    yield dict(id='airborne_pipe_entry', kind='diagnostic', start_frame=16164,
               end_frame=16190, when=PIPE,
               previous={**ACTIVE, '0x001d': {'min': 1, 'max': 2}})
    yield dict(id='fish_room', kind='section', start_frame=16270, end_frame=END,
               when=FISH)


def config(approach):
    trials = []
    distinct = set()

    def add(approach_hold, walljump, wall_hold, restart, pulse_frame, pulse):
        pads = masks(approach, approach_hold, walljump, wall_hold, restart,
                     pulse_frame, pulse)
        assert pads not in distinct
        distinct.add(pads)
        pulse_name = 'd' if pulse == DOWN else 'rbd'
        trial_id = (f'{approach}-a{approach_hold}-{walljump}-h{wall_hold}'
                    f'-r{restart}-p{pulse_frame}-{pulse_name}')
        trials.append(dict(id=trial_id, edits=edits(pads)))

    for approach_hold, walljump, wall_hold, restart, pulse in product(
            (27, 30, 32), WALLJUMPS, (2, 3, 5, 6), (1, 2, 3),
            (DOWN, MOVING_DOWN)):
        add(approach_hold, walljump, wall_hold, restart, 16183, pulse)
    for approach_hold, walljump, pulse in product(
            (27, 30, 32), WALLJUMPS, (DOWN, MOVING_DOWN)):
        add(approach_hold, walljump, 5, 2, 16182, pulse)

    assert len(trials) == 468
    room_reference = dict(label='R000 raised-pipe next room', frame=16354,
                          kind='section', movie_sha256=BASELINE_SHA256,
                          evidence_path=REFERENCE, evidence_sha256=REFERENCE_SHA256)
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=list(events()), references={'fish_room': room_reference},
                continuations=[], trace_windows=[dict(start_frame=first, end_frame=last)
                                                for first, last in ((16162, 16165),
                                                                    (16168, 16169),
                                                                    (16182, 16184))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', choices=APPROACHES)
    parser.add_argument('--out-dir', type=Path, default=OUT)
    args = parser.parse_args()
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA256
    assert sha256((ROOT / REFERENCE).read_bytes()).hexdigest() == REFERENCE_SHA256

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in (args.batch,) if args.batch else APPROACHES:
        with (args.out_dir / f'elevated-{name}.json').open('x') as output:
            output.write(json.dumps(config(name), indent=2) + '\n')


if __name__ == '__main__':
    main()
