#!/usr/bin/env python3
"""Check completed E021 native batches; create/update catalogs only explicitly.

This script never launches an emulator. Beam expansions and FCEUX evidence are
separate. AreaPointer/destination is a future destination, not an active-area ID.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / 'local/experiments/E021'
ARMS = {'three-one': dict(world=2, level=0, target_x=2234),
        'five-two': dict(world=4, level=1, target_x=1498)}
RAM = dict(world=0x75f, level=0x75c, mode=0x770, task=0x772, engine=0x0e,
           state=0x1d, area_type=0x74e, destination=0x750, entrance=0x751,
           x_page=0x6d, x=0x86, x_sub=0x400, speed=0x57, force=0x705,
           facing=0x33, moving=0x45, y=0xce, y_high=0xb5, y_speed=0x9f,
           camera_page=0x71a, camera_x=0x71c, climb_timer=0x789,
           saved_pad=0x6fc, player_size=0x754, player_status=0x756, pause=0x776)
FIELDS = ['frame'] + list(RAM)
spec = importlib.util.spec_from_file_location('input_harness', ROOT / 'scripts/try_inputs.py')
harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def csv_text(rows):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def world_x(row):
    return int(row['x_page']) * 256 + int(row['x']) + int(row['x_sub']) / 256


def ready(row, world, level):
    return all(row[key] == str(value) for key, value in
               dict(world=world, level=level, mode=1, task=3, engine=8).items())


def is_placement(row, arm):
    return (row['world'] == str(arm['world']) and row['level'] == str(arm['level'])
            and int(row['x_page']) * 256 + int(row['x']) == arm['target_x']
            and row['facing'] == '0' and row['state'] == '3'
            and row['mode'] == '1' and row['task'] == '3')


def placement_landing(samples, arm):
    """Stop before death/loading; never count a later cloud/respawn landing."""
    index = next((i for i, row in enumerate(samples) if is_placement(row, arm)), None)
    if index is None:
        return None, None, 'no_observed_placement', None
    placement = samples[index]
    if placement['engine'] == '1':
        return placement, None, 'autoclimb_placement', placement
    if placement['engine'] != '8':
        return placement, None, 'placement_outside_normal_control', placement
    for row in samples[index + 1:]:
        if row['engine'] in ['6', '11']:
            return placement, None, 'death_before_landing', row
        if (row['world'] != placement['world'] or row['level'] != placement['level']
                or row['mode'] != '1' or row['task'] != '3' or row['engine'] == '0'
                or row['area_type'] != placement['area_type']):
            return placement, None, 'loading_or_area_change_before_landing', row
        if row['engine'] == '1':
            return placement, None, 'autoclimb_before_landing', row
        if row['state'] == '0' and row['engine'] == '8' and row['y_high'] == '1':
            return placement, row, 'same_area_landing', row
    return placement, None, 'horizon_before_landing', samples[-1]


def after_autoclimb(samples, arm):
    first = next((i for i, row in enumerate(samples) if row['engine'] == '1'
                  and row['world'] == str(arm['world'])
                  and row['level'] == str(arm['level'])), None)
    if first is None:
        return None, None
    loaded = False
    for row in samples[first + 1:]:
        if row['engine'] in ['6', '11']:
            break
        if row['engine'] == '0' or row['mode'] != '1' or row['task'] != '3':
            loaded = True
        if loaded and ready(row, arm['world'], arm['level']):
            return samples[first], row
    return samples[first], None


def reference_events():
    directory = LOCAL / 'reference-observe-001'
    manifest = json.loads((directory / 'run.json').read_text())
    assert manifest['status'] == 'complete'
    assert sha(directory / 'trace.csv') == manifest['trace_sha256']
    events = {}
    with (directory / 'trace.csv').open(newline='') as source:
        for row in csv.DictReader(source):
            if row['id'] != 'baseline':
                continue
            for name, arm in ARMS.items():
                if name not in events and ready(row, arm['world'], arm['level'] + 1):
                    events[name] = {key: row[key] for key in FIELDS}
            if len(events) == len(ARMS):
                break
    assert set(events) == set(ARMS)
    return events, manifest['trace_sha256']


def catalog(arm_name, reference, reference_hash):
    arm = ARMS[arm_name]
    results, checkpoints, runs = [], [], []
    toolchain_hashes = {key: sha(path) for key, path in {
        'rom': ROOT / 'roms/Super Mario Bros. (Japan, USA).nes',
        'runner': ROOT / 'external/nesl/build/nesl',
        'worker': HERE / 'native/run.lua',
        'driver': HERE / 'native/run.py',
    }.items()}
    for directory in sorted(LOCAL.glob(arm_name + '-*-001')):
        path = directory / 'run.json'
        if not path.exists():
            continue
        manifest = json.loads(path.read_text())
        if 'explicit_trials' not in manifest:  # Other tools, including beam search.
            continue
        assert manifest['status'] == 'complete', directory
        assert manifest['automatic_controls'] == 2, directory
        assert all(manifest['hashes'][key] == value
                   for key, value in toolchain_hashes.items()), ('toolchain changed', directory)
        assert (directory / 'complete.txt').read_text() == 'ok\n'
        assert sha(directory / 'trace.csv') == manifest['trace_sha256']
        assert sha(directory / 'results.csv') == manifest['results_sha256']
        family = directory.name[len(arm_name) + 1:].removesuffix('-001')
        config_path = LOCAL / (directory.name.removesuffix('-001') + '.json')
        if not config_path.exists():
            config_path = HERE / arm_name / (family + '.json')
        assert sha(config_path) == manifest['hashes']['config']
        config = json.loads(config_path.read_text())
        assert len(config['trials']) == manifest['explicit_trials']
        assert config['branch_frame'] == manifest['branch_frame']
        assert config['end_frame'] == manifest['end_frame']
        parent = Path(manifest['movie'])
        assert sha(parent) == manifest['hashes']['movie']
        _, lines, indices, inputs = harness.read_movie(parent)
        harness.validate_config(config, inputs)
        expected_ids = ['baseline'] + [trial['id'] for trial in config['trials']]
        end_rows = read_csv(directory / 'results.csv')
        assert [row['id'] for row in end_rows] == expected_ids
        ends = {row['id']: row for row in end_rows}
        assert ends['noop']['ram_hex'] == ends['baseline']['ram_hex']
        assert next(t for t in config['trials'] if t['id'] == 'noop')['edits'] == []
        movie_hashes = {'baseline': manifest['hashes']['movie']}
        for trial in config['trials']:
            movie = directory / 'candidates' / (trial['id'] + '.fm2')
            actual = sha(movie)
            assert actual == digest(harness.edited_movie(lines, indices, trial)), movie
            movie_hashes[trial['id']] = actual
        assert movie_hashes['noop'] == manifest['hashes']['movie']
        branch_bytes = bytes.fromhex((directory / 'branch-ram.hex').read_text())
        assert len(branch_bytes) == 2048
        branch = dict(frame=str(manifest['branch_frame']),
                      **{key: str(branch_bytes[address]) for key, address in RAM.items()})
        seen = []
        with (directory / 'trace.csv').open(newline='') as source:
            for ident, group in itertools.groupby(csv.DictReader(source), key=lambda row: row['id']):
                rows = list(group)
                seen.append(ident)
                assert [int(row['frame']) for row in rows] == list(range(
                    manifest['branch_frame'] + 1, manifest['end_frame'] + 1))
                terminal = bytes.fromhex(ends[ident]['ram_hex'])
                assert all(int(rows[-1][key]) == terminal[address] for key, address in RAM.items())
                samples = [branch] + rows
                placement, landing, outcome, stop = placement_landing(samples, arm)
                auto, post_auto = after_autoclimb(samples, arm)
                entrance_fields = ['area_type', 'state', 'x_page', 'x', 'x_sub', 'y', 'y_high', 'speed']
                next_ready = next((row for row in rows if ready(row, arm['world'], arm['level'] + 1)
                    and all(row[key] == reference[key] for key in entrance_fields)), None)
                ending = next((row for row in rows if row['world'] == str(arm['world'])
                    and row['level'] == str(arm['level']) and row['engine'] in ['4', '5']), None)
                result = dict(batch=directory.name, id=ident, explicit=ident != 'baseline',
                    movie_sha256=movie_hashes[ident],
                    placement_frame=placement['frame'] if placement else '',
                    placement_inherited_at_branch=bool(placement and placement['frame'] == branch['frame']),
                    placement_y=placement['y'] if placement else '',
                    placement_engine=placement['engine'] if placement else '',
                    landing_outcome=outcome,
                    first_same_area_landing=landing['frame'] if landing else '',
                    landing_x=world_x(landing) if landing else '', landing_y=landing['y'] if landing else '',
                    first_autoclimb_sample=auto['frame'] if auto else '',
                    first_ready_after_autoclimb=post_auto['frame'] if post_auto else '',
                    future_destination_at_post_autoclimb_ready=post_auto['destination'] if post_auto else '',
                    first_ending_routine_sample=ending['frame'] if ending else '',
                    ending_engine=ending['engine'] if ending else '',
                    first_correct_next_level_ready=next_ready['frame'] if next_ready else '',
                    next_ready_future_pointer_matches_reference=bool(next_ready and all(
                        next_ready[key] == reference[key] for key in ['destination', 'entrance'])),
                    final_world=rows[-1]['world'], final_level=rows[-1]['level'],
                    final_mode=rows[-1]['mode'], final_task=rows[-1]['task'],
                    final_engine=rows[-1]['engine'], final_x=world_x(rows[-1]), final_y=rows[-1]['y'],
                    terminal_ram_sha256=digest(terminal))
                results.append(result)
                selected = [('branch', branch), ('first', rows[0]), ('placement', placement),
                            ('first_same_area_landing', landing), ('placement_followup_stop', stop),
                            ('autoclimb', auto), ('ready_after_autoclimb', post_auto),
                            ('ending_routine', ending), ('next_level_ready', next_ready), ('last', rows[-1])]
                for event, row in selected:
                    if row:
                        checkpoints.append(dict(batch=directory.name, id=ident, event=event,
                                                **{key: row[key] for key in FIELDS}))
        assert seen == expected_ids
        runs.append(dict(batch=directory.name, manifest=manifest, manifest_sha256=sha(path),
            config=config, config_path=str(config_path.relative_to(ROOT)),
            branch_ram_sha256=sha(directory / 'branch-ram.hex'),
            branch_screenshot_sha256=sha(directory / 'branch.png'),
            controls='Complete savestates restored; baseline repeat and explicit noop terminal RAM match. '
                     'Exported movies match configured edits byte for byte, preserving reset/controller2.'))
    assert runs, arm_name
    explicit = [row for row in results if row['explicit']]
    summary = dict(schema_version=1, status='native_screening', arm=arm_name,
        explicit_entries=len(explicit), distinct_explicit_movie_hashes=len({row['movie_sha256'] for row in explicit}),
        automatic_controls=sum(run['manifest']['automatic_controls'] for run in runs),
        landing_outcomes=dict(sorted(Counter(row['landing_outcome'] for row in explicit).items())),
        explicit_observed_placements=sum(bool(row['placement_frame']) for row in explicit),
        explicit_same_area_landings=sum(bool(row['first_same_area_landing']) for row in explicit),
        explicit_autoclimb_samples=sum(bool(row['first_autoclimb_sample']) for row in explicit),
        explicit_ready_after_autoclimb=sum(bool(row['first_ready_after_autoclimb']) for row in explicit),
        explicit_correct_next_level=sum(bool(row['first_correct_next_level_ready']) for row in explicit),
        reference_next_level_ready=reference, reference_trace_sha256=reference_hash,
        definition='Placement is target world-X with facing0/state3 in the intended world/level. '
                   'A same-area landing must follow in engine8/state0/y_high1 before death, loading, '
                   'world/level/type change or auto-climb. Changes to future destination alone do not end the segment. '
                   'High auto-climb and readiness after initialization are separate; no active-area ID is inferred '
                   'from AreaPointer/destination. Inherited branch placements are marked explicitly. '
                   'Next-level readiness requires the intended world/level and normal control plus the '
                   'reference entrance pose/type; future destination/entrance bytes are compared diagnostically.',
        limitations='After-frame native observations. Full emulator state is not identified by terminal RAM. '
                    'Independent FCEUX checks and full-run timing are separate. Beam expansions are excluded.',
        runs=runs, summarizer_sha256=sha(Path(__file__)))
    return {'results.csv': csv_text(results), 'evidence/checkpoints.csv': csv_text(checkpoints),
            'evidence/native-summary.json': json.dumps(summary, indent=2) + '\n'}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arm', choices=list(ARMS), action='append')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='Create new catalogs; refuse existing files.')
    mode.add_argument('--update', action='store_true', help='Explicit cumulative update, with recorded old/new hashes.')
    parser.add_argument('--reason', help='Required explanation for --update.')
    args = parser.parse_args()
    if args.update and not args.reason:
        parser.error('--update requires --reason')
    reference, reference_hash = reference_events()
    generated = []
    for arm in args.arm or ARMS:
        files, summary = catalog(arm, reference[arm], reference_hash)
        root = HERE / arm
        history_path = root / 'evidence/catalog-history.json'
        hashes = {name: digest(content.encode()) for name, content in files.items()}
        if args.write:
            assert not history_path.exists() and not any((root / name).exists() for name in files), arm
            history = []
        else:
            history = json.loads(history_path.read_text())
            assert history and all((root / name).exists() for name in files), arm
            existing_hashes = {name: sha(root / name) for name in files}
            assert history[-1]['result_hashes'] == existing_hashes, ('catalog changed outside explicit update', arm)
            if args.update:
                old = json.loads((root / 'evidence/native-summary.json').read_text())
                current_runs = {run['batch']: run for run in summary['runs']}
                assert all(current_runs.get(run['batch']) == run for run in old['runs']), ('historical run changed', arm)
            else:
                assert hashes == existing_hashes, ('catalog needs explicit update', arm)
        if args.write or args.update:
            history.append(dict(revision=len(history) + 1,
                reason=args.reason if args.update else 'Initial catalog of completed native batches.',
                previous_hashes=history[-1]['result_hashes'] if history else {}, result_hashes=hashes,
                explicit_entries=summary['explicit_entries'], batches=[run['batch'] for run in summary['runs']]))
        generated.append((root, files, history_path, history, summary))
    for root, files, history_path, history, summary in generated:
        if args.write or args.update:
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            history_path.write_text(json.dumps(history, indent=2) + '\n')
        print(json.dumps({key: summary[key] for key in ['arm', 'explicit_entries',
            'distinct_explicit_movie_hashes', 'explicit_observed_placements', 'explicit_same_area_landings',
            'explicit_autoclimb_samples', 'explicit_correct_next_level']}))


if __name__ == '__main__':
    main()
