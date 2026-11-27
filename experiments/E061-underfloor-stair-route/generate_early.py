#!/usr/bin/env python3
"""Freeze earlier airborne braking for the lower-stair first-contact gate."""
import argparse
import json
from pathlib import Path
from generate import generate as original_config

HERE = Path(__file__).resolve().parent


def generate():
    config = original_config()
    end = 12410
    trials = []
    for brake in [12274, 12276, 12278, 12280, 12282]:
        for length in [12, 14, 16, 18, 20, 22]:
            for approach in [12300, 12302, 12304, 12306, 12308]:
                if brake + length > approach:
                    continue
                edits = []
                if brake > 12274:
                    edits.append(dict(frame=12274, length=brake-12274, buttons='R.....B.'))
                edits.append(dict(frame=brake, length=length, buttons='.L....B.'))
                if approach > brake + length:
                    edits.append(dict(frame=brake+length, length=approach-brake-length, buttons='......B.'))
                edits.append(dict(frame=approach, length=end-approach+1, buttons='R.....B.'))
                trials.append(dict(id=f'left-{brake}-n{length}-r{approach}', edits=edits))
    config.update(end_frame=end, trials=trials,
        trace_windows=[dict(start_frame=12274, end_frame=end)],
        limits=dict(max_episodes=len(trials)+1,
                    max_emulated_frames=12273+(len(trials)+2)*(end-12273)))
    for milestone in config['milestones']:
        milestone['end_frame'] = end
    config['event_context']['max_snapshots'] = (len(trials)+1)*25
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    config = generate()
    text = json.dumps(config, indent=2) + '\n'
    path = HERE / 'early.json'
    if args.check:
        assert path.read_text() == text
    else:
        with path.open('x') as stream:
            stream.write(text)
    print(json.dumps(dict(controller_histories=len(config['trials']), limits=config['limits'], emulation=False)))


if __name__ == '__main__':
    main()
