#!/usr/bin/env python3
"""Check/copy compact E034 evidence. No emulation and no input search."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / 'local/experiments/E034/departure-001'
OBS = ROOT / 'local/experiments/E034/observed-001'
FCEUX = ROOT / 'local/experiments/E034/fceux-ground-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def x(row):
    return row['xpage'] * 256 + row['x'] + row['xsub'] / 256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    plan = read_json(HERE / 'plan.json')
    config = read_json(HERE / 'departure.json')
    run = read_json(RUN / 'run.json')
    obs = read_json(OBS / 'observation.json')
    verification = read_json(FCEUX / 'validation.json')
    toolchain = read_json(ROOT / 'toolchain.json')
    assert run['status'] == obs['status'] == verification['status'] == 'complete'
    assert (RUN / 'complete.txt').read_text() == (OBS / 'complete.txt').read_text() == 'ok\n'
    assert sha(ROOT / plan['parent']) == plan['parent_sha256'] == run['hashes_sha256']['movie']
    assert sha(HERE / 'departure.json') == plan['config_sha256'] == run['hashes_sha256']['config']
    assert sha(ROOT / plan['existing_trace']) == plan['existing_trace_sha256']
    assert sha(ROOT / 'external/smb1-disassembly/src/prg.asm') == plan['source_sha256']
    assert run['source']['commit'] == '9e6b46f020f575a62eb75e227e63c55b93545a02'
    assert run['config'] == config
    for label, path in [('driver', ROOT / 'scripts/try_inputs.py'),
                        ('worker', ROOT / 'scripts/try_inputs.lua'),
                        ('runner', ROOT / run['runner']), ('rom', ROOT / run['rom'])]:
        assert sha(path) == run['hashes_sha256'][label], label
    assert sha(RUN / 'run.json') == obs['source_run_sha256']
    assert sha(RUN / 'job.lua') == obs['job_sha256']
    for label, path in [('driver', ROOT / 'experiments/E028-transition-discovery/observe.py'),
                        ('worker', ROOT / 'experiments/E028-transition-discovery/observe.lua'),
                        ('runner', ROOT / run['runner'])]:
        assert sha(path) == obs[label + '_sha256']
    for name, digest in obs['outputs_sha256'].items():
        assert sha(OBS / name) == digest
    expected = plan['candidate_sha256']
    assert len(expected) == len(set(expected.values())) == 99
    assert set(expected) == {t['id'] for t in config['trials']}
    for name, digest in expected.items():
        assert sha(RUN / 'candidates' / (name + '.fm2')) == digest
        assert run['candidate_sha256'][name + '.fm2'] == digest

    results = {r['trial_id']: r for r in read_csv(RUN / 'results.csv')}
    observed_summary = {r['trial_id']: r for r in read_csv(OBS / 'summary.csv')}
    trajectories = defaultdict(dict)
    for row in read_csv(OBS / 'checkpoints.csv'):
        name = row.pop('trial_id')
        parsed = {k: int(v) for k, v in row.items()}
        trajectories[name][parsed['frame']] = parsed
    names = set(expected) | {'baseline'}
    assert set(results) == set(observed_summary) == set(trajectories) == names
    assert all(set(t) == set(range(15224, 15981)) for t in trajectories.values())
    baseline = trajectories['baseline']
    assert baseline == trajectories['inherited-noop']
    assert results['baseline']['ram_sha256'] == results['inherited-noop']['ram_sha256']
    controls = {'inherited-noop', 'pipe-window-control'}
    assert {name for name in expected if results[name]['target_frame']} == controls
    assert all(results[name]['target_frame'] == '15917' for name in controls | {'baseline'})
    changed = set(expected) - controls
    screen = []
    for name in ['baseline', *expected]:
        trajectory = trajectories[name]
        deltas = [(x(trajectory[f]) - x(baseline[f]), f) for f in range(15224, 15321)]
        max_delta, max_frame = max(deltas, key=lambda pair: pair[0])
        first40 = next((f for f, r in trajectory.items() if r['speed'] == 40), '')
        assert str(first40) == observed_summary[name]['first40']
        ground96 = next((f for f, r in trajectory.items()
                         if f <= 15320 and r['state'] == 0 and r['y'] == 96), '')
        ground112 = next((f for f, r in trajectory.items()
                          if f <= 15320 and r['state'] == 0 and r['y'] == 112), '')
        accepted = [f for f, r in trajectory.items() if 15225 <= f <= 15305
                    and trajectory[f-1]['state'] == 0 and r['state'] == 1 and r['yspeed'] >= 128]
        screen.append(dict(trial_id=name, target_frame=results[name]['target_frame'],
                           max_x_delta_15224_15320=max_delta, max_delta_first_frame=max_frame,
                           x_delta_15305=x(trajectory[15305])-x(baseline[15305]),
                           first40=first40, first_ground_y96=ground96,
                           first_ground_y112=ground112, first_accepted_jump=accepted[0] if accepted else '',
                           movie_sha256=expected.get(name, plan['parent_sha256'])))
    changed_rows = [r for r in screen if r['trial_id'] in changed]
    assert len(changed_rows) == 97 and all(r['max_x_delta_15224_15320'] == 0 for r in changed_rows)
    alternation_rows = [r for r in screen if r['trial_id'].startswith('alt')]
    assert sum(bool(r['first_accepted_jump']) for r in alternation_rows) == 72
    assert sum(bool(r['first_ground_y96']) for r in alternation_rows) == 18
    assert min(r['first_ground_y96'] for r in alternation_rows if r['first_ground_y96']) == 15264

    # FCEUX plays the selected full movie from original start. Compare only fields
    # actually watched by the native observer; this is not a full-RAM comparison.
    assert verification['original_start'] and verification['new_input_trials'] == 0
    assert (verification['first'], verification['last']) == (15224, 15305)
    assert verification['settings'] == {'PAL': 0, 'NewPPU': 0}
    assert verification['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
    assert verification['hashes']['emulator'] == toolchain['fceux']['binary_sha256']
    for label, path in [('driver', HERE / 'verify.py'), ('worker', HERE / 'verify.lua'),
                        ('game_source', ROOT / 'external/smb1-disassembly/src/prg.asm'),
                        ('movie', HERE / 'candidates/ground-rb-no-hop.fm2')]:
        assert sha(path) == verification['hashes'][label]
    assert verification['hashes']['movie'] == expected['ground-rb-no-hop']
    for name, digest in verification['outputs'].items():
        assert sha(FCEUX / name) == digest
    source = (ROOT / 'experiments/E028-transition-discovery/observe.lua').read_text()
    watches = {k: int(v, 16) for k, v in re.findall(r"\{'([^']+)',0x([a-f0-9]+)\}", source)}
    for prefix in ('whirlpool_page', 'whirlpool_left', 'whirlpool_length'):
        address = watches.pop(prefix)
        for index in range(5):
            watches[prefix + str(index)] = address + index
    assert len(watches) == 72
    compared = []
    for row in read_csv(FCEUX / 'trace.csv'):
        frame, ram = int(row['frame']), bytes.fromhex(row['ram_hex'])
        values = {field: ram[address] for field, address in watches.items()}
        assert all(value == trajectories['ground-rb-no-hop'][frame][field]
                   for field, value in values.items()), frame
        compared.append(dict(frame=frame, **values))
    assert [r['frame'] for r in compared] == list(range(15224, 15306))

    selected_names = ['baseline', 'ground-rb-no-hop', 'alt15236-jump15251-h1', 'alt15230-jump15240-h1']
    selected_frames = [15224,15225,15228,15229,15235,15236,15240,15244,15250,
                       15251,15253,15254,15255,15256,15257,15258,15260,15262,
                       15263,15264,15274,15275,15305,15320,15746,15747,15917,15980]
    fields = ['engine','state','xpage','x','xsub','speed','force','abs_speed','friction_hi',
              'friction_lo','facing','moving','y','yhigh','yspeed','camera_page','camera_x',
              'saved_pad','previous_ab','pointer','entrance']
    checkpoints = [dict(trial_id=name, frame=f, absolute_x=x(trajectories[name][f]),
                        x_delta=x(trajectories[name][f])-x(baseline[f]),
                        **{k: trajectories[name][f][k] for k in fields})
                   for name in selected_names for f in selected_frames]
    hooks = []
    for row in read_csv(FCEUX / 'hooks.csv'):
        if int(row['frame']) not in {15224,15225,15235,15236,15251,15257,15263,15275}:
            continue
        ram = bytes.fromhex(row.pop('ram_hex'))
        hooks.append(dict(**row, **{k: ram[watches[k]] for k in fields}))

    # Deliberately optimistic normal-movement catch bound, not another trial.
    optimistic_speeds = [min(40, 24 + 2 * i) for i in range(1, 13)]
    x_upper = 61 + sum(optimistic_speeds) / 16
    assert x_upper == 87.5 and x(baseline[15263]) == 90.0625
    artifacts = {
        'screening.csv': csv_bytes(screen),
        'checkpoints.csv': csv_bytes(checkpoints),
        'fceux-trace.csv': csv_bytes(compared),
        'fceux-hooks.csv': csv_bytes(hooks),
        'fceux-validation.json': (json.dumps(verification, indent=2)+'\n').encode(),
    }
    evidence = dict(
        status='no_gain', definition_commit=run['source']['commit'], source_dirty=run['source']['dirty'],
        entries=99, distinct_movies=99, changed_from_parent=98, changed_startups=97,
        configured_controls=2, automatic_native_controls=2, conditional_entries=0,
        exact_history_reobservations=99, automatic_observer_controls=2,
        original_start_fceux_replays=1, new_replay_input_trials=0,
        next_room_control_frame=15917, changed_startups_reaching_target_by_15980=0,
        changed_startups_with_positive_x_delta_15224_15320=0,
        delayed_hops_accepted_on_upper_ledge=72, delayed_hop_entries_landing_on_middle_ledge=18,
        earliest_delayed_hop_middle_landing=15264,
        optimistic_catch_bound=dict(frame=15251, x_strict_upper_bound=61, granted_speed=24,
                                   actual_plain_speed=21, per_frame_raw_speed_gain=2,
                                   normal_speed_cap=40, endpoint=15263,
                                   next_twelve_raw_speeds=optimistic_speeds,
                                   endpoint_x_strict_upper_bound=x_upper,
                                   baseline_endpoint_x=x(baseline[15263]),
                                   baseline_lead_strict_lower_bound=2.5625,
                                   earlier_pipe_required_lead=2.4375,
                                   scope='Ordinary acceleration after this ledge contact, no additional collision displacement; not universal startup optimality.'),
        fceux_comparison=dict(first=15224, last=15305, frames=82, ram_fields=72,
                              compared_values=82*72, mismatches=0,
                              scope='Selected no-hop witness only; watched fields, not all RAM or whole-run timing.'),
        native_hashes=run['hashes_sha256'], observation=obs,
        local_sources_sha256={str(p.relative_to(ROOT)): sha(p) for p in [
            RUN/'run.json', RUN/'results.csv', RUN/'observations.csv',
            OBS/'observation.json', FCEUX/'validation.json']},
        outputs_sha256={name: hashlib.sha256(data).hexdigest() for name, data in artifacts.items()},
    )
    artifacts['summary.json'] = (json.dumps(evidence, indent=2)+'\n').encode()
    destination = HERE / 'evidence'
    if args.write:
        destination.mkdir(exist_ok=True)
        for name, data in artifacts.items():
            (destination / name).write_bytes(data)
    else:
        for name, data in artifacts.items():
            assert (destination / name).read_bytes() == data, name
    print('E034: 99 entries, 97 changed startups without a leading frame; FCEUX 82 x 72 values agree. No new trials.')


if __name__ == '__main__':
    main()
