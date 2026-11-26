#!/usr/bin/env python3
"""Check saved E043 FCEUX evidence; never launch an emulator or change inputs."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / 'local/experiments/E043/fceux-donor-001'
EVIDENCE = HERE / 'evidence'
HOOKS = {
    'vine_entry': 0xDE88, 'vine_placed': 0xDEBC,
    'switch_before': 0xB40A, 'switch_after': 0xB419,
    'offscreen_bits': 0xB005, 'clamp_before': 0xB013, 'clamp_after': 0xB023,
    'impede_entry': 0xDF4B, 'impede_reset': 0xDF66, 'impede_after': 0xDF8A,
    'ending_collision_test': 0xB2E3, 'star_task_increment': 0xB2EE,
    'star_task_after': 0xB2F1,
}
WRAP_ORDER = (
    'switch_before', 'switch_after', 'offscreen_bits', 'clamp_before',
    'clamp_after', 'impede_entry', 'impede_reset', 'impede_after',
    'ending_collision_test', 'star_task_increment', 'star_task_after',
)
FIELDS = {
    'world': 0x75F, 'level': 0x75C, 'mode': 0x770, 'task': 0x772,
    'engine': 0x0E, 'area_type': 0x74E, 'pointer': 0x750, 'entrance': 0x751,
    'y': 0xCE, 'yhigh': 0xB5, 'yspeed': 0x9F, 'state': 0x1D,
    'speed': 0x57, 'cached_speed': 0x700, 'force': 0x705,
    'facing': 0x33, 'moving': 0x45, 'collision': 0x490,
    'side_timer': 0x785, 'climb_timer': 0x789, 'scroll_lock': 0x723,
    'star_task': 0x746, 'flag_y': 0xD4, 'flag_collision_y': 0x70F,
    'interval': 0x77F, 'frame_counter': 0x09,
    'y_fraction': 0x433, 'y_dummy': 0x416,
}
SELECTED_FRAMES = (5135, 5136, 7584, 7585, 7586, 7645, 7646, 7647, 7648, 8641, 8642)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def decode(raw):
    assert re.fullmatch('[0-9a-f]{4096}', raw), 'Expected exactly 2048 RAM bytes'
    return bytes.fromhex(raw)


def xpos(memory):
    return memory[0x6D] * 256 + memory[0x86] + memory[0x400] / 256


def state(frame, memory):
    row = {'frame': frame, **{name: memory[address] for name, address in FIELDS.items()}}
    row['x'] = xpos(memory)
    row['camera'] = memory[0x71A] * 256 + memory[0x71C]
    row['separation'] = row['x'] - row['camera']
    row['ram_sha256'] = hashlib.sha256(memory).hexdigest()
    return row


def expect(row, **values):
    for key, value in values.items():
        assert row[key] == value, (row.get('frame'), row.get('site'), key, row[key], value)


def movie_headers(path):
    """Validate original disconnected-P2 rows without importing an execution driver."""
    headers = {}
    count = 0
    for line in path.read_bytes().splitlines():
        if line.startswith(b'|'):
            parts = line.decode('ascii').split('|')
            assert len(parts) == 6 and parts[0] == parts[3] == parts[4] == parts[5] == ''
            assert parts[1] == '0', 'Original donor contains no movie reset commands'
            assert len(parts[2]) == 8
            assert all(c in ('.', expected) for c, expected in zip(parts[2], 'RLDUTSBA'))
            count += 1
        elif line.strip():
            assert count == 0
            key, _, value = line.decode('utf-8').partition(' ')
            assert key not in headers or key == 'comment'
            headers[key] = value
    assert count == 24429 and headers['port1'] == '0' and 'savestate' not in headers
    assert headers['comment'] == 'author Mars608 & HappyLee'
    return headers, count


def csv_bytes(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def build():
    plan = load(HERE / 'verification-plan.json')
    validation = load(RUN / 'validation.json')
    provenance = load(HERE / 'source/provenance.json')
    chain = load(ROOT / 'toolchain.json')
    assert plan['new_input_trials'] == validation['new_input_trials'] == 0
    assert (plan['first'], plan['last']) == (1, 13000)
    assert (validation['first'], validation['last']) == (1, 13000)
    assert validation['status'] == 'complete' and validation['original_start'] is True
    assert validation['source'] == {
        'commit': '8b853df50ee8a7e5304d329d4b709c66b99acd36', 'dirty': False}
    assert validation['settings'] == {'PAL': 0, 'NewPPU': 0}
    for name, digest in plan['files_sha256'].items():
        assert sha(ROOT / name) == digest, name
    assert sha(ROOT / plan['native_failed_run']) == plan['native_failure_sha256']
    assert (RUN / 'complete.txt').read_bytes() == b'ok\n'
    movie = ROOT / plan['movie']
    assert validation['movie'] == provenance['tracked_movie'] == plan['movie']
    assert provenance['authors'] == ['Mars608', 'HappyLee']
    assert provenance['movie_sha256'] == sha(movie)
    headers, input_rows = movie_headers(movie)
    assert validation['movie_header'] == headers and provenance['input_rows'] == input_rows
    paths = dict(
        movie=movie, rom=ROOT / chain['baseline']['local_rom_path'],
        emulator=Path(chain['fceux']['binary_path']), driver=HERE / 'verify.py',
        worker=HERE / 'verify.lua', plan=HERE / 'verification-plan.json',
        parser=HERE / 'observe.py', game_source=ROOT / 'external/smb1-disassembly/src/prg.asm',
        game_listing=ROOT / 'local/reference/smb1-disassembly/smb1.lst',
        toolchain=ROOT / 'toolchain.json', harness=ROOT / 'scripts/try_inputs.py')
    assert set(validation['hashes']) == set(paths)
    for key, path in paths.items():
        assert validation['hashes'][key] == sha(path), key
    assert sha(paths['emulator']) == chain['fceux']['binary_sha256']
    assert sha(paths['rom']) == chain['baseline']['rom_file_sha256']
    expected_command = [str(paths['emulator']), '--sound', '0', '--pal', '0', '--newppu', '0',
                        '--no-config', '1', '--playmov', str(movie), '--loadlua',
                        str(paths['worker']), str(paths['rom'])]
    assert validation['command'] == expected_command
    assert set(validation['outputs']) == {'trace.csv', 'hooks.csv'}
    for name, digest in validation['outputs'].items():
        assert sha(RUN / name) == digest, name
    declared_hooks = {name: int(address, 16) for address, name in
                      re.findall(r"\{0x([0-9a-f]+),'([^']+)'\}", paths['worker'].read_text())}
    assert declared_hooks == HOOKS
    listing = paths['game_listing'].read_text()
    for address in HOOKS.values():
        assert re.search(rf'^0{address:04X} [0-9A-F]{{2}} ', listing, re.MULTILINE), hex(address)

    snapshots = {}
    first_events = {}
    with (RUN / 'trace.csv').open(newline='') as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ['frame', 'ram_hex']
        for expected_frame, raw in enumerate(reader, 1):
            frame = int(raw['frame'])
            assert frame == expected_frame and frame <= 13000, 'Trace order/coverage'
            memory = decode(raw['ram_hex'])
            snapshots[frame] = memory
            common = memory[0x770] == 1 and memory[0x772] == 3 and memory[0xB5] == 1
            in_four_one = common and memory[0x75F] == 3 and memory[0x75C] == 0
            events = {
                'four_one_ready': in_four_one and memory[0x0E] == 8 and memory[0x74E] == 1
                    and memory[0x6D] == 0 and memory[0x86] == 40 and memory[0xCE] == 176,
                'flag_contact': in_four_one and memory[0x0E] == 4,
                'ending_engine5': in_four_one and memory[0x0E] == 5,
                'star_task2': in_four_one and memory[0x746] == 2,
                'four_two_ready': common and memory[0x75F] == 3 and memory[0x75C] == 1
                    and memory[0x0E] == 8 and memory[0x74E] == 2 and memory[0x750] == 65
                    and memory[0x6D] == 0 and memory[0x86] == 40 and memory[0xCE] == 48,
            }
            for name, matched in events.items():
                if matched:
                    first_events.setdefault(name, frame)
    assert len(snapshots) == 13000 and set(snapshots) == set(range(1, 13001))
    assert first_events == dict(four_one_ready=5136, flag_contact=7585,
                               ending_engine5=7646, star_task2=7647, four_two_ready=8642)
    selected_states = [state(frame, snapshots[frame]) for frame in SELECTED_FRAMES]
    by_frame = {row['frame']: row for row in selected_states}
    expect(by_frame[7585], x=3593.5, camera=3351, separation=242.5, y=44,
           engine=4, state=3, moving=1, speed=0, cached_speed=24, climb_timer=24)
    expect(by_frame[7586], climb_timer=0, engine=4, flag_y=52)
    expect(by_frame[7646], x=3593.5, y=158, engine=5, state=3, moving=1,
           climb_timer=0, star_task=0, flag_y=170)
    expect(by_frame[7647], x=3350.5, camera=3351, y=158, engine=5, state=2,
           moving=1, speed=0, cached_speed=24, collision=254, side_timer=16, star_task=2)

    hooks = []
    hook_memory = {}
    previous_frame = 0
    with (RUN / 'hooks.csv').open(newline='') as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ['frame', 'site', 'cpu_a', 'cpu_x', 'cpu_y', 'cpu_p', 'ram_hex']
        for sequence, raw in enumerate(reader, 1):
            frame, site = int(raw['frame']), raw['site']
            assert previous_frame <= frame <= 13000 and frame >= 1 and site in HOOKS
            previous_frame = frame
            memory = decode(raw['ram_hex'])
            assert (memory[0x75F], memory[0x75C]) == (3, 0)
            assert memory[0x0E] in (4, 5, 8)
            assert memory[0x0E] != 8 or xpos(memory) >= 3500
            registers = {key: int(raw[key]) for key in ('cpu_a', 'cpu_x', 'cpu_y', 'cpu_p')}
            assert all(0 <= value <= 255 for value in registers.values())
            row = dict(sequence=sequence, site=site, address=f'0x{HOOKS[site]:04x}',
                       **registers, **state(frame, memory), scratch0=memory[0],
                       scratch2=memory[2], scratch3=memory[3], scratch4=memory[4],
                       scratch_pointer=memory[6] + 256 * memory[7])
            hooks.append(row)
            if frame == 7647:
                assert site not in hook_memory, 'Duplicate wrap hook'
                hook_memory[site] = memory
    wrap = [row for row in hooks if row['frame'] == 7647]
    assert tuple(row['site'] for row in wrap) == WRAP_ORDER, 'Exact executed wrap hook order'
    at = {row['site']: row for row in wrap}
    expect(at['switch_before'], x=3593.5, y=158, state=3, facing=1, moving=1,
           speed=0, cpu_x=0, climb_timer=24)
    expect(at['switch_after'], x=3607.5, y=158, speed=0)
    assert at['switch_after']['x'] - at['switch_before']['x'] == 14
    expect(at['offscreen_bits'], cpu_a=255, x=3607.5)
    expect(at['clamp_before'], cpu_y=0, x=3607.5, camera=3351)
    expect(at['clamp_after'], cpu_y=0, x=3351.5, y=158, moving=1, state=3)
    expect(at['impede_entry'], x=3351.5, y=158, state=2, moving=1,
           scratch0=1, scratch2=144, scratch3=0x61, scratch4=14,
           cpu_y=14, speed=0, collision=255)
    memory = hook_memory['impede_entry']
    tile_address = at['impede_entry']['scratch_pointer'] + memory[2]
    assert tile_address == 0x662 and memory[0x661] == memory[tile_address] == 0x61
    expect(at['impede_reset'], cpu_a=255, moving=1, scratch0=1)
    expect(at['impede_after'], x=3350.5, speed=0, side_timer=16,
           collision=254, star_task=0, moving=1)
    expect(at['ending_collision_test'], collision=254, star_task=0)
    expect(at['star_task_increment'], star_task=0, collision=254)
    expect(at['star_task_after'], star_task=1, collision=254)
    assert sum(row['site'] == 'star_task_increment' for row in hooks) == 1
    selected_hooks = [row for row in hooks if row['frame'] in (7585, 7646, 7647)]

    artifacts = {
        'fceux-selected-states.csv': csv_bytes(selected_states),
        'fceux-selected-hooks.csv': csv_bytes(selected_hooks),
    }
    report = dict(
        id='E043', status='verified_published_donor_mechanism', original_start=True,
        changed_input_histories=0, new_gameplay_executed_by_checker=0,
        attribution=dict(authors=provenance['authors'], submission=provenance['submission'],
                         publication=provenance['publication'], movie=plan['movie'],
                         movie_sha256=sha(movie), input_rows=input_rows,
                         category_limit=provenance['category_limit'],
                         emulator_discrepancy=provenance['emulator_discrepancy']),
        replay_source=validation['source'], settings=validation['settings'],
        coverage=dict(first=1, last=13000, contiguous_full_ram_frames=13000,
                      bytes_per_snapshot=2048, hook_rows=len(hooks),
                      hook_counts=dict(sorted(Counter(row['site'] for row in hooks).items())),
                      selected_states=len(selected_states), selected_hooks=len(selected_hooks)),
        first_events=first_events,
        mechanism=dict(wrap_frame=7647, hook_order=list(WRAP_ORDER),
                       before_x=3593.5, switch_x=3607.5, clamp_x=3351.5,
                       after_impede_x=3350.5, camera=3351, y=158, moving=1,
                       foot_nibble=14, foot_tile=97, last_foot_probe_address='0x0662',
                       foot_probe_tiles={'0x0661': 97, '0x0662': 97},
                       collision_after=254, star_task_instruction_after=1,
                       star_task_after_frame=2),
        native_comparison=dict(status='not_performed_by_this_checker',
                               scope='Separate adapter evidence owns cross-core comparison.'),
        qualification='Reproduces the attributed walkathon mechanism only. No edited inputs, '
                      'transferred setup, NTSC-warps timing gain, full-run gain or new-discovery claim.',
        low_contact_argument=dict(path=str((HERE / 'low-contact-source.md').relative_to(ROOT)),
                                  sha256=sha(HERE / 'low-contact-source.md'),
                                  status='Conditional source reasoning; no low-contact gameplay trial.'),
        source_files_sha256={str(path.relative_to(ROOT)): sha(path) for path in (
            HERE / 'verification-plan.json', HERE / 'source/provenance.json',
            RUN / 'validation.json', RUN / 'complete.txt', RUN / 'trace.csv', RUN / 'hooks.csv')},
        replay_dependency_hashes=validation['hashes'], checker_sha256=sha(Path(__file__)),
        evidence_sha256={name: hashlib.sha256(data).hexdigest() for name, data in artifacts.items()})
    artifacts['fceux-verification.json'] = (json.dumps(report, indent=2) + '\n').encode()
    return artifacts, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write compact evidence after all checks pass.')
    args = parser.parse_args()
    artifacts, report = build()
    for name, data in artifacts.items():
        path = EVIDENCE / name
        if args.write:
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data, f'Stale compact evidence: {path}'
    print(json.dumps(dict(status=report['status'], full_ram_frames=13000,
                          exact_wrap_hooks=len(WRAP_ORDER), new_input_histories=0,
                          evidence_written=args.write)))


if __name__ == '__main__':
    main()
