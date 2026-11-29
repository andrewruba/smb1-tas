#!/usr/bin/env python3
"""Compare the committed E268 stock NES controller returns."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / 'local/experiments'
OUT = LOCAL / 'E268'
E267 = ROOT / 'experiments/E267-eight-three-slow-lip'
sys.path.insert(0, str(E267))
import search as lip

LAST = 14658
APPROACH_LEFT, APPROACH_RIGHT = 3408, 3414
PINNED_SEARCH = '53fe5b1'
GUIDES = {
    'h04': (14494, E267 / 'candidates/h04-left-14479.fm2', 'left-14479'),
    'h08': (14500, E267 / 'candidates/h08-left-14478.fm2', 'left-14478'),
}


def config(branch, end, trials):
    definition = lip.config(branch, end, trials)
    definition['milestones'][0]['end_frame'] = LAST
    return definition


def run_batch(name, movie, branch, end, changed, controls=()):
    OUT.mkdir(parents=True, exist_ok=True)
    trials = [dict(id='archived-repeat', edits=[]), *controls, *changed]
    config_path = OUT / f'{name}.json'
    config_path.write_text(json.dumps(config(branch, end, trials), indent=2) + '\n')
    subprocess.run([sys.executable, '-B', str(lip.HARNESS), '--config', str(config_path),
                    '--movie', str(movie), '--out', str(OUT / name)], cwd=ROOT, check=True)


def coast_choices(guide, direction, hold):
    phase = (hold - 7 + 2 * direction + list(GUIDES).index(guide)) % 4
    # A no-coast comparator at every length, complementary nonzero coasts,
    # and a denser sample of the shorter retreats under the 300-trial cap.
    coasts = [0, 1 + phase]
    if hold < 22:
        coasts.append(1 + (phase + 1) % 4)
    return sorted(coasts)


def retreat_trial(branch, button, hold, coast, trial_id):
    masks = [button] * hold + [lip.NEUTRAL] * coast
    masks.extend([lip.RIGHT_B] * (LAST - branch - len(masks)))
    return dict(id=trial_id, edits=lip.edits(branch + 1, masks))


def scout(guide):
    branch, movie, _ = GUIDES[guide]
    changed = []
    for direction, (label, button) in enumerate([('l', lip.LEFT), ('lb', lip.LEFT_B)]):
        for hold in range(7, 37):
            for coast in coast_choices(guide, direction, hold):
                changed.append(retreat_trial(branch, button, hold, coast, f'{label}{hold}-n{coast}'))
    assert len(changed) == 150
    control = retreat_trial(branch, lip.LEFT_B, 6, 0, 'e267-six')
    run_batch(f'scout-{guide}', movie, branch, LAST + 1, changed, controls=[control])


def live_floor(ram):
    return (ram[0x0e], ram[0x1d], ram[0xce], ram[0xb5], ram[0x75f], ram[0x75c]) == (8, 0, 176, 1, 7, 2)


def return_window(samples, floor):
    approach = []
    stop = None
    left_band = False
    for frame in range(floor, LAST + 1):
        ram = samples[frame]
        if ram[0x0e] != 8:
            break
        if not live_floor(ram):
            continue
        pose = lip.player(ram)
        if pose['x'] >= APPROACH_RIGHT and approach:
            left_band = True
            break
        if not APPROACH_LEFT <= pose['x'] < APPROACH_RIGHT:
            continue
        if pose['raw'] > 0:
            approach.append(dict(frame=frame, **pose))
        elif approach and pose['moving'] == 1 and not pose['collision'] & 1:
            stop = frame
            break
    if not approach:
        return None
    first = approach[0]['frame']
    leader = max(approach, key=lambda pose: (pose['raw'], pose['x'], -pose['frame']))
    anchor = first if stop is None else stop
    if left_band:
        launches = [min(pose['frame'] + 1, LAST) for pose in approach if pose['frame'] < LAST]
    else:
        launches = list(range(max(floor + 1, anchor - 9), min(LAST, anchor + 10) + 1))
    return dict(first=first, last=approach[-1]['frame'], side_stop=stop,
                leader=leader, launches=launches)


def read_scout(guide):
    branch, _, _ = GUIDES[guide]
    trace = lip.read_trace(OUT / f'scout-{guide}')
    assert trace['baseline'] == trace['archived-repeat']
    previous = lip.read_trace(lip.OUT / f"follow-{guide}-{GUIDES[guide][2]}")['left-b-6-no-a']
    assert all(trace['e267-six'][f] == ram for f, ram in previous.items() if f <= lip.LAST)
    records = []
    for episode, samples in trace.items():
        if episode in ('baseline', 'archived-repeat', 'e267-six'):
            continue
        floor = [(f, lip.player(ram)) for f, ram in samples.items() if f > branch and live_floor(ram)]
        if floor:
            first, pose = floor[0]
            records.append(dict(id=episode, first_floor=first, floor=pose,
                                return_window=return_window(samples, first)))
    return trace, sorted(records, key=lambda item: (item['first_floor'], item['id']))


def select(records):
    eligible = [r for r in records if r['return_window'] and r['return_window']['launches']]
    ranked = sorted(eligible, key=lambda r: (
        -r['return_window']['leader']['raw'], r['return_window']['leader']['frame'], r['id']))
    chosen = []
    phases = set()
    for order, target in ((eligible, 2), (ranked, 4)):
        for r in order:
            if len(chosen) == target:
                break
            lead = r['return_window']['leader']
            phase = (lead['x'], lead['raw'], lead['force'])
            if phase not in phases:
                phases.add(phase)
                chosen.append(r)
    for _ in range(2):
        pool = [r for r in ranked if r not in chosen]
        if not pool:
            break

        def diversity(record):
            pose = record['return_window']['leader']
            force = pose['force']
            force_gap = min(min((force - old) % 256, (old - force) % 256) for _, _, old in phases)
            return pose['raw'] >= 25, force_gap, pose['raw']

        for r in sorted(pool, key=diversity, reverse=True):
            lead = r['return_window']['leader']
            phase = (lead['x'], lead['raw'], lead['force'])
            if phase not in phases:
                phases.add(phase)
                chosen.append(r)
                break
    return chosen


def follow_folder(guide, record):
    return OUT / f"follow-{guide}-{record['id']}"


def follow(guide, record):
    starts = record['return_window']['launches']
    movie = OUT / f"scout-{guide}/candidates/{record['id']}.fm2"
    masks = [line.split('|')[2] for line in movie.read_text().splitlines() if line.startswith('|')]
    changed = []
    for frame in starts:
        for hold in (1, 3):
            pad = [mask[:-1] + 'A' for mask in masks[frame - 1:frame + hold - 1]]
            changed.append(dict(id=f'a{frame}-h{hold}', edits=lip.edits(frame, pad)))
    assert len(changed) <= 40
    run_batch(follow_folder(guide, record).name, movie, starts[0] - 1, LAST + 3, changed)


def flag_contacts(trace):
    contacts = []
    for episode, samples in trace.items():
        if episode in ('baseline', 'archived-repeat', 'e267-six'):
            continue
        for frame, ram in samples.items():
            before = samples.get(frame - 1)
            if (frame > LAST or before is None or before[0x0e] != 8
                    or ram[0x0e] not in (4, 5) or ram[0x1d] != 3):
                continue
            following = samples[frame + 1]
            contacts.append(dict(id=episode, frame=frame, **lip.player(ram),
                                 rising=ram[0xce] < before[0xce],
                                 clock=int(''.join(map(str, ram[0x7f8:0x7fb]))),
                                 next_collision=following[0x490], next_task=following[0x746]))
            break
    return contacts


def summarize_contacts(contacts):
    heights = Counter(contact['y'] for contact in contacts)
    direct = [r for r in contacts if r['engine'] == 5 and r['rising'] and 165 <= r['y'] <= 167]
    skips = [r for r in contacts if r['engine'] == 5 and r['next_task'] == 2 and not r['next_collision'] & 1]
    leader = max(contacts, key=contact_rank, default=None)
    return dict(count=len(contacts), heights=dict(sorted(heights.items())), direct=direct,
                skips=skips, leader=leader)


def contact_rank(contact):
    skip = contact['engine'] == 5 and contact['next_task'] == 2 and not contact['next_collision'] & 1
    direct = contact['engine'] == 5 and contact['rising'] and 165 <= contact['y'] <= 167
    return skip, direct, contact['y'], contact['moving'] == 1, -contact['frame'], contact['id']


def follow_info(guide, record, scout_trace):
    folder = follow_folder(guide, record)
    trace = lip.read_trace(folder)
    control = trace['baseline']
    assert control == trace['archived-repeat']
    parent = scout_trace[record['id']]
    assert all(parent[f] == control[f] for f in control if f in parent)
    return dict(root=record, changed_histories=len(trace) - 2, contacts=summarize_contacts(flag_contacts(trace)),
                native=lip.native_evidence(folder))


def scout_info(guide, trace, records):
    eligible = [r for r in records if r['return_window']]
    returns = [r['return_window']['leader'] for r in eligible]
    first = min(r['first_floor'] for r in records)
    report = dict(changed_histories=len(trace) - 3, grounded_histories=len(records),
                  first_floor=first, first_floor_histories=sum(r['first_floor'] == first for r in records),
                  first_floor_witnesses=[r for r in records if r['first_floor'] == first][:3],
                  approaches=len(eligible), running_approaches=sum(r['raw'] >= 25 for r in returns),
                  return_raw_range=[min(r['raw'] for r in returns), max(r['raw'] for r in returns)],
                  return_frame_range=[min(r['return_window']['first'] for r in eligible),
                                      max(r['return_window']['last'] for r in eligible)],
                  contacts=summarize_contacts(flag_contacts(trace)),
                  native=lip.native_evidence(OUT / f'scout-{guide}'))
    if guide == 'h04':
        report['prediction'] = next(r for r in records if r['id'] == 'lb9-n0')
        witness = trace['lb9-n0']
        report['no_grab_clock_after_update'] = {
            f: dict(clock=int(''.join(map(str, witness[f][0x7f8:0x7fb]))), countdown=witness[f][0x787])
            for f in (14513, 14514, 14537, 14538, 14657, 14658)
        }
        assert all(witness[f][0x0e] == 8 for f in report['no_grab_clock_after_update'])
    return report


def pinned_report(source, episode, first, last, label, run, ending=False):
    source_movie = source / f'candidates/{episode}.fm2'
    candidate = HERE / f'candidates/{label}.fm2'
    folder = OUT / f'fceux-{label}'
    if run:
        candidate.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_movie, candidate)
        env = {**os.environ, 'QT_QPA_PLATFORM': 'minimal', 'SDL_VIDEODRIVER': 'dummy'}
        subprocess.run([sys.executable, '-B', str(lip.VERIFY), '--movie', str(candidate), '--out', str(folder),
                        '--start', str(first), '--end', str(last)], cwd=ROOT, env=env, check=True)
    assert candidate.read_bytes() == source_movie.read_bytes()
    completed = json.loads((folder / 'validation.json').read_text())
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    trace = folder / 'trace.csv'
    native = lip.read_trace(source)[episode]
    replay = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in lip.rows(trace)}
    assert completed['status'] == 'complete' and completed['trace_sha256'] == lip.digest(trace)
    assert completed['hashes']['emulator'] == runtime['fceux']['binary_sha256']
    assert completed['hashes']['rom'] == runtime['baseline']['rom_file_sha256']
    assert completed['hashes']['movie'] == lip.digest(candidate)
    overlap = native.keys() & replay.keys()
    assert overlap and all(native[f] == replay[f] for f in overlap)
    report = dict(source=str(source.relative_to(OUT)), episode=episode,
                  movie=str(candidate.relative_to(HERE)), movie_sha256=lip.digest(candidate),
                  trace_sha256=lip.digest(trace), full_ram_frames=len(overlap))
    if ending:
        tasks = {f'task{task}': next((f for f, r in replay.items() if r[0x746] == task), None)
                 for task in (2, 3, 4, 5)}
        clock = replay.get(tasks['task2'])
        next_playable = next((f for f, r in replay.items()
                              if (r[0x75f], r[0x75c], r[0x770], r[0x772], r[0x0e]) == (7, 3, 1, 3, 8)), None)
        contact = summarize_contacts(flag_contacts({episode: replay}))['leader']
        assert contact is not None
        report.update(tasks, contact=contact, next_playable=next_playable,
                      ending_clock=int(''.join(map(str, clock[0x7f8:0x7fb]))) if clock else None,
                      fireworks=max(0, lip.signed(clock[0x6d7])) if clock else None)
    return report


def floor_check(run):
    return pinned_report(OUT / 'scout-h04', 'lb9-n0', GUIDES['h04'][0], 14540, 'earlier-floor', run)


def contact_check(arms, run):
    options = [(guide, arm) for guide, data in arms.items() for arm in data if arm['contacts']['leader']]
    guide, arm = max(options, key=lambda option: contact_rank(option[1]['contacts']['leader']))
    root = arm['root']
    contact = arm['contacts']['leader']
    folder = follow_folder(guide, root)
    report = pinned_report(folder, contact['id'], root['return_window']['launches'][0] - 1,
                           15500, 'return-contact', run, ending=True)
    launch, hold = contact['id'].split('-')
    first = int(launch[1:])
    samples = lip.read_trace(folder)
    report['launch_comparison'] = {
        episode: [dict(frame=f, **lip.player(samples[episode][f])) for f in range(first - 1, first + 4)]
        for episode in (contact['id'], f'a{first + 1}-{hold}') if episode in samples
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('scout', 'report', 'follow', 'verify-floor', 'verify-contact', 'evidence'))
    parser.add_argument('--guide', choices=GUIDES)
    args = parser.parse_args()
    if args.stage == 'verify-floor':
        print(json.dumps(floor_check(True), indent=2))
        return
    evidence = dict(definition_commit=PINNED_SEARCH, scouts={}, follow={})
    for guide in ([args.guide] if args.guide else GUIDES):
        if args.stage == 'scout':
            scout(guide)
        trace, records = read_scout(guide)
        report = scout_info(guide, trace, records)
        selected = select(records)
        assert len(selected) <= 6
        if args.stage in ('evidence', 'verify-contact'):
            evidence['scouts'][guide] = report
            evidence['follow'][guide] = [follow_info(guide, record, trace) for record in selected]
        else:
            print(guide, json.dumps(dict(scout=report, selected=selected)), flush=True)
        if args.stage == 'follow':
            for record in selected:
                follow(guide, record)
                info = follow_info(guide, record, trace)
                print(guide, record['id'], json.dumps(info['contacts']), flush=True)
    if args.stage == 'evidence':
        assert args.guide is None
        evidence['pinned_floor'] = floor_check(False)
        evidence['pinned_contact'] = contact_check(evidence['follow'], False)
        print(json.dumps(evidence, indent=2))
    if args.stage == 'verify-contact':
        assert args.guide is None
        print(json.dumps(contact_check(evidence['follow'], True), indent=2))


if __name__ == '__main__':
    main()
