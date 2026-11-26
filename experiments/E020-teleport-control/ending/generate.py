#!/usr/bin/env python3
"""Define two finite pole-input control families; never runs an emulator."""
import argparse
import json
from pathlib import Path

WINDOWS = {'one': (1287, 1289), 'eight': (14488, 14490)}


def buttons(bits):
    return (''.join(letter if bits & (1 << i) else '.'
                    for i, letter in enumerate('RLDU'))
            + '..' + ('B' if bits & 16 else '.')
            + ('A' if bits & 32 else '.'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('window', choices=WINDOWS)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    first, last = WINDOWS[args.window]
    trials = [{'id': 'noop', 'edits': []}]
    for frame in range(first, last + 1):
        for bits in range(64):
            trials.append({'id': f'pole-f{frame}-m{bits:02d}',
                           'edits': [{'frame': frame, 'length': 1,
                                      'buttons': buttons(bits)}]})
    config = {'branch_frame': first - 1, 'end_frame': first - 1 + 100,
              'trials': trials}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as output:
        output.write(json.dumps(config, indent=2) + '\n')
    print(json.dumps({'window': args.window, 'explicit_entries': len(trials),
                      'branch_frame': config['branch_frame'],
                      'end_frame': config['end_frame']}))


if __name__ == '__main__':
    main()
