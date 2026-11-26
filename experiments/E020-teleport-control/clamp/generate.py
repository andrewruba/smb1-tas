#!/usr/bin/env python3
"""Define finite post-teleport controls; does not launch an emulator."""
import argparse
import json
from pathlib import Path

BRANCHES = {
    'facing3-low': 7499,
    'facing3-high': 7497,
    'facing0-low': 7503,
    'facing0-high': 7522,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('parent', choices=BRANCHES)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    branch = BRANCHES[args.parent]
    end = branch + 90
    trials = [{'id': 'inherited-noop', 'edits': []}]
    for bits in range(64):
        mask = ''.join(char if bits & (1 << i) else '.' for i, char in enumerate('RLDU'))
        mask += '..' + ('B' if bits & 16 else '.') + ('A' if bits & 32 else '.')
        trials.append({'id': f'mask-{bits:02d}', 'edits': [
            {'frame': branch + 1, 'length': 1, 'buttons': mask},
            {'frame': branch + 2, 'length': 89, 'buttons': '........'},
        ]})
    trials.append({'id': 'pause-45-resume', 'edits': [
        {'frame': branch + 1, 'length': 1, 'buttons': '....T...'},
        {'frame': branch + 2, 'length': 44, 'buttons': '........'},
        {'frame': branch + 46, 'length': 1, 'buttons': '....T...'},
        {'frame': branch + 47, 'length': 44, 'buttons': '........'},
    ]})
    config = {'branch_frame': branch, 'end_frame': end, 'trials': trials}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as output:
        output.write(json.dumps(config, indent=2) + '\n')
    print(f'{args.parent}: {len(trials)} explicit entries; branch {branch}; horizon {end}')


if __name__ == '__main__':
    main()
