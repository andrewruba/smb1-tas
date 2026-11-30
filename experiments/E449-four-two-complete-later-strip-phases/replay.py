#!/usr/bin/env python3
"""Check E449's later brick-strip controller tapes in the original NES game."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from remaining import E444, HELD_BASE, HERE, LAUNCHES, OUT, ROOT, exact, phases, write


coast = phases.coast
START, END = exact.START, exact.END
PRIOR = ROOT / 'local/experiments/E444'
VERIFY = HERE.parent / 'E105-eight-four-nearer-fish/verify.py'


def model_report():
    paths = [OUT / 'model.json', *(OUT / f'launch-{n}.json' for n in reversed(LAUNCHES))]
    return json.loads(next(path for path in paths if path.is_file()).read_text())


def old_plan(launch):
    # Force 72 is fastest at the E444 6941 checkpoint. Force 68 leads at 6942.
    prior = 'initial' if launch == 6925 else 'all'
    config = PRIOR / f'native-{prior}.json'
    receipt = json.loads((PRIOR / f'native-{prior}/run.json').read_text())
    evidence = json.loads((E444 / 'evidence.json').read_text())
    assert receipt['hashes_sha256']['config'] == coast.digest(config)
    assert receipt['candidate_sha256'][f'launch-{launch}.fm2'] == (
        evidence[prior]['native']['results'][f'launch-{launch}']['movie_sha256'])
    trial = next(row for row in json.loads(config.read_text())['trials'] if row['id'] == f'launch-{launch}')
    assert all(edit['length'] == 1 for edit in trial['edits'])
    return {edit['frame']: edit['buttons'] for edit in trial['edits']}


def plans(model):
    original = coast.input_rows(coast.PARENT)
    archive_phases = {((72 + 28 * n) & 255): n for n in range(64)}
    controller, picked = {}, {}
    for launch, limit in zip(LAUNCHES, (8, 4), strict=True):
        groups = model['launches'].get(str(launch), {}).get('cohorts', ())
        leads = [best for group in groups for best in group.get('leaders', ()) if best['held_offset'] >= HELD_BASE]
        leads.sort(key=lambda row: (-row['held_offset'], -row['bridge_x_upper'], row['frame'], row['force_origin']))
        if not leads:
            continue
        controller[f'control-{launch}'] = old_plan(launch)
        for index, best in enumerate(leads[:limit], 1):
            count = archive_phases[best['force_origin']]
            coast_frames = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - count:]
            inputs = {f: '.' + original[f - 1][2][1:] for f in coast_frames}
            inputs.update((f, phases.mask_text(value)) for f, value in enumerate(best['masks'], START + 1))
            assert max(inputs) == best['frame']
            label = f'mario-{launch}-{index}'
            controller[label] = inputs
            picked[label] = dict(best, launch=launch, coasts=count)
    return controller, picked


def native():
    model = model_report()
    controller, picked = plans(model)
    if not picked:
        print('No new model path reached 131.75 held pixels.')
        return
    config = coast.configuration(controller)
    assert config['limits']['max_emulated_frames'] <= 14_000
    write(OUT / 'native.json', config)
    subprocess.run([sys.executable, '-B', str(coast.HARNESS), '--movie', str(coast.PARENT), '--config',
                    str(OUT / 'native.json'), '--out', str(OUT / 'native')], cwd=ROOT, check=True)


def collect(picked, controller):
    folder = OUT / 'native'
    receipt = json.loads((folder / 'run.json').read_text())
    trace = folder / 'trace.csv'
    assert receipt['status'] == 'complete' and receipt['counters']['control_replays'] == 1
    assert receipt['counters']['episodes'] == len(controller) + 1
    assert receipt['counters']['emulated_frames'] <= 14_000
    assert receipt['hashes_sha256']['config'] == coast.digest(OUT / 'native.json')
    assert receipt['hashes_sha256']['movie'] == coast.digest(coast.PARENT)
    sha = coast.digest(trace)
    assert receipt['outputs_sha256']['trace.csv'] == sha
    pinned = exact.pinned('E130/fceux-earlier-thin-strip-001', coast.PARENT)
    source = coast.input_rows(coast.PARENT)
    observed = {}
    for label, f, ram in coast.rows(trace):
        observed.setdefault(label, {})[f] = ram
    controls = {f: ram for f, ram in observed['baseline'].items() if f in pinned}
    assert len(controls) == 46 and all(controls[f] == pinned[f] for f in controls)
    checked, comparisons = {}, {}
    for label, edits in controller.items():
        movie = folder / 'candidates' / f'{label}.fm2'
        digest = coast.digest(movie)
        assert receipt['candidate_sha256'][movie.name] == digest
        for f, (actual, original) in enumerate(zip(coast.input_rows(movie), source, strict=True), 1):
            assert actual[:2] == original[:2] and actual[3:] == original[3:]
            assert actual[2] == edits.get(f, original[2])
        rows = observed[label]
        held_frames = [f for f in rows if START < f <= END and rows[f][0x785] == 1]
        held = coast.pose(max(held_frames), rows[max(held_frames)])
        stop_frame = next(f for f in rows if START < f <= END and rows[f][0x785] == 16)
        stop = coast.pose(stop_frame, rows[stop_frame])
        launch = int(label.split('-')[1])
        assert (stop['frame'], stop['y'], stop['speed'], stop['collision']) == (launch + 16, 118, 0, 254)
        if label in picked:
            best = picked[label]
            assert (held['frame'], held['x'], held['speed'], held['camera']) == (
                best['frame'], best['x'], best['raw'], best['camera'])
            assert rows[START][0x705] == best['force_origin']
        else:
            prior = 'initial' if launch == 6925 else 'all'
            tracked = json.loads((E444 / 'evidence.json').read_text())
            endpoint = tracked[prior]['native']['results'][f'launch-{launch}']['frames'][str(END)]
            assert endpoint == coast.pose(END, rows[END])
        checked[label] = dict(movie_sha256=digest, first_stop=stop, held=held, bridge=coast.pose(END, rows[END]))
    for label, best in picked.items():
        recent, old = checked[label], checked[f'control-{best["launch"]}']
        gain = coast.world_x(observed[label][END]) - coast.world_x(observed[f'control-{best["launch"]}'][END])
        held_gain = round(16 * ((recent['held']['x'] - recent['held']['camera']) - (old['held']['x'] - old['held']['camera'])))
        comparisons[label] = dict(held_gain_sixteenths=held_gain, bridge_gain_sixteenths=gain,
                                  bridge_pass=recent['bridge']['x'] >= 911.625 and recent['bridge']['separation'] >= 132
                                  and recent['bridge']['speed'] == 40)
    return dict(counters=receipt['counters'], matched_controls=len(controls), trace_sha256=sha,
                selected=picked, observations=checked, comparisons=comparisons), observed


def useful(report):
    rows = []
    for label, change in report['comparisons'].items():
        if change['bridge_pass'] or change['held_gain_sixteenths'] > 0 or change['bridge_gain_sixteenths'] > 0:
            rows.append((label, change))
    if not rows:
        return None
    return max(rows, key=lambda value: (value[1]['bridge_pass'], value[1]['held_gain_sixteenths'],
                                       value[1]['bridge_gain_sixteenths']))[0]


def pin(report, observed, launch_new):
    changed = useful(report)
    if not changed:
        return None
    control = f'control-{report["selected"][changed]["launch"]}'
    env = dict(os.environ, QT_QPA_PLATFORM='minimal', SDL_VIDEODRIVER='dummy')
    recordings = {}
    for label in (control, changed):
        movie = OUT / 'native/candidates' / f'{label}.fm2'
        path = OUT / f'pin-{label}'
        if launch_new and not (path / 'validation.json').is_file():
            subprocess.run([sys.executable, '-B', str(VERIFY), '--movie', str(movie), '--out', str(path),
                            '--start', str(START), '--end', str(END)], cwd=ROOT, check=True, env=env, stdout=sys.stderr)
        if not (path / 'validation.json').is_file():
            return None
        rows = exact.pinned(f'E449/{path.name}', movie)
        matched = {f for f in rows if f in observed[label]}
        assert len(matched) == 46 and all(rows[f] == observed[label][f] for f in matched)
        receipt = json.loads((path / 'validation.json').read_text())
        recordings[label] = dict(movie_sha256=coast.digest(movie), trace_sha256=receipt['trace_sha256'],
                                 matched_native_updates=len(matched))
    movie = OUT / 'native/candidates' / f'{changed}.fm2'
    selected = HERE / 'candidates' / 'later-strip-phase-gain.fm2'
    if launch_new:
        selected.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, selected)
    if selected.exists():
        assert coast.digest(selected) == recordings[changed]['movie_sha256']
    return dict(changed=changed, control=control, recordings=recordings, delta=report['comparisons'][changed])


def evidence(launch_new):
    model = model_report()
    controller, picked = plans(model)
    crosscheck = OUT / 'opener-check.json'
    proof = dict(model=model)
    if crosscheck.is_file():
        proof['opener_equivalence'] = json.loads(crosscheck.read_text())
    if not (OUT / 'native/run.json').is_file():
        return proof
    native_report, observed = collect(picked, controller)
    return dict(proof, native=native_report, pinned=pin(native_report, observed, launch_new))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('native', 'report', 'pin'))
    action = parser.parse_args().action
    if action == 'native':
        native()
    else:
        print(json.dumps(evidence(action == 'pin'), indent=2, sort_keys=True))
