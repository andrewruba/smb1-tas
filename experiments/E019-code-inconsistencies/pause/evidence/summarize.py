#!/usr/bin/env python3
"""Audit existing E019 pause files only; never launch an emulator or edit inputs.

Run with --write to regenerate adjacent compact evidence; otherwise verify it.
The large source files remain in ignored local/experiments/E019/.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOCAL = ROOT / 'local/experiments/E019'
OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def csv_text(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def rng(row):
    return tuple(int(row[f'rng{i}']) for i in range(7))


def rotate(state):
    carry = ((state[0] ^ state[1]) >> 1) & 1
    result = []
    for value in state:
        result.append((value >> 1) | (carry << 7))
        carry = value & 1
    return tuple(result)


def derive():
    runs, candidates, screening, hashes = [], [], [], {}
    baseline_path = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
    padded_path = LOCAL / 'pause-padded-parent.fm2'
    short_path = ROOT / 'experiments/E019-code-inconsistencies/candidates/pause-52-earlier-game-shot.fm2'
    cycle_path = LOCAL / 'pause-cycle/candidates/p12190-d32767.fm2'
    def inputs(path):
        return [line for line in path.read_text().splitlines() if line.startswith('|')]
    baseline_inputs, padded_inputs = inputs(baseline_path), inputs(padded_path)
    short_inputs, cycle_inputs = inputs(short_path), inputs(cycle_path)
    assert len(baseline_inputs) == 17868 and len(padded_inputs) == len(cycle_inputs) == 44960
    assert baseline_inputs[:12189] == short_inputs[:12189] == cycle_inputs[:12189]
    assert padded_inputs[:17868] == baseline_inputs
    assert set(padded_inputs[17868:]) == {'|0|........|........||'}
    for path in (baseline_path, padded_path,
                 ROOT / 'experiments/E019-code-inconsistencies/pause/generate.py',
                 ROOT / 'external/smb1-disassembly/src/prg.asm'):
        hashes[str(path.relative_to(ROOT))] = sha(path)
    for name in ('pause-pilot', 'pause-grid', 'pause-cycle'):
        directory = LOCAL / name
        manifest = json.loads((directory / 'run.json').read_text())
        assert manifest['status'] == 'complete'
        assert (directory / 'complete.txt').read_text().strip() == 'ok'
        assert 'baseline restore check passed' in (directory / 'runner.log').read_text()
        observations = read_csv(directory / 'observations.csv')
        base, noop = observations[:2]
        assert base['trial_id'] == 'baseline' and noop['trial_id'] == 'noop'
        assert {k: v for k, v in base.items() if k != 'trial_id'} == {
            k: v for k, v in noop.items() if k != 'trial_id'}
        for filename, expected in manifest['candidate_sha256'].items():
            path = directory / 'candidates' / filename
            assert sha(path) == expected
            candidates.append(dict(family=name, trial_id=path.stem,
                                   movie_sha256=expected, local_path=str(path.relative_to(ROOT))))
        for filename in ('run.json', 'results.csv', 'observations.csv', 'runner.log'):
            path = directory / filename
            hashes[str(path.relative_to(ROOT))] = sha(path)
        runs.append({k: manifest[k] for k in
                     ('status', 'started_at', 'finished_at', 'source', 'hashes_sha256')} |
                    dict(family=name, explicit_entries=len(manifest['config']['trials']),
                         branch_frame=manifest['config']['branch_frame'],
                         end_frame=manifest['config']['end_frame'],
                         noop_ram_equal=True, restore_check='passed in original runner log'))
        for row in read_csv(directory / 'results.csv'):
            screening.append(dict(family=name, **row))

    effects, native_checkpoints, measurements = [], [], []
    for name in ('pause-pilot-effects', 'pause-grid-effects'):
        directory = LOCAL / name
        measurement = json.loads((directory / 'measurement.json').read_text())
        assert measurement['status'] == 'complete'
        assert 'restoration passed' in (directory / 'runner.log').read_text()
        for filename, expected in measurement['hashes'].items():
            assert sha(directory / filename) == expected
        assert sha(LOCAL / name.removesuffix('-effects') / 'run.json') == measurement['run_sha256']
        measurements.append(dict(local_path=str(directory.relative_to(ROOT)), **measurement))
        for filename in ('measurement.json', 'effects.csv', 'checkpoints.csv', 'runner.log'):
            hashes[str((directory / filename).relative_to(ROOT))] = sha(directory / filename)
        rows = read_csv(directory / 'effects.csv')
        assert {k: v for k, v in rows[0].items() if k != 'trial_id'} == {
            k: v for k, v in rows[1].items() if k != 'trial_id'}
        effects.extend(dict(family=name, **r) for r in rows)
        for row in read_csv(directory / 'checkpoints.csv'):
            if row['trial_id'] in ('baseline', 'noop', 'p12210-d45', 'p12190-d52'):
                native_checkpoints.append(dict(family=name, **row))

    traces, validations = [], []
    hook_checks = 0
    for name in ('fceux-pause-001', 'fceux-pause-cycle-001'):
        directory = LOCAL / name
        validation = json.loads((directory / 'validation.json').read_text())
        assert validation['status'] == 'complete'
        for filename, key in (('trace.csv', 'trace_sha256'), ('hooks.csv', 'hooks_sha256')):
            assert sha(directory / filename) == validation[key]
        assert sha(Path(validation['movie'])) == validation['hashes']['movie']
        for filename, expected in validation['screenshots_sha256'].items():
            assert sha(directory / filename) == expected
        rows = read_csv(directory / 'trace.csv')
        by_frame = {int(r['frame']): r for r in rows}
        hook_rows = read_csv(directory / 'hooks.csv')
        for frame, row in by_frame.items():
            rotates = [h for h in hook_rows if int(h['frame']) == frame and h['site'] == 'rng_rotate']
            assert [int(h['cpu_x']) for h in rotates] == list(range(7))
            start = list(rng(rotates[0]))
            carry = ((start[0] ^ start[1]) >> 1) & 1
            for index, hook in enumerate(rotates):
                assert tuple(start) == rng(hook)
                value = start[index]
                start[index] = (value >> 1) | (carry << 7)
                carry = value & 1
                hook_checks += 1
            assert tuple(start) == rng(row)
        for before, after in zip(rows, rows[1:]):
            assert int(after['frame']) == int(before['frame']) + 1
            assert rotate(rng(before)) == rng(after)
        traces.append(by_frame)
        validations.append(dict(local_path=str(directory.relative_to(ROOT)), **validation))
        for filename in ('validation.json', 'trace.csv', 'hooks.csv', 'complete.txt'):
            hashes[str((directory / filename).relative_to(ROOT))] = sha(directory / filename)

    short, cycle = traces
    reference = short[12189]
    excluded = {'frame', 'saved_pad', 'pause', 'pause_timer'} | {f'rng{i}' for i in range(7)}
    frozen_fields = [k for k in reference if k not in excluded]
    for rows in ([short[f] for f in range(12190, 12242)],
                 [cycle[f] for f in range(44950, 44957)]):
        assert all(int(r['pause']) & 1 for r in rows)
        assert all(r[k] == reference[k] for r in rows for k in frozen_fields)
        assert len({rng(r) for r in rows}) == len(rows)
    cycle_differences = {k: [reference[k], cycle[44956][k]] for k in reference
                         if reference[k] != cycle[44956][k]}
    assert set(cycle_differences) == {'frame', 'pause'}
    state, seen = rng(reference), {rng(reference)}
    for step in range(1, 32768):
        state = rotate(state)
        if state in seen:
            assert step == 32767 and state == rng(reference)
            break
        seen.add(state)
    assert int(cycle[44957]['pause']) & 1 == 0
    assert cycle[44957]['frame_counter'] == '95'
    assert cycle[44957]['interval'] == '8'
    assert cycle[44957]['timer_divider'] == '13'
    selected = [dict(source_run='fceux-pause-001', **short[f]) for f in
                (12189, 12190, 12191, 12233, 12234, 12241, 12242, 12274, 12275)]
    selected += [dict(source_run='fceux-pause-cycle-001', **cycle[f]) for f in
                 (44950, 44951, 44955, 44956, 44957, 44960)]
    changed_grid = [r for r in effects if r['family'] == 'pause-grid-effects'
                    and r['trial_id'] not in ('baseline', 'noop')]
    accepted = [r for r in changed_grid if r['first_lower_right']]
    summary = dict(
        provenance='Re-analysis of previous-session artifacts; no emulator rerun in this audit.',
        explicit_entries=len(candidates), changed_entries=sum(r['trial_id'] != 'noop' for r in candidates),
        explicit_noops=3, distinct_movie_hashes=len({r['movie_sha256'] for r in candidates}),
        automatic_harness_controls=dict(direct_baselines=3, restored_baselines=3),
        native_observer_replays=dict(already_counted_entries=261, direct_baselines=2, restored_baselines=2),
        original_start_fceux_replays=2,
        native_grid=dict(modified_entries=256, accepted_lower_right= len(accepted),
                         earliest_game_relative_shot=min(int(r['right_game_frame']) for r in accepted),
                         earliest_real_shot=min(int(r['first_lower_right']) for r in accepted),
                         baseline_real_shot=12225,
                         best_game_relative_count=sum(r['right_game_frame'] == '12223' for r in accepted)),
        observed_freeze=dict(short_pause_rows=52, short_frame_range=[12190, 12241],
                             cycle_tail_rows=7, cycle_tail_range=[44950, 44956],
                             unchanged_fields=frozen_fields, field_count=len(frozen_fields),
                             rng_changes_every_observed_paused_step=True),
        cycle_endpoint=dict(reference_frame=12189, frame=44956, elapsed_frames=32767,
                            shared_original_input_prefix_rows_verified=12189,
                            padded_parent_original_rows_verified=17868,
                            padded_parent_total_rows=44960,
                            rng_bytes=list(rng(reference)), rng_hex=bytes(rng(reference)).hex(),
                            all_logged_field_differences=cycle_differences,
                            limitation='Long-run FCEUX trace logs only frames44950..44960; intervening frozen frames were not recorded.'),
        source_model=dict(first_full_seven_byte_return=32767, distinct_states=len(seen),
                          scope='Observed reference state only; model does not replace emulator evidence.',
                          recorded_per_byte_ROR_hook_snapshots_checked=hook_checks),
        native_runs=runs, native_measurements=measurements, fceux_validations=validations,
        source_artifact_sha256=hashes)
    return {'summary.json': json.dumps(summary, indent=2) + '\n',
            'screening.csv': csv_text(screening), 'candidate-hashes.csv': csv_text(candidates),
            'effects.csv': csv_text(effects), 'native-checkpoints.csv': csv_text(native_checkpoints),
            'fceux-checkpoints.csv': csv_text(selected)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for filename, content in derive().items():
        if args.write:
            (OUT / filename).write_text(content)
        else:
            assert (OUT / filename).read_text() == content, filename
    print('Existing pause artifact hashes, controls, freeze, RNG recurrence and cycle endpoint verified.')
