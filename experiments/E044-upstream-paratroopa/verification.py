#!/usr/bin/env python3
"""Independently check saved E044 replay evidence; never run gameplay."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / 'local/experiments/E044/fceux-hold5-001'
NATIVE = ROOT / 'local/experiments/E044/observed-001'
HOOKS = {'stomp_entry': 0xd969, 'demote_before': 0xd9b9,
         'demote_after': 0xd9bb, 'bounce_before': 0xd9f1, 'bounce_after': 0xd9f5}
FIELDS = {
    'world': 0x75f, 'level': 0x75c, 'mode': 0x770, 'task': 0x772,
    'engine': 0x0e, 'area_type': 0x74e, 'pointer': 0x750, 'entrance': 0x751,
    'y': 0xce, 'yhigh': 0xb5, 'yspeed': 0x9f, 'state': 0x1d,
    'speed': 0x57, 'cached_speed': 0x700, 'force': 0x705,
    'facing': 0x33, 'moving': 0x45, 'collision': 0x490, 'side_timer': 0x785,
    'y_fraction': 0x433, 'y_dummy': 0x416, 'gravity': 0x709,
    'fall_gravity': 0x70a, 'jump_origin_y': 0x708, 'jump_origin_page': 0x707,
    'minimum_jump': 0x706, 'previous_ab': 0x0d, 'frame_counter': 0x09,
    'enemy0_flag': 0x0f, 'enemy0_id': 0x16, 'enemy0_state': 0x1e,
    'enemy0_collision': 0x491,
}
SELECTED = (16036, 16068, 16069, 16070, 16085, 16086, 16087, 16120)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def decode(raw):
    assert re.fullmatch('[0-9a-f]{4096}', raw), 'Expected exactly2048 RAM bytes'
    return bytes.fromhex(raw)


def state(frame, ram):
    row = dict(frame=frame, **{name: ram[address] for name, address in FIELDS.items()})
    row['x'] = ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256
    row['camera'] = ram[0x71a] * 256 + ram[0x71c]
    row['separation'] = row['x'] - row['camera']
    row['ram_sha256'] = hashlib.sha256(ram).hexdigest()
    return row


def expect(row, **values):
    for key, value in values.items():
        assert row[key] == value, (row.get('frame'), row.get('site'), key, row[key], value)


def csv_bytes(data):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    return stream.getvalue().encode()


def build():
    plan = load(HERE / 'verification-plan.json')
    validation = load(RUN / 'validation.json')
    chain = load(ROOT / 'toolchain.json')
    assert validation['status'] == 'complete' and validation['original_start'] is True
    assert validation['source_commit'] == 'f3e23408fa403e6a13ad3f98de6af4a80319056e'
    assert validation['source_dirty'] is False and validation['new_input_histories'] == 0
    assert (plan['first'], plan['last'], plan['full_ram_pairs']) == (16036, 16120, 85)
    assert (validation['first'], validation['last']) == (16036, 16120)
    assert validation['plan_sha256'] == sha(HERE / 'verification-plan.json')
    for name, digest in plan['files_sha256'].items():
        assert sha(ROOT / name) == digest, name
    paths = dict(movie=ROOT / plan['movie'], rom=ROOT / chain['baseline']['local_rom_path'],
                 emulator=Path(chain['fceux']['binary_path']), driver=HERE / 'verify.py',
                 worker=HERE / 'verify.lua')
    assert validation['movie'] == plan['movie']
    assert set(validation['hashes']) == set(paths)
    for key, path in paths.items():
        assert validation['hashes'][key] == sha(path), key
    assert sha(paths['movie']) == plan['movie_sha256']
    assert sha(paths['rom']) == plan['rom_sha256'] == chain['baseline']['rom_file_sha256']
    assert sha(paths['emulator']) == chain['fceux']['binary_sha256']
    assert validation['command'] == [str(paths['emulator']), '--sound', '0', '--pal', '0',
        '--newppu', '0', '--no-config', '1', '--playmov', str(paths['movie']),
        '--loadlua', str(paths['worker']), str(paths['rom'])]
    assert (RUN / 'complete.txt').read_bytes() == b'ok\n'
    assert set(validation['outputs_sha256']) == {p.name for p in RUN.iterdir()
                                               if p.is_file() and p.name != 'validation.json'}
    for name, digest in validation['outputs_sha256'].items():
        assert sha(RUN / name) == digest, name
    config = (RUN / 'config/fceux.cfg').read_text()
    assert re.search(r'^SDL\.PAL = 0$', config, re.MULTILINE)
    assert re.search(r'^SDL\.NewPPU = 0$', config, re.MULTILINE)

    # Reconstruct the one declared input difference without importing an execution driver.
    parent = ROOT / chain['baseline']['movie_path']
    assert sha(parent) == chain['baseline']['movie_sha256']
    original, changed = parent.read_bytes().splitlines(keepends=True), paths['movie'].read_bytes().splitlines(keepends=True)
    indices = [i for i, line in enumerate(original) if line.startswith(b'|')]
    assert len(indices) == 17868 and len(changed) == len(original)
    assert [i for i, (a, b) in enumerate(zip(original, changed)) if a != b] == [indices[16040]]
    before, after = original[indices[16040]].split(b'|'), changed[indices[16040]].split(b'|')
    assert before[:2] == after[:2] and before[3:] == after[3:]
    assert before[2] == b'........' and after[2] == b'.......A'
    assert original[indices[0]].startswith(b'|1|')
    assert all(original[i].split(b'|')[1] == b'0' for i in indices[1:])
    assert not any(line.startswith(b'savestate ') for line in changed)

    worker = paths['worker'].read_text()
    declared = {name: int(address, 16) for address, name in
                re.findall(r"\{0x([0-9a-f]+),'([^']+)'\}", worker)}
    assert declared == HOOKS == {name: int(value, 16) for name, value in plan['hooks'].items()}
    assert 'emu.setreadonly(true)' in worker
    listing = (ROOT / 'local/reference/smb1-disassembly/smb1.lst').read_text()
    opcodes = {'stomp_entry': 'B5 16', 'demote_before': '95 16',
               'demote_after': 'A0 00', 'bounce_before': 'A9 FC', 'bounce_after': '60'}
    for name, address in HOOKS.items():
        assert re.search(rf'^0{address:04X} {opcodes[name]}\s', listing, re.MULTILINE), name

    observed_rows = rows(RUN / 'trace.csv')
    assert [int(r['frame']) for r in observed_rows] == list(range(16036, 16121))
    observed = {int(r['frame']): decode(r['ram_hex']) for r in observed_rows}
    native_rows = [r for r in rows(NATIVE / 'geometry-ram.csv') if r['trial_id'] == 'hold-5']
    assert [int(r['frame']) for r in native_rows] == list(range(16037, 16421))
    native = {int(r['frame']): decode(r['ram_hex']) for r in native_rows}
    native[16036] = decode((NATIVE / 'branch-ram.hex').read_text().strip())
    for frame, ram in observed.items():
        assert ram == native[frame], frame
    native_report = load(NATIVE / 'observation.json')
    pilot_path = ROOT / 'local/experiments/E044/pilot-001/run.json'
    pilot = load(pilot_path)
    assert native_report['status'] == pilot['status'] == 'complete'
    assert native_report['source_run_sha256'] == sha(pilot_path)
    assert pilot['candidate_sha256']['hold-5.fm2'] == sha(paths['movie'])

    selected = [state(frame, observed[frame]) for frame in SELECTED]
    by_frame = {r['frame']: r for r in selected}
    expect(by_frame[16068], enemy0_id=14, enemy0_collision=0)
    expect(by_frame[16069], enemy0_id=0, enemy0_collision=1, yspeed=252,
           x=2186.0625, y=168, speed=40, gravity=144, fall_gravity=144, engine=8)
    expect(by_frame[16086], x=2228.5625, y=176, state=0, speed=40, cached_speed=40,
           force=88, facing=2, moving=1, collision=255, side_timer=0, camera=2116)
    assert next(frame for frame in range(16070, 16121) if observed[frame][0x1d] == 0) == 16086

    raw_hooks = rows(RUN / 'hooks.csv')
    assert [(int(r['frame']), r['site'], int(r['cpu_x'])) for r in raw_hooks] == [
        (16069, name, 0) for name in HOOKS]
    hooks, memories = [], {}
    for sequence, raw in enumerate(raw_hooks, 1):
        memory = decode(raw['ram_hex'])
        memories[raw['site']] = memory
        registers = {key: int(raw[key]) for key in ('cpu_a', 'cpu_x', 'cpu_y', 'cpu_p')}
        assert all(0 <= value <= 255 for value in registers.values())
        row = dict(sequence=sequence, site=raw['site'], address=f"0x{HOOKS[raw['site']]:04x}",
                   **registers, **state(int(raw['frame']), memory))
        expect(row, x=2186.0625, y=168, speed=40, cached_speed=40, engine=8,
               world=7, level=3, area_type=3, pointer=101, entrance=1,
               gravity=144, fall_gravity=144, y_fraction=0, y_dummy=144)
        hooks.append(row)
    assert [r['enemy0_id'] for r in hooks] == [14, 14, 0, 0, 0]
    assert [r['yspeed'] for r in hooks] == [4, 4, 4, 4, 252]
    for before, after, address in [('demote_before', 'demote_after', 0x16),
                                    ('bounce_before', 'bounce_after', 0x9f)]:
        assert [i for i, (a, b) in enumerate(zip(memories[before], memories[after])) if a != b] == [address]
    for address in (0x433, 0x416, 0x706, 0x707, 0x708, 0x709, 0x70a):
        assert len({memory[address] for memory in memories.values()}) == 1
    assert validation['full_ram_pairs'] == len(observed) == 85
    assert validation['compared_ram_bytes'] == 85 * 2048
    assert validation['decisive_hook_count'] == validation['observed_hook_count'] == len(hooks) == 5

    artifacts = {'fceux-selected-states.csv': csv_bytes(selected),
                 'fceux-selected-hooks.csv': csv_bytes(hooks)}
    report = dict(
        id='E044', status='verified_selected_stomp_and_landing', original_start=True,
        movie=plan['movie'], movie_sha256=sha(paths['movie']), changed_input_rows=[16041],
        new_gameplay_executed_by_checker=0, new_input_histories=0,
        replay_source=dict(commit=validation['source_commit'], dirty=validation['source_dirty']),
        native_source=pilot['source'], settings=dict(PAL=0, NewPPU=0),
        coverage=dict(first=16036, last=16120, full_ram_pairs=85, bytes_per_snapshot=2048,
                      compared_ram_bytes=174080, executed_hooks=5,
                      selected_states=len(selected), selected_hooks=len(hooks)),
        mechanism=dict(stomp_frame=16069, enemy_slot=0, enemy_id_before=14, enemy_id_after=0,
                       hook_order=list(HOOKS), bounce_speed_raw=252, preserved_gravity=144,
                       first_ground_after_stomp=16086, ground_x=2228.5625, ground_y=176,
                       ground_raw_speed=40, ground_cached_speed=40),
        qualification='Verifies this selected original-start contact and landing window only; '
                      'no earlier room, full-run timing, complete machine-state equivalence or record claim.',
        source_files_sha256={str(path.relative_to(ROOT)): sha(path) for path in (
            HERE / 'verification-plan.json', RUN / 'validation.json', RUN / 'trace.csv',
            RUN / 'hooks.csv', RUN / 'complete.txt', RUN / 'config/fceux.cfg',
            NATIVE / 'geometry-ram.csv', NATIVE / 'branch-ram.hex', NATIVE / 'observation.json', pilot_path)},
        replay_dependency_hashes=validation['hashes'],
        checked_replay_outputs=validation['outputs_sha256'], checker_sha256=sha(Path(__file__)),
        evidence_sha256={name: hashlib.sha256(data).hexdigest() for name, data in artifacts.items()})
    artifacts['fceux-verification.json'] = (json.dumps(report, indent=2) + '\n').encode()
    return artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write compact evidence after all checks pass.')
    args = parser.parse_args()
    for name, raw in build().items():
        path = HERE / 'evidence' / name
        if args.write:
            path.write_bytes(raw)
        else:
            assert path.read_bytes() == raw, f'Stale compact evidence: {path}'
    print('E044:85 full RAM pairs,5 executed stomp hooks and the full-speed landing verified; no gameplay.')


if __name__ == '__main__':
    main()
