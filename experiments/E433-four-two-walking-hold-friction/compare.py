#!/usr/bin/env python3
"""Replay the fixed E433 walking-hold comparison and summarize live movement."""

import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
CONTROL = ROOT / 'experiments/E183-four-two-early-upper-side/candidates/extended-walking-hold.fm2'
ARCHIVE = ROOT / 'local/experiments/E183/fceux-deep-001/trace.csv'
REPLAY = ROOT / 'experiments/E105-eight-four-nearer-fish/verify.py'
EDIT, FIRST, BRIDGE, SHORE = 6946, 6944, 6982, 7054


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def variant_bytes():
    assert digest(CONTROL) == '0962b7a7d8d9747c5fc81310e47f93d136639fe55bb9ae01f71692bf42a9c5a3'
    rows = CONTROL.read_bytes().splitlines(keepends=True)
    inputs = [index for index, row in enumerate(rows) if row.startswith(b'|')]
    index = inputs[EDIT - 1]
    fields = rows[index].split(b'|')
    assert fields[2] == b'R.....B.'
    fields[2] = b'RL....B.'
    rows[index] = b'|'.join(fields)
    return b''.join(rows)


def read_trace(path):
    with path.open(newline='') as stream:
        return {int(row['frame']): row for row in csv.DictReader(stream)}


def replay(movie, destination, last):
    env = dict(os.environ, QT_QPA_PLATFORM='minimal', SDL_VIDEODRIVER='dummy')
    subprocess.run([sys.executable, '-B', str(REPLAY), '--movie', str(movie),
                    '--out', str(destination), '--start', str(FIRST), '--end', str(last)],
                   cwd=ROOT, env=env, check=True)


def observed(destination, movie, last):
    report = json.loads((destination / 'validation.json').read_text())
    assert (report['status'], report['start_frame'], report['end_frame']) == ('complete', FIRST, last)
    trace = destination / 'trace.csv'
    assert report['trace_sha256'] == digest(trace)
    assert report['hashes']['movie'] == digest(movie)
    rows = read_trace(trace)
    assert list(rows) == list(range(FIRST, last + 1))
    return rows


def state(row):
    number = {key: int(value) for key, value in row.items() if key != 'ram_hex'}
    assert number['x_sub'] % 16 == 0
    x = number['x_page'] * 256 + number['x']
    camera = number['camera_page'] * 256 + number['camera_x']
    ram = bytes.fromhex(row['ram_hex'])
    signed_raw = (number['speed'] + 128) % 256 - 128
    platform_support = [ram[0x16 + slot] for slot in range(6)
                        if ram[0x0f + slot] and 0x24 <= ram[0x16 + slot] <= 0x2c
                        and ram[0x3a2 + slot] < 128]
    return dict(x16=x * 16 + number['x_sub'] // 16, y=number['y'],
                y_page=number['y_high'], raw=signed_raw, cache=number['abs_speed'],
                force=number['force'], camera=camera, gap=x - camera, timer=number['side_timer'],
                facing=number['facing'], moving=number['moving'],
                friction=number['friction_hi'] * 256 + number['friction_lo'],
                running=ram[0x703], running_timer=ram[0x783], state=number['state'],
                world=number['world'], level=number['level'], engine=number['engine'],
                pointer=number['pointer'], entrance=number['entrance'], pad=number['saved_pad'],
                platform_support=platform_support)


def live(sample):
    return (sample['world'], sample['level'], sample['engine'], sample['y_page']) == (3, 1, 8, 1)


def compare(control, variant):
    pairs = {}
    for frame in control:
        base, changed = state(control[frame]), state(variant[frame])
        pairs[frame] = dict(control=base, variant=changed, delta_x16=changed['x16'] - base['x16'])
    return pairs


def score(pair):
    return pair['delta_x16'] > 0 and pair['variant']['gap'] >= 132 and live(pair['variant'])


def carry_summary(pairs):
    common = [frame for frame, pair in pairs.items() if all(live(pair[side]) for side in ('control', 'variant'))]
    events = {}
    for side in ('control', 'variant'):
        samples = {frame: pairs[frame][side] for frame in range(BRIDGE + 1, SHORE + 1)}
        events[side] = dict(
            second_strip_runoff=next((frame for frame, s in samples.items()
                                      if s['y'] == 112 and s['state'] != 0), None),
            first_platform_support=next((frame for frame, s in samples.items()
                                         if live(s) and s['platform_support']), None),
            first_live_shore_support=next((frame for frame, s in samples.items()
                                           if live(s) and s['x16'] >= 996 * 16 and s['y'] == 176 and s['state'] == 0), None))
    last_common = common[-1]
    contact_frames = {frame for changes in events.values() for frame in changes.values() if frame is not None}
    checkpoints = sorted(contact_frames | {7000, 7011, 7012, last_common, SHORE})
    carry = [pairs[frame] for frame in common if frame >= BRIDGE]
    return dict(last_common_live_frame=last_common, events=events,
                delta_x16_range=[min(pair['delta_x16'] for pair in carry), max(pair['delta_x16'] for pair in carry)],
                variant_gap_range=[min(pair['variant']['gap'] for pair in carry), max(pair['variant']['gap'] for pair in carry)],
                checkpoints={frame: pairs[frame] for frame in checkpoints})


def summarize(out):
    variant = out / 'extra-walking-update.fm2'
    assert variant.read_bytes() == variant_bytes()
    assert digest(ARCHIVE) == '4ec1afd823d2cedffa141e698f0be438f6bc558e6a3de9de294cebab416cf045'
    archived = read_trace(ARCHIVE)
    control = observed(out / 'control-bridge', CONTROL, BRIDGE)
    changed = observed(out / 'variant-bridge', variant, BRIDGE)
    assert all(control[frame] == archived[frame] for frame in control)
    assert all(control[frame] == changed[frame] for frame in range(FIRST, EDIT))
    pairs = compare(control, changed)
    gains = {frame: pair['delta_x16'] for frame, pair in pairs.items() if score(pair)}
    bridge_gain = score(pairs[BRIDGE]) and pairs[BRIDGE]['variant']['raw'] == 40
    evidence = dict(control_sha256=digest(CONTROL), variant_sha256=digest(variant),
                    control_archived_equal_frames=len(control), pre_edit_equal_frames=EDIT - FIRST,
                    checkpoints={frame: pairs[frame] for frame in (6945, EDIT, 6947, 6952, 6964, 6972, BRIDGE)},
                    live_gains_at_required_gap_x16=gains, bridge_gain=bridge_gain)
    control_shore = out / 'control-shore'
    variant_shore = out / 'variant-shore'
    retry = out / 'variant-shore-retry'
    carry_attempts = {}
    for run in (control_shore, variant_shore, retry):
        validation = run / 'validation.json'
        if validation.is_file():
            report = json.loads(validation.read_text())
            trace = run / 'trace.csv'
            carry_attempts[run.name] = dict(status=report['status'], frames=len(read_trace(trace)))
    evidence['carry_attempts'] = carry_attempts
    if (retry / 'complete.txt').is_file():
        variant_shore = retry
    if (control_shore / 'complete.txt').is_file() and (variant_shore / 'complete.txt').is_file():
        control_carry = observed(control_shore, CONTROL, SHORE)
        variant_carry = observed(variant_shore, variant, SHORE)
        assert all(control_carry[frame] == control[frame] for frame in control)
        assert all(variant_carry[frame] == changed[frame] for frame in changed)
        evidence['carry'] = carry_summary(compare(control_carry, variant_carry))
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--summarize', action='store_true', help='check existing replays without running FCEUX')
    args = parser.parse_args()
    out = args.out.resolve()
    if not args.summarize:
        out.mkdir(parents=True, exist_ok=False)
        variant = out / 'extra-walking-update.fm2'
        variant.write_bytes(variant_bytes())
        replay(CONTROL, out / 'control-bridge', BRIDGE)
        replay(variant, out / 'variant-bridge', BRIDGE)
        if summarize(out)['bridge_gain']:
            replay(CONTROL, out / 'control-shore', SHORE)
            replay(variant, out / 'variant-shore', SHORE)
    evidence = summarize(out)
    (out / 'evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')


if __name__ == '__main__':
    main()
