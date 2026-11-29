#!/usr/bin/env python3
"""Run the fixed E267 stock NES controller comparisons."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / 'local/experiments'
OUT = LOCAL / 'E267'
DONOR = LOCAL / 'E028/flag-001/candidates'
ARCHIVE = LOCAL / 'E028/flag-observed-001/checkpoints.csv'
HARNESS = ROOT / 'scripts/try_inputs_v3.py'
VERIFY = ROOT / 'experiments/E105-eight-four-nearer-fish/verify.py'
LAST = 14514
NEUTRAL, LEFT, LEFT_B, RIGHT_B = '........', '.L......', '.L....B.', 'R.....B.'
SURFACE = {'0x075f': 7, '0x075c': 2, '0x0770': 1, '0x0772': 3, '0x0750': 33}
GUIDES = {'h04': (14470, 14494, 14479, 3367.9375, 66),
          'h08': (14466, 14500, 14478, 3357.9375, 27)}


def rows(path):
    with path.open(newline='') as stream:
        yield from csv.DictReader(stream)


def x_position(ram):
    return 256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256


def signed(value):
    return value - 256 if value >= 128 else value


def player(ram):
    return {'x': x_position(ram), 'y': ram[0xce], 'y_speed': signed(ram[0x9f]),
            'raw': signed(ram[0x57]), 'cache': ram[0x700], 'force': ram[0x705],
            'facing': ram[0x33], 'moving': ram[0x45], 'state': ram[0x1d],
            'collision': ram[0x490], 'engine': ram[0x0e], 'star_task': ram[0x746]}


def read_trace(folder):
    observed = {}
    for row in rows(folder / 'trace.csv'):
        observed.setdefault(row['episode_id'], {})[int(row['frame'])] = bytes.fromhex(row['ram_hex'])
    return observed


def edits(start, masks):
    grouped = []
    for frame, mask in enumerate(masks, start):
        if grouped and grouped[-1]['buttons'] == mask:
            grouped[-1]['length'] += 1
        else:
            grouped.append(dict(frame=frame, length=1, buttons=mask))
    return grouped


def config(branch, end, trials):
    return dict(schema_version=3, branch_frame=branch, end_frame=end, trials=trials,
                milestones=[dict(id='flag-contact', kind='diagnostic', start_frame=branch + 1,
                                 end_frame=LAST, when={**SURFACE, '0x000e': {'min': 4, 'max': 5},
                                                       '0x001d': 3}, previous={'0x000e': 8}),
                            dict(id='clock-conversion', kind='diagnostic', start_frame=branch + 1,
                                 end_frame=end, when={**SURFACE, '0x0746': 2})],
                references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=end)],
                event_context=dict(before_frames=0, after_frames=0, first_failure=False,
                                   milestones=['flag-contact'], max_snapshots=len(trials) + 1),
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 3) * (end - branch)))


def run_batch(name, movie, branch, end, changed):
    OUT.mkdir(parents=True, exist_ok=True)
    trials = [dict(id='archived-repeat', edits=[]), *changed]
    config_path = OUT / f'{name}.json'
    config_path.write_text(json.dumps(config(branch, end, trials), indent=2) + '\n')
    folder = OUT / name
    subprocess.run([sys.executable, '-B', str(HARNESS), '--config', str(config_path),
                    '--movie', str(movie), '--out', str(folder)], cwd=ROOT, check=True)
    return folder


def landing_sweep(guide):
    branch, landing, center, _, _ = GUIDES[guide]
    changed = []
    for first in range(center - 4, center + 5):
        masks = [NEUTRAL] * (first - branch - 1) + [LEFT] * (landing - first + 1)
        changed.append(dict(id=f'left-{first}', edits=edits(branch + 1, masks)))
    return run_batch(f'landing-{guide}', DONOR / f'jump-14441-{guide}.fm2', branch, LAST, changed)


def shelf(ram):
    game = (ram[0x75f], ram[0x75c], ram[0x770], ram[0x772], ram[0x750], ram[0x0e])
    return (game == (7, 2, 1, 3, 33, 8) and ram[0xb5] == 1 and ram[0x1d] == 0
            and ram[0xce] == 160 and 3412 <= x_position(ram) < 3414)


def landing_results(guide):
    branch, _, _, x, y = GUIDES[guide]
    trace = read_trace(OUT / f'landing-{guide}')
    control = trace['baseline']
    assert control == trace['archived-repeat']
    root = player(control[branch])
    assert (root['x'], root['y'], root['raw'], root['cache'], root['force'],
            root['facing'], root['moving']) == (x, y, 40, 40, 28, 2, 1)
    compared = 0
    for row in rows(ARCHIVE):
        if row['trial_id'] != f'jump-14441-{guide}' or int(row['frame']) not in control:
            continue
        frame = int(row['frame'])
        ram = control[frame]
        observed = (ram[0x6d], ram[0x86], ram[0x400], ram[0xce], ram[0x9f], ram[0x57],
                    ram[0x700], ram[0x705], ram[0x33], ram[0x45], ram[0x1d], ram[0x0e])
        assert observed == tuple(int(row[k]) for k in ('xpage', 'x', 'xsub', 'y', 'yspeed', 'speed',
                                                       'abs_speed', 'force', 'facing', 'moving',
                                                       'state', 'engine')), (guide, frame)
        compared += 1
    assert compared == LAST - branch + 1
    found = []
    seen = set()
    for episode, frames in trace.items():
        if not episode.startswith('left-'):
            continue
        contact = next((f for f, ram in frames.items() if shelf(ram)), None)
        if contact is None or (contact, frames[contact]) in seen:
            continue
        seen.add((contact, frames[contact]))
        found.append(dict(id=episode, frame=contact, **player(frames[contact])))
    found.sort(key=lambda pose: (abs(pose['raw']), pose['frame'], -pose['x'], pose['id']))
    selected = found if len(found) < 2 else [found[0], found[-1]]
    return dict(archived_frames_checked=compared, root=root, landings=found, selected=selected)


def follow_trial(guide, witness):
    branch = witness['frame']
    width = LAST - branch
    changed = {}
    for direction, first_mask in [('left', LEFT), ('left-b', LEFT_B), ('neutral', NEUTRAL)]:
        for hold in range(min(width, 6) + 1):
            for jump in [None, *range(hold, width)]:
                masks = [first_mask] * hold + [RIGHT_B] * (width - hold)
                if jump is not None:
                    masks[jump] = RIGHT_B[:-1] + 'A'
                key = tuple(masks)
                label = 'no-a' if jump is None else f'a{branch + 1 + jump}'
                changed.setdefault(key, dict(id=f'{direction}-{hold}-{label}', edits=edits(branch + 1, masks)))
    assert len(changed) <= 350
    movie = OUT / f'landing-{guide}/candidates' / f"{witness['id']}.fm2"
    return run_batch(f"follow-{guide}-{witness['id']}", movie, branch, LAST + 1,
                     list(changed.values()))


def follow_results(guide, witness):
    branch, trial = witness['frame'], witness['id']
    folder = OUT / f'follow-{guide}-{trial}'
    trace = read_trace(folder)
    landing = read_trace(OUT / f'landing-{guide}')[trial]
    assert trace['baseline'] == trace['archived-repeat']
    assert all(trace['baseline'][f] == ram for f, ram in landing.items() if branch <= f <= LAST)
    contacts = {}
    qualifying = []
    floor = []
    for episode, samples in trace.items():
        if episode in ('baseline', 'archived-repeat'):
            continue
        for frame, ram in samples.items():
            if frame == branch or frame > LAST:
                continue
            if ram[0x0e] == 8 and ram[0x1d] == 0 and ram[0xce] == 176 and ram[0xb5] == 1:
                floor.append(dict(frame=frame, id=episode, **player(ram)))
            if ram[0x0e] in (4, 5) and samples[frame - 1][0x0e] == 8:
                height = str(ram[0xce])
                contacts[height] = contacts.get(height, 0) + 1
                if (ram[0x0e], ram[0x45], samples[frame + 1][0x746]) == (5, 1, 2):
                    qualifying.append(dict(frame=frame, id=episode, **player(ram)))
    cache_leader = max(floor, key=lambda row: (row['cache'], -row['frame'], row['x']), default=None)
    return dict(changed_histories=len(trace) - 2, grab_heights=contacts, qualifying=qualifying,
                grounded_y176_histories=len({row['id'] for row in floor}),
                grounded_y176_samples=len(floor), highest_y176_cache=cache_leader,
                native=native_evidence(folder))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def native_evidence(folder):
    trace_hash = digest(folder / 'trace.csv')
    run = json.loads((folder / 'run.json').read_text())
    assert run['status'] == 'complete' and run['outputs_sha256']['trace.csv'] == trace_hash
    return dict(trace_sha256=trace_hash, **run['counters'])


def verify_witness(guide, witness):
    trial = witness['id']
    movie = HERE / f'candidates/{guide}-{trial}.fm2'
    folder = OUT / f'fceux-{guide}-{trial}'
    env = {**os.environ, 'QT_QPA_PLATFORM': 'minimal', 'SDL_VIDEODRIVER': 'dummy'}
    subprocess.run([sys.executable, '-B', str(VERIFY), '--movie', str(movie), '--out', str(folder),
                    '--start', str(GUIDES[guide][0]), '--end', str(LAST)],
                   cwd=ROOT, env=env, check=True)


def verify_evidence(guide, witness):
    trial = witness['id']
    folder = OUT / f'fceux-{guide}-{trial}'
    movie = HERE / f'candidates/{guide}-{trial}.fm2'
    embedded = OUT / f'landing-{guide}/candidates/{trial}.fm2'
    assert movie.read_bytes() == embedded.read_bytes()
    native = read_trace(OUT / f'landing-{guide}')[trial]
    trace = folder / 'trace.csv'
    replay = {int(row['frame']): bytes.fromhex(row['ram_hex']) for row in rows(trace)}
    assert replay == native, guide
    validation = json.loads((folder / 'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['trace_sha256'] == digest(trace)
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    assert validation['hashes']['emulator'] == runtime['fceux']['binary_sha256']
    assert validation['hashes']['rom'] == runtime['baseline']['rom_file_sha256']
    assert validation['hashes']['movie'] == digest(movie)
    return dict(movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie),
                trace_sha256=digest(trace), full_ram_frames=len(replay))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('landing', 'report', 'follow', 'verify', 'evidence'))
    parser.add_argument('--guide', choices=GUIDES)
    args = parser.parse_args()
    evidence = dict(e028_checkpoints_sha256=digest(ARCHIVE)) if args.stage == 'evidence' else {}
    for guide in ([args.guide] if args.guide else GUIDES):
        if args.stage == 'landing':
            landing_sweep(guide)
        info = landing_results(guide)
        if args.stage in ('landing', 'report', 'follow'):
            print(guide, json.dumps(info), flush=True)
        if args.stage == 'follow':
            for witness in info['selected']:
                follow_trial(guide, witness)
                print(guide, json.dumps(follow_results(guide, witness)), flush=True)
        if args.stage == 'verify':
            for witness in info['selected']:
                verify_witness(guide, witness)
                print(guide, json.dumps(verify_evidence(guide, witness)), flush=True)
        if args.stage == 'evidence':
            donor = DONOR / f'jump-14441-{guide}.fm2'
            evidence[guide] = {**info, 'donor_sha256': digest(donor),
                               'native': native_evidence(OUT / f'landing-{guide}'),
                               'continuations': [follow_results(guide, w) for w in info['selected']],
                               'pinned': [verify_evidence(guide, w) for w in info['selected']]}
    if args.stage == 'evidence':
        print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
