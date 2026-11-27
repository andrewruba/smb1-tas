#!/usr/bin/env python3
"""Define a finite low staircase-contact family; never runs gameplay."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def generate():
    trials = []
    for mask, label in [('RL....B.', 'lr'), ('.L....B.', 'left')]:
        for brake in [12287, 12289, 12291, 12293, 12295]:
            for length in [4, 6, 8, 10]:
                for approach in [12312, 12314, 12316, 12318]:
                    edits = [dict(frame=12274, length=brake-12274, buttons='R.....B.'),
                             dict(frame=brake, length=length, buttons=mask),
                             dict(frame=brake+length, length=approach-brake-length, buttons='......B.'),
                             dict(frame=approach, length=12380-approach+1, buttons='R.....B.')]
                    trials.append(dict(id=f'{label}-{brake}-n{length}-r{approach}', edits=edits))
    common = {'0x075f': 7, '0x075c': 1, '0x0770': 1, '0x0772': 3,
              '0x000e': 8, '0x00b5': 1, '0x00ce': 192, '0x001d': 0,
              '0x006d': 12, '0x0747': 0}
    milestones = [dict(id='lower_stair_support', kind='diagnostic', start_frame=12290,
                       end_frame=12380, when={**common, '0x0086': {'min': 211, 'max': 255}}),
                  dict(id='penetrating_support', kind='diagnostic', start_frame=12290,
                       end_frame=12380, when={**common, '0x0086': {'min': 212, 'max': 255}}),
                  dict(id='bonk_ready_support', kind='diagnostic', start_frame=12290,
                       end_frame=12380, when={**common, '0x0086': {'min': 216, 'max': 255}}),
                  dict(id='inside_lower_stair', kind='diagnostic', start_frame=12290,
                       end_frame=12380, when={**common, '0x0086': {'min': 224, 'max': 255}},
                       previous={'0x00ce': 192, '0x001d': 0, '0x00b5': 1, '0x000e': 8})]
    return dict(schema_version=3, branch_frame=12273, end_frame=12380, trials=trials,
                milestones=milestones, references={}, continuations=[],
                limits=dict(max_episodes=161, max_emulated_frames=30000),
                trace_windows=[dict(start_frame=12274, end_frame=12380)],
                watches={'internal_counter': '0x9'},
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                    milestones=['lower_stair_support', 'penetrating_support', 'bonk_ready_support', 'inside_lower_stair'],
                    max_snapshots=4025))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = HERE / 'pilot.json'
    text = json.dumps(generate(), indent=2) + '\n'
    if args.check:
        assert path.read_text() == text
    else:
        with path.open('x') as stream:
            stream.write(text)
    print('160 explicit controller policies; generation only; no emulator.')


if __name__ == '__main__':
    main()
