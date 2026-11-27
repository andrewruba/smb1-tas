#!/usr/bin/env python3
"""Verify all four completed native batches and reconstruct compact E081 evidence."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from elevated import APPROACHES, BRANCH, END, OUT, PARENT, PARENT_SHA256, ROOT, config

sys.path.insert(0, str(ROOT / 'scripts'))
from try_inputs_v2 import export_episode, h, read_rows, reference_files, score_event, sha, validate_config


LOCAL = OUT.parent
EVIDENCE = Path(__file__).with_name('evidence.json')
DEFINITION_COMMIT = '3c30aa565ee24c3356786e0c273b47ed3cd42ac7'
PIPE_START = 2436 * 256
FIRST_SECTION = 16354
EXPECTED_BASELINE = {'wall_support_16163': 16163, 'accepted_walljump': 16164,
                     'raised_top_support': 16174, 'pipe_entry': 16184, 'fish_room': FIRST_SECTION}


def relative(path):
    return str(path.relative_to(ROOT))


def signed(value):
    return value if value < 128 else value - 256


def position(state):
    return (state[0x06D] * 256 + state[0x086]) * 256 + state[0x400]


def active(state):
    return (state[0x75F], state[0x75C], state[0x770], state[0x772], state[0x74E],
            state[0x00E], state[0x0B5], state[0x06D]) == (7, 3, 1, 3, 3, 8, 1, 9)


def landed_top(state):
    return active(state) and state[0x01D] == 0 and state[0x0CE] == 64


def projects_to_landing(state):
    if not active(state) or state[0x01D] not in (1, 2):
        return False
    speed = signed(state[0x09F])
    projected_y = state[0x0CE] + speed + (state[0x416] + state[0x433] >= 256)
    return speed >= 0 and 64 <= projected_y <= 68


def effective_down(previous, current):
    # This input byte is raw. The ground filter cancels Down with steering.
    pad = current[0x6FC]
    return bool(pad & 4) and (not pad & 3 or previous[0x01D] != 0)


def snapshot(frame, state):
    return dict(frame=frame, x=position(state) / 256, y=state[0x0CE],
                raw_x_speed=signed(state[0x057]), raw_y_speed=signed(state[0x09F]),
                state=state[0x01D], engine=state[0x00E], cached_x_speed=state[0x700],
                x_force=state[0x705], y_dummy=state[0x416], y_force=state[0x433],
                facing=state[0x033], moving=state[0x045], collision=state[0x490],
                side_timer=state[0x785], saved_pad=state[0x6FC],
                ram_sha256=sha256(state).hexdigest())


def decode(row, key, watches=()):
    state = bytes.fromhex(row[key])
    assert len(state) == 2048
    assert all(int(row[name]) == state[address] for name, address in watches)
    return state


def condition_matches(state, conditions):
    return all(low <= state[address] <= high for address, low, high in conditions)


def count_values(values):
    return dict(sorted(Counter(values).items()))


def verify_manifest(name, run, plan, job):
    report_path = run / 'run.json'
    report = json.loads(report_path.read_text())
    assert report['status'] == 'complete' and report['config'] == plan
    assert report['source']['commit'] == DEFINITION_COMMIT and not report['source']['dirty']
    assert report['bounds'] == job['bounds'] and report['reference_evidence_verified']
    config_path = OUT / f'elevated-{name}.json'
    assert json.loads(config_path.read_text()) == plan
    sources = dict(movie=PARENT, config=config_path, rom=Path(report['rom']),
                   runner=Path(report['runner']), driver=ROOT/'scripts/try_inputs_v2.py',
                   worker=ROOT/'scripts/try_inputs_v2.lua', legacy_helpers=ROOT/'scripts/try_inputs.py')
    assert report['hashes_sha256'] == {key: sha(path) for key, path in sources.items()}
    assert report['hashes_sha256']['rom'] == h.ROM_SHA256
    assert report['hashes_sha256']['movie'] == PARENT_SHA256
    reference_files(job)

    actual_outputs = {path.name: sha(path) for path in run.iterdir()
                      if path.is_file() and path.name != 'run.json'}
    assert actual_outputs == report['outputs_sha256']
    counters = report['counters']
    assert counters == {'episodes': len(plan['trials']) + 1, 'control_replays': 1,
                        'emulated_frames': job['bounds']['max_emulated_frames'],
                        'comparison_frames': END - BRANCH}
    complete = dict(line.split('=', 1) for line in (run/'complete.txt').read_text().splitlines())
    assert complete == {'status': 'ok', **{key: str(value) for key, value in counters.items()}}
    assert not read_rows(run/'families.csv')
    return report


def verify_exports(run, report, plan, original_lines, indices):
    sources = [dict(id='baseline', edits=[]), *plan['trials']]
    hashes = {}
    for trial in sources:
        movie_name = trial['id'] + '.fm2'
        expected = sha256(export_episode(original_lines, indices, trial)).hexdigest()
        assert sha(run/'candidates'/movie_name) == expected, movie_name
        hashes[movie_name] = expected
    assert {path.name for path in (run/'candidates').iterdir()} == set(hashes)
    assert report['candidate_sha256'] == hashes
    assert report['distinct_movie_count'] == len(hashes) == len(set(hashes.values()))
    return {trial['id']: hashes[trial['id'] + '.fm2'] for trial in sources}


def observations(run, job, hashes):
    trace = {episode: {} for episode in hashes}
    frames = {frame for first, last in job['trace_windows'] for frame in range(first, last + 1)}
    for row in read_rows(run/'trace.csv'):
        samples = trace[row['episode_id']]
        frame = int(row['frame'])
        assert frame not in samples
        samples[frame] = decode(row, 'ram_hex')
    assert all(set(samples) == frames for samples in trace.values())

    terminal, failures = {}, {}
    records = read_rows(run/'episodes.csv')
    assert [row['episode_id'] for row in records] == list(hashes)
    for row in records:
        assert int(row['branch_frame']) == BRANCH and int(row['end_frame']) == END
        episode = row['episode_id']
        terminal[episode] = decode(row, 'terminal_ram_hex', job['watches'])
        if row['first_failure_frame']:
            failures[episode] = (int(row['first_failure_frame']), int(row['first_failure_engine']))
            assert BRANCH < failures[episode][0] <= END
        else:
            assert not row['first_failure_engine']

    raw = read_rows(run/'milestones-raw.csv')
    published = read_rows(run/'milestones.csv')
    assert len(raw) == len(published)
    rules = {event['id']: event for event in job['milestones']}
    observed = {episode: {} for episode in hashes}
    for raw_row, row in zip(raw, published):
        assert all(row[key] == value for key, value in raw_row.items())
        episode, name, frame = row['episode_id'], row['milestone_id'], int(row['frame'])
        assert name not in observed[episode]
        rule = rules[name]
        assert rule['start_frame'] <= frame <= rule['end_frame'] and row['kind'] == rule['kind']
        state = decode(row, 'ram_hex', job['watches'])
        assert sha256(state).hexdigest() == row['ram_sha256']
        assert condition_matches(state, rule['when'])
        if frame in trace[episode]:
            assert state == trace[episode][frame]
        if rule['previous'] and frame - 1 in trace[episode]:
            assert condition_matches(trace[episode][frame - 1], rule['previous'])
        observed[episode][name] = (frame, state)

    parent = observed['baseline']
    assert {name: at for name, (at, _) in parent.items()} == EXPECTED_BASELINE
    assert 'baseline' not in failures
    for episode, samples in trace.items():
        # Check every first match reconstructible from adjacent sampled frames.
        for name, rule in rules.items():
            matches = [frame for frame, state in samples.items()
                       if rule['start_frame'] <= frame <= rule['end_frame']
                       and condition_matches(state, rule['when'])
                       and (not rule['previous'] or (frame - 1 in samples and
                            condition_matches(samples[frame - 1], rule['previous'])))]
            if matches:
                assert name in observed[episode] and observed[episode][name][0] <= min(matches)
    for row, episode in zip(records, hashes):
        assert row['parent_episode'] in ('', 'baseline'), episode
    parents = {row['episode_id']: row['parent_episode'] for row in records}
    for row in published:
        name, frame = row['milestone_id'], int(row['frame'])
        reference = job['references'].get(name)
        parent_event = observed.get(parents[row['episode_id']], {}).get(name)
        scores = score_event(frame, reference, parent_event[0] if parent_event else None)
        assert all(row[key] == (str(value) if value is not None else '') for key, value in scores.items())
        assert row['reference_label'] == (reference['label'] if reference else '')
    return trace, terminal, failures, observed


def ranked_candidate(kind, batch, episode, samples, events, movie_hash):
    milestone_frames = {name: frame for name, (frame, _) in events.items()}
    return dict(batch=batch, episode=episode, movie_sha256=movie_hash, milestones=milestone_frames,
                sampled_frames=[snapshot(frame, samples[frame]) for frame in kind])


def collect():
    _, original_lines, indices, inputs = h.read_movie(PARENT)
    assert sha(PARENT) == PARENT_SHA256
    summary = {}
    controls = None
    counters = Counter()
    matched_outputs = 0
    unique = set()
    champions = {}
    changed_events = Counter()
    pipe_entries, arrivals = Counter(), Counter()

    def consider(key, rank, batch, episode, samples, events, movie_hash, frames):
        current = champions.get(key)
        if current is None or rank > current[0]:
            champions[key] = (rank, ranked_candidate(frames, batch, episode, samples, events, movie_hash))

    for batch in APPROACHES:
        run = LOCAL / f'elevated-{batch}-001'
        plan = config(batch)
        job = validate_config(plan, inputs)
        report = verify_manifest(batch, run, plan, job)
        hashes = verify_exports(run, report, plan, original_lines, indices)
        assert not unique.intersection(value for key, value in hashes.items() if key != 'baseline')
        unique.update(hashes.values())
        trace, terminal, failures, observed = observations(run, job, hashes)
        specific_control = (trace['baseline'], terminal['baseline'], observed['baseline'])
        if controls is None:
            controls = specific_control
        else:
            assert controls == specific_control
        counters.update(report['counters'])
        matched_outputs += len(report['outputs_sha256'])

        by_event = {}
        for rule in job['milestones']:
            key = rule['id']
            values = [event[key][0] for episode, event in observed.items()
                      if episode != 'baseline' and key in event]
            by_event[key] = count_values(values)
            changed_events[key] += len(values)
        pipe_entries.update(by_event['pipe_entry'])
        arrivals.update(by_event['fish_room'])
        changed_arrival_terminal = count_values(
            sum(a != b for a, b in zip(state, terminal['baseline']))
            for episode, state in terminal.items() if episode != 'baseline' and 'fish_room' in observed[episode])
        summary[batch] = dict(local_run=relative(run), run_sha256=sha(run/'run.json'),
                              input_and_runtime_sha256=report['hashes_sha256'],
                              outputs_sha256=report['outputs_sha256'], counters=report['counters'],
                              changed_episode_milestone_frames=by_event,
                              failure_engine_counts=count_values(engine for _, engine in failures.values()),
                              arrival_terminal_ram_difference_counts=changed_arrival_terminal,
                              sampled_full_ram_frames=sum(len(samples) for samples in trace.values()))
        for episode, samples in trace.items():
            if episode == 'baseline':
                continue
            events = observed[episode]
            context = (batch, episode, samples, events, hashes[episode])
            s68, s82, s83 = (samples[frame] for frame in (16168, 16182, 16183))
            if 'two_update_support' in events and events.get('accepted_walljump', (None,))[0] == 16165:
                # Keep the deepest delayed contact for each branch, even if its suffix misses.
                consider('delayed_support_' + batch, (position(samples[16163]), position(s83)),
                         *context, (16163, 16164, 16165, 16168, 16182, 16183))
            if landed_top(s83) and effective_down(s82, s83):
                consider('effective_down_16183', (position(s83),), *context, (16168, 16182, 16183))
            if projects_to_landing(s82) and landed_top(s83):
                consider('airborne_16182_to_ground_16183', (position(s82), position(s83)),
                         *context, (16163, 16164, 16165, 16168, 16182, 16183))
            if active(s68) and 2418 * 256 <= position(s68) < PIPE_START:
                consider('side_gate_16168', (-s68[0x0CE], position(s68), signed(s68[0x057])),
                         *context, (16163, 16165, 16168, 16169, 16183))
            if 'fish_room' in events and 'pipe_entry' in events:
                consider('best_changed_room', (-events['fish_room'][0], -events['pipe_entry'][0],
                                               position(s83)), *context, (16168, 16182, 16183, 16184))

    assert len(unique) == 1873 and PARENT_SHA256 in unique
    assert counters == {'episodes': 1876, 'control_replays': 4, 'emulated_frames': 641612,
                        'comparison_frames': 1228}
    assert controls is not None
    control_trace, control_terminal, control_events = controls
    outcomes = {name: result for name, (_, result) in champions.items()}
    ground_x = outcomes['effective_down_16183']['sampled_frames'][-1]['x']
    airborne = outcomes['airborne_16182_to_ground_16183']['sampled_frames'][-2:]
    distances = dict(effective_down_16183_pixels_short=2436-ground_x,
                     airborne_16182_optimistic_pixels_short=2436-(airborne[0]['x']+2.5),
                     airborne_actual_16183_pixels_short=2436-airborne[1]['x'])

    return dict(schema_version=1, definition_commit=DEFINITION_COMMIT,
                parent_movie=dict(path=relative(PARENT), sha256=PARENT_SHA256),
                counters=dict(counters), distinct_changed_movies=len(unique)-1,
                verified_output_file_hashes=matched_outputs, batches=summary,
                baseline=dict(milestones={name: frame for name, (frame, _) in control_events.items()},
                              same_milestone_trace_and_terminal_ram_across_batches=True,
                              terminal_ram_sha256=sha256(control_terminal).hexdigest(),
                              checkpoints=[snapshot(frame, control_trace[frame]) for frame in (16163, 16168, 16183, 16184)]),
                changed_milestone_counts=dict(changed_events),
                changed_pipe_entry_frames=dict(sorted(pipe_entries.items())),
                changed_fish_room_frames=dict(sorted(arrivals.items())),
                changed_room_earlier_than_r000=sum(count for frame, count in arrivals.items() if frame < FIRST_SECTION),
                changed_missing_room_by_horizon=1872-sum(arrivals.values()),
                comparison_to_entry_alignment=distances, diagnostics=outcomes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write the compact evidence once')
    args = parser.parse_args()
    result = json.dumps(collect(), indent=2) + '\n'
    if args.write:
        with EVIDENCE.open('x') as output:
            output.write(result)
    else:
        assert EVIDENCE.read_text() == result, 'Retained compact evidence differs'
    print('E081 native elevated-foothold evidence verified.')


if __name__ == '__main__':
    main()
