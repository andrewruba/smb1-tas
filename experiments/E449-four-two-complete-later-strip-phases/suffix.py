#!/usr/bin/env python3
"""Compare actual NES running and short-jump inputs after the later holds."""

import argparse
import json
import os
import shutil
import subprocess
import sys

from replay import END, HERE, LAUNCHES, OUT, ROOT, START, VERIFY, coast, exact, old_plan, phases, write


HELD = {6925: 6964, 6926: 6965}
LENGTHS = (1, 2, 4, 6, 8, 10, 12)
FOLDER = OUT / 'after-hold'
CANDIDATE = HERE / 'candidates' / 'later-strip-jump.fm2'


def plans():
    result = {}
    for launch, frame in HELD.items():
        base = old_plan(launch)
        result[f'control-{launch}'] = base
        seen = set()
        for preparation in range(frame + 1, frame + 8):
            for length in LENGTHS:
                last = min(preparation + length, END)
                if (preparation, last) in seen:
                    continue
                seen.add((preparation, last))
                pads = {preparation: phases.mask_text(66)}
                pads.update((date, phases.mask_text(193)) for date in range(preparation + 1, last + 1))
                assert not base.keys() & pads.keys()
                result[f'jump-{launch}-{preparation + 1}-{length}'] = base | pads
    assert len(result) <= 100
    return result


def run():
    config = coast.configuration(plans())
    assert config['limits']['max_emulated_frames'] <= 22_000
    write(OUT / 'after-hold.json', config)
    subprocess.run([sys.executable, '-B', str(coast.HARNESS), '--movie', str(coast.PARENT), '--config',
                    str(OUT / 'after-hold.json'), '--out', str(FOLDER)], check=True, cwd=ROOT)


def observed():
    trace = FOLDER / 'trace.csv'
    sha = coast.digest(trace)
    receipt = json.loads((FOLDER / 'run.json').read_text())
    assert receipt['status'] == 'complete' and receipt['outputs_sha256']['trace.csv'] == sha
    assert receipt['counters']['control_replays'] == 1 and receipt['counters']['emulated_frames'] <= 22_000
    assert receipt['hashes_sha256']['movie'] == coast.digest(coast.PARENT)
    controller = plans()
    assert receipt['hashes_sha256']['config'] == coast.digest(OUT / 'after-hold.json')
    assert receipt['counters']['episodes'] == len(controller) + 1
    states = {}
    for label, frame, ram in coast.rows(trace):
        states.setdefault(label, {})[frame] = ram
    original = exact.pinned('E130/fceux-earlier-thin-strip-001', coast.PARENT)
    matched = {f for f in states['baseline'] if f in original}
    assert len(matched) == 46 and all(states['baseline'][f] == original[f] for f in matched)
    result = dict(counters=receipt['counters'], trace_sha256=sha, matched_controls=len(matched), launches={})
    for launch in LAUNCHES:
        old = states[f'control-{launch}']
        held, reference = old[HELD[launch]], coast.pose(END, old[END])
        assert (coast.world_x(held), held[0x785], held[0x57]) == (14028, 1, 24)
        candidates = []
        for label, rows in states.items():
            if not label.startswith(f'jump-{launch}-'):
                continue
            assert all(rows[f] == old[f] for f in rows if f <= HELD[launch])
            end = coast.pose(END, rows[END])
            threshold = end['x'] >= 911.625 and end['separation'] >= 132 and end['speed'] == 40
            candidates.append(dict(label=label, bridge=end, live=rows[END][0x0E] == 8,
                                   bridge_pass=threshold,
                                   x_gain_sixteenths=coast.world_x(rows[END]) - coast.world_x(old[END])))
        ranked = sorted((row for row in candidates if row['live'] and row['bridge']['separation'] >= 131),
                        key=lambda row: (row['bridge_pass'], row['x_gain_sixteenths'], row['bridge']['speed']), reverse=True)
        result['launches'][launch] = dict(control=reference, tested=len(candidates), live=len(ranked),
                                          leaders=ranked[:3], bridge_passes=sum(row['bridge_pass'] for row in ranked))
    return result, states, receipt['candidate_sha256']


def pinned(result, native, hashes, record=False):
    choices = [(launch, row) for launch, data in result['launches'].items() for row in data['leaders']
               if row['x_gain_sixteenths'] > 0 or row['bridge_pass']]
    if not choices:
        return None
    launch, leader = max(choices, key=lambda value: (value[1]['bridge_pass'], value[1]['x_gain_sixteenths'], -value[0]))
    p1, p2 = f'control-{launch}', leader['label']
    recordings = {}
    for label in (p1, p2):
        movie = FOLDER / 'candidates' / f'{label}.fm2'
        folder = OUT / f'pin-{label}'
        if record and not (folder / 'validation.json').is_file():
            env = dict(os.environ, QT_QPA_PLATFORM='minimal', SDL_VIDEODRIVER='dummy')
            subprocess.run([sys.executable, '-B', str(VERIFY), '--movie', str(movie), '--out', str(folder),
                            '--start', str(START), '--end', str(END)], check=True, cwd=ROOT, env=env, stdout=sys.stderr)
        if not (folder / 'validation.json').is_file():
            return None
        rows = exact.pinned(f'E449/{folder.name}', movie)
        n = {f for f in rows if f in native[label]}
        assert len(n) == 46 and all(rows[f] == native[label][f] for f in n)
        receipt = json.loads((folder / 'validation.json').read_text())
        sha = coast.digest(movie)
        assert sha == hashes[movie.name]
        recordings[label] = dict(movie_sha256=sha, trace_sha256=receipt['trace_sha256'], matched_native_updates=len(n))
    if record:
        CANDIDATE.parent.mkdir(exist_ok=True)
        shutil.copyfile(FOLDER / 'candidates' / f'{p2}.fm2', CANDIDATE)
    if CANDIDATE.exists():
        assert coast.digest(CANDIDATE) == recordings[p2]['movie_sha256']
    return dict(changed=p2, control=p1, recordings=recordings, leader=leader)


def evidence(record=False):
    result, native, hashes = observed()
    return dict(result, pinned=pinned(result, native, hashes, record))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('native', 'report', 'pin'))
    action = parser.parse_args().action
    if action == 'native':
        run()
    else:
        print(json.dumps(evidence(action == 'pin'), indent=2, sort_keys=True))
