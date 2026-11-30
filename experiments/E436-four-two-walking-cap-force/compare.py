#!/usr/bin/env python3
"""Replay five fixed 4-2 controller histories and compare subpixel movement."""

import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
CONTROL = ROOT / 'experiments/E433-four-two-walking-hold-friction/candidates/extra-walking-update.fm2'
PREFIX = ROOT / 'local/experiments/E183/fceux-deep-001/trace.csv'
SUFFIX = ROOT / 'local/experiments/E433/replay-001/variant-shore-retry/trace.csv'
OBSERVER = ROOT / 'experiments/E105-eight-four-nearer-fish/verify.py'
FIRST, BRIDGE, LAST = 6919, 6982, 7054
EXPECTED = {
    CONTROL: '64c6e3803f029d381a17537f611f9524df7eb68775c8c1ca8c12eb0c1df3ee66',
    PREFIX: '4ec1afd823d2cedffa141e698f0be438f6bc558e6a3de9de294cebab416cf045',
    SUFFIX: 'a1e8078002605e296b54568a785f3194333b69eaad3809d20d8475b36556baf9',
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def variants():
    jump = {
        6950: (b'R.....B.', b'.L....B.'),
        6951: (b'R.....B.', b'R.....BA'),
        6952: (b'R.....BA', b'R.....B.'),
    }
    coast3 = {frame: (b'R.....B.', b'......B.') for frame in range(6922, 6925)}
    coast6 = {frame: (b'R.....B.', b'......B.') for frame in range(6919, 6925)}
    return {
        'three-coasts': coast3,
        'six-coasts': coast6,
        'earlier-jump': jump,
        'three-coasts-earlier-jump': coast3 | jump,
        'six-coasts-earlier-jump': coast6 | jump,
    }


def movie_bytes(edits):
    rows = CONTROL.read_bytes().splitlines(keepends=True)
    input_rows = [index for index, row in enumerate(rows) if row.startswith(b'|')]
    for frame, (old_pad, new_pad) in edits.items():
        index = input_rows[frame - 1]
        parts = rows[index].split(b'|')
        assert parts[2] == old_pad, frame
        parts[2] = new_pad
        rows[index] = b'|'.join(parts)
    return b''.join(rows)


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    for name, edits in variants().items():
        movie = out / f'{name}.fm2'
        data = movie_bytes(edits)
        if movie.is_file():
            assert movie.read_bytes() == data
        else:
            movie.write_bytes(data)


def replay(out, name, folder):
    assert name in variants(), name
    env = dict(os.environ, QT_QPA_PLATFORM='minimal', SDL_VIDEODRIVER='dummy')
    subprocess.run([sys.executable, '-B', str(OBSERVER), '--movie', str(out / f'{name}.fm2'),
                    '--out', str(out / folder), '--start', str(FIRST), '--end', str(LAST)],
                   cwd=ROOT, env=env, check=True)


def read_trace(path):
    with path.open(newline='') as stream:
        return {int(row['frame']): row for row in csv.DictReader(stream)}


def state(row):
    n = {key: int(value) for key, value in row.items() if key != 'ram_hex'}
    ram = bytes.fromhex(row['ram_hex'])
    assert len(ram) == 2048 and n['x_sub'] % 16 == 0
    x = n['x_page'] * 256 + n['x']
    camera = n['camera_page'] * 256 + n['camera_x']
    lift = any(ram[0x0f + slot] and 0x24 <= ram[0x16 + slot] <= 0x2c
               and ram[0x3a2 + slot] < 128 for slot in range(6))
    return dict(x16=x * 16 + n['x_sub'] // 16, y=n['y'], camera=camera, gap=x - camera,
                raw=(n['speed'] + 128) % 256 - 128, cache=n['abs_speed'], force=n['force'],
                facing=n['facing'], timer=n['side_timer'], state=n['state'], lift=lift,
                live=(n['world'], n['level'], n['engine'], n['y_high']) == (3, 1, 8, 1))


def events(samples):
    return dict(second_strip_support=next((f for f in range(6970, BRIDGE + 1)
                                          if (samples[f]['y'], samples[f]['state']) == (112, 0)), None),
                second_strip_runoff=next((f for f in range(BRIDGE + 1, LAST + 1)
                                         if samples[f]['y'] == 112 and samples[f]['state'] != 0), None),
                moving_lift_support=next((f for f, sample in samples.items()
                                          if f > BRIDGE and sample['live'] and sample['lift']), None),
                first_far_shore_support=next((f for f, sample in samples.items()
                                              if sample['live'] and sample['x16'] >= 996 * 16
                                              and (sample['y'], sample['state']) == (176, 0)), None))


def contact_samples(path, second_strip_support):
    with path.open(newline='') as stream:
        hooks = list(csv.DictReader(stream))
    sites = [(6924, 'impede'), (6925, 'impede'), (second_strip_support, 'ground_land')]
    contact = []
    for frame, site in sites:
        row = next(row for row in hooks if int(row['frame']) == frame and row['site'] == site)
        fields = {key: int(row[key]) for key in ('frame', 'cpu_a', 's0', 's1', 's4', 'y', 'speed', 'force')}
        contact.append(dict(site=site, **fields))
    return contact


def summarize(out):
    prefix, suffix = read_trace(PREFIX), read_trace(SUFFIX)
    assert [prefix[f] for f in (6944, 6945)] == [suffix[f] for f in (6944, 6945)]
    control_rows = {f: (prefix if f <= 6945 else suffix)[f] for f in range(FIRST, LAST + 1)}
    control = {frame: state(row) for frame, row in control_rows.items()}
    checkpoints = (6924, 6925, 6947, 6951, 6964, 6971, 6972, BRIDGE, 7012, LAST)
    evidence = dict(control_movie_sha256=digest(CONTROL), control_prefix_sha256=digest(PREFIX),
                    control_suffix_sha256=digest(SUFFIX), control_events=events(control),
                    control_checkpoints={f: control[f] for f in checkpoints}, variants={})
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    for name, edits in variants().items():
        movie = out / f'{name}.fm2'
        assert movie.read_bytes() == movie_bytes(edits)
        run = out / name
        retry = out / f'{name}-retry'
        if (retry / 'complete.txt').is_file():
            run = retry
        validation = json.loads((run / 'validation.json').read_text())
        trace = run / 'trace.csv'
        rows = read_trace(trace)
        assert (validation['status'], validation['start_frame'], validation['end_frame']) == ('complete', FIRST, LAST)
        assert validation['trace_sha256'] == digest(trace)
        assert validation['hashes']['movie'] == digest(movie)
        assert validation['hashes']['rom'] == runtime['baseline']['rom_file_sha256']
        assert validation['hashes']['emulator'] == runtime['fceux']['binary_sha256']
        assert list(rows) == list(control_rows)
        first_edit = min(edits)
        assert all(rows[f] == control_rows[f] for f in range(FIRST, first_edit))
        states = {f: state(row) for f, row in rows.items()}
        delta = {f: sample['x16'] - control[f]['x16'] for f, sample in states.items()}
        qualifying = [f for f, sample in states.items() if sample['live'] and sample['gap'] >= 132 and delta[f] > 0]
        carry = [f for f in range(BRIDGE, LAST + 1) if states[f]['live'] and control[f]['live']]
        observed_events = events(states)
        evidence['variants'][name] = dict(
            movie_sha256=digest(movie), trace_sha256=digest(trace), samples=len(rows),
            identical_pre_edit_samples=first_edit - FIRST, events=observed_events,
            contact_samples=contact_samples(run / 'hooks.csv', observed_events['second_strip_support']),
            qualifying_gain_samples=len(qualifying), first_qualifying_gain=next(iter(qualifying), None),
            last_common_live_frame=carry[-1] if carry else None,
            carry_delta_x16_range=[min(delta[f] for f in carry), max(delta[f] for f in carry)] if carry else None,
            carry_gap_range=[min(states[f]['gap'] for f in carry), max(states[f]['gap'] for f in carry)] if carry else None,
            checkpoints={f: dict(states[f], delta_x16=delta[f]) for f in checkpoints})
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('export', 'replay', 'report'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--variant', choices=variants())
    parser.add_argument('--retry', action='store_true')
    args = parser.parse_args()
    if args.retry and (args.action != 'replay' or not args.variant):
        parser.error('--retry requires replay and one --variant')
    out = args.out.resolve()
    for path, expected in EXPECTED.items():
        assert digest(path) == expected, path
    if args.action == 'export':
        export(out)
    elif args.action == 'replay':
        names = [args.variant] if args.variant else variants()
        for name in names:
            replay(out, name, f'{name}-retry' if args.retry else name)
    else:
        print(json.dumps(summarize(out), indent=2))


if __name__ == '__main__':
    main()
