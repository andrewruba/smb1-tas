#!/usr/bin/env python3
"""Pinned original-start E059 replay; read-only Lua, explicit physics comparison."""
import argparse
import csv
import datetime
import hashlib
import json
import os
import signal
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 12160
EPISODE = 'left10-jump12125-h8'
NATIVE_BRANCH = 12107
NATIVE_END = 12220
COMPARE_FRAMES = LIMIT - NATIVE_BRANCH
PARENT_SHA = '1da72d804dc6e254342c21645c44e0939d460a6dd149087bbdd50f3789079108'
MOVIE_SHA = '36fefffbb88504190398e4e12ab230e10b7c37099fcfa0eeaccac208a5a13609'
ROM_SHA = 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
FCEUX = Path('/opt/homebrew/Cellar/fceux/2.8.0/libexec/fceux')
FCEUX_SHA = '7f8c4de60471037d7122dc9ca8801987fcdf186736c7d081d576260ddd8b9a05'
ROM = ROOT / 'roms/Super Mario Bros. (Japan, USA).nes'
DEFINITION = HERE / 'definition-verification.json'
FRAMES = list(range(1, 33)) + list(range(12037, LIMIT + 1))
# Raw bytes remain separately named; signed and combined coordinates are derived below.
FIELDS = {
    'world': 0x75f, 'level': 0x75c, 'mode': 0x770, 'task': 0x772, 'engine': 0xe,
    'area_type': 0x74e, 'selected_pointer': 0x750, 'selected_entrance': 0x751,
    'internal_counter': 0x9, 'state': 0x1d, 'facing': 0x33, 'moving': 0x45,
    'x_page': 0x6d, 'x': 0x86, 'x_fraction': 0x400, 'vx_raw': 0x57,
    'x_force': 0x705, 'cached_speed': 0x700, 'running_speed': 0x703,
    'y': 0xce, 'y_high': 0xb5, 'vy_raw': 0x9f, 'y_fraction': 0x433,
    'y_dummy': 0x416, 'vertical_force': 0x709, 'fall_force': 0x70a,
    'camera_page': 0x71a, 'camera_x': 0x71c, 'scroll_lock': 0x723,
    'collision': 0x490, 'side_timer': 0x785, 'previous_ab': 0xd,
    'saved_pad': 0x6fc, 'interval': 0x77f, 'timer_control': 0x747,
    'stomp_timer': 0x791, 'injury_timer': 0x79e, 'player_size': 0x754,
    'player_status': 0x756, 'player_box_control': 0x499,
    'enemy_flag4': 0x13, 'enemy_id4': 0x1a, 'enemy_state4': 0x22,
    'enemy_page4': 0x72, 'enemy_x4': 0x8b, 'enemy_x_fraction4': 0x405,
    'enemy_y4': 0xd3, 'enemy_y_high4': 0xba, 'enemy_vx4_raw': 0x5c,
    'enemy_vy4_raw': 0xa4, 'enemy_y_fraction4': 0x438, 'enemy_y_dummy4': 0x41b,
    'enemy_collision4': 0x495, 'enemy_box_control4': 0x49e,
    'enemy_dir4': 0x4a, 'enemy_interval4': 0x79a, 'enemy_frame_timer4': 0x78e,
}
for prefix, address in (('player_box', 0x4ac), ('enemy_box4', 0x4c0)):
    for i, edge in enumerate(('left', 'top', 'right', 'bottom')):
        FIELDS[prefix + '_' + edge] = address + i


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def resolve(path):
    return (ROOT / path).resolve()


def movie_rows(path):
    result, header = [], []
    for line in Path(path).read_text().splitlines():
        if not line.startswith('|'):
            header.append(line)
            continue
        parts = line.split('|')
        assert len(parts) == 6 and parts[0] == parts[-1] == ''
        assert parts[4] == '', 'Only the pinned two-standard-controller movie is supported'
        command = int(parts[1]); assert command in (0, 1, 2)
        ports = []
        for buttons in parts[2:4]:
            assert len(buttons) == 8
            assert all(c in ('.', ' ', expected) for c, expected in zip(buttons, 'RLDUTSBA'))
            ports.append(sum(1 << (7-i) for i, c in enumerate(buttons) if c not in '. '))
        result.append((command, *ports))
    assert len(result) == 17868 and result[0][0] == 1
    assert all(row[0] == 0 for row in result[1:]), 'No later reset/power command in selected history'
    assert 'palFlag 0' in header and 'romChecksum base64:jjYwGG411HcjG/j9UOVM3Q==' in header
    return header, result


def decode(ram):
    assert len(ram) == 2048
    out = {name: ram[address] for name, address in FIELDS.items()}
    for raw in ('vx_raw', 'vy_raw', 'enemy_vx4_raw', 'enemy_vy4_raw'):
        out[raw.removesuffix('_raw') + '_signed'] = out[raw] if out[raw] < 128 else out[raw]-256
    out['player_x_fixed256'] = (out['x_page']*256 + out['x'])*256 + out['x_fraction']
    out['enemy_x4_fixed256'] = (out['enemy_page4']*256 + out['enemy_x4'])*256 + out['enemy_x_fraction4']
    out['camera_world_x'] = out['camera_page']*256 + out['camera_x']
    return out


def check(movie_arg=None, native_arg=None, episode_arg=None):
    definition = json.loads(DEFINITION.read_text())
    assert definition['id'] == 'E059'
    movie = resolve(definition['movie']['path'])
    native = resolve(definition['native']['run'])
    episode = definition['native']['episode']
    assert episode == EPISODE and definition['movie']['sha256'] == MOVIE_SHA
    assert movie.parent == HERE / 'candidates', 'Use a retained experiment movie'
    assert native.parent == ROOT / 'local/experiments/E059'
    if movie_arg is not None: assert movie_arg.resolve() == movie
    if native_arg is not None: assert native_arg.resolve() == native
    if episode_arg is not None: assert episode_arg == episode
    pins = {resolve(path): digest for path, digest in definition['hashes_sha256'].items()}
    required = {movie, HERE / 'verify.py', HERE / 'verify.lua', ROOT / 'toolchain.json',
                ROOT / 'external/smb1-disassembly/src/ram.asm', ROM, FCEUX,
                native / 'run.json', native / 'trace.csv', native / 'episodes.csv',
                native / 'candidates' / (episode + '.fm2')}
    assert required <= set(pins), 'Definition omits required provenance pins'
    for path, digest in pins.items(): assert sha(path) == digest, f'Changed pin: {path}'
    assert sha(movie) == MOVIE_SHA and sha(ROM) == ROM_SHA and sha(FCEUX) == FCEUX_SHA
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    assert runtime['fceux']['binary_sha256'] == FCEUX_SHA
    assert runtime['baseline']['rom_file_sha256'] == ROM_SHA
    manifest = json.loads((native / 'run.json').read_text())
    assert manifest['status'] == 'complete' and manifest['schema_version'] == 3
    assert manifest['hashes_sha256']['rom'] == ROM_SHA
    assert manifest['candidate_sha256'][episode + '.fm2'] == MOVIE_SHA
    for name in ('trace.csv', 'episodes.csv'):
        assert sha(native / name) == manifest['outputs_sha256'][name]
    assert (native / 'candidates' / (episode + '.fm2')).read_bytes() == movie.read_bytes()
    config = manifest['config']
    assert config['branch_frame'] == NATIVE_BRANCH and config['end_frame'] == NATIVE_END
    trial = [t for t in config['trials'] if t['id'] == episode]; assert len(trial) == 1
    parent = Path(manifest['movie']).resolve()
    assert parent in pins and sha(parent) == manifest['hashes_sha256']['movie'] == PARENT_SHA
    header, expected = movie_rows(parent); actual_header, actual = movie_rows(movie)
    assert header == actual_header
    expected = list(expected)
    for edit in trial[0]['edits']:
        buttons = edit['buttons']
        assert len(buttons) == 8 and all(c in ('.', expected) for c, expected in zip(buttons, 'RLDUTSBA'))
        mask = sum(1 << (7-i) for i, c in enumerate(buttons) if c != '.')
        for frame in range(edit['frame'], edit['frame'] + edit['length']):
            assert NATIVE_BRANCH < frame <= NATIVE_END
            command, _, p2 = expected[frame-1]
            expected[frame-1] = (command, mask, p2)
    assert actual == expected, 'Selected full movie does not match native controller edits'
    observed = {}
    for row in rows(native / 'trace.csv'):
        if row['episode_id'] != episode: continue
        frame = int(row['frame']); assert frame not in observed
        observed[frame] = bytes.fromhex(row['ram_hex']); assert len(observed[frame]) == 2048
    assert sorted(observed) == list(range(NATIVE_BRANCH+1, NATIVE_END+1))
    terminals = [r for r in rows(native / 'episodes.csv') if r['episode_id'] == episode]
    assert len(terminals) == 1 and int(terminals[0]['end_frame']) == NATIVE_END
    assert bytes.fromhex(terminals[0]['terminal_ram_hex']) == observed[NATIVE_END]
    return definition, movie, native, {f: ram for f, ram in observed.items() if f <= LIMIT}, actual


def validate(out, native_ram, expected_inputs):
    assert not (out / 'failure.txt').exists(), 'Worker failure file exists'
    complete = json.loads((out / 'complete.json').read_text())
    assert complete['actual_completed_frames'] == complete['end_counter'] == LIMIT
    assert 1 <= complete['yield_calls'] <= LIMIT+8
    sequence = rows(out / 'sequence.csv')
    assert [int(r['sequence']) for r in sequence] == list(range(1, len(sequence)+1))
    assert len(sequence) == complete['sequence_rows'] <= 6*LIMIT+64
    before, after, calls, returns = {}, {}, {}, {}
    completed_owners = set(); active = None; bootstrap = 0; starts = []
    for row in sequence:
        owner, kind, n = int(row['owner']), row['kind'], int(row['sequence'])
        counter = int(row['emulator_counter']); assert 0 <= counter <= LIMIT
        if kind == 'before':
            assert active is None and owner > 0 and owner not in before
            before[owner] = row; active = owner
        elif kind == 'after':
            assert owner == (active or 0)
            if counter == 0:
                assert not after; bootstrap += 1
            else:
                assert active is not None and counter == len(after)+1
                assert owner not in completed_owners and int(before[owner]['sequence']) < n
                after[counter] = row; completed_owners.add(owner)
            active = None
        elif kind in ('yield_call', 'yield_return'):
            dest = calls if kind == 'yield_call' else returns
            k = int(row['yield_call']); assert k not in dest; dest[k] = n
        else:
            assert kind == 'start'; starts.append(row)
    assert len(starts) == 1 and int(starts[0]['emulator_counter']) == 0
    assert active is None and set(after) == set(range(1, LIMIT+1))
    assert len(before) == complete['before_callbacks'] <= LIMIT+2
    assert list(before) == list(range(1, len(before)+1))
    assert bootstrap == complete['bootstrap_after_callbacks'] <= 2
    assert set(calls) == set(returns) == set(range(1, complete['yield_calls']+1))
    assert all(calls[k] < returns[k] for k in calls)
    assert all(returns[k] < calls[k+1] for k in range(1, complete['yield_calls']))
    observed = rows(out / 'trace.csv')
    assert [int(r['frame']) for r in observed] == FRAMES
    assert len(observed) == complete['trace_rows'] == 156
    physics_diffs, ram_diffs, comparison_rows = [], {}, []
    keys = list(decode(bytes(2048)))
    with (out / 'decoded.csv').open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=['frame', 'owner', 'command', 'p1', 'p2']+keys)
        writer.writeheader()
        for row in observed:
            frame = int(row['frame']); assert int(row['owner']) == int(after[frame]['owner'])
            ram = bytes.fromhex(row['ram_hex']); data = decode(ram)
            command, p1, p2 = expected_inputs[frame-1]
            writer.writerow(dict(frame=frame, owner=row['owner'], command=command, p1=p1, p2=p2, **data))
            if frame not in native_ram: continue
            baseline = native_ram[frame]; reference = decode(baseline)
            different = [k for k in keys if data[k] != reference[k]]
            physics_diffs.extend(dict(frame=frame, field=k, native=reference[k], fceux=data[k]) for k in different)
            changed_bytes = [a for a in range(2048) if ram[a] != baseline[a]]
            comparison_rows.append(dict(frame=frame, physics_differences=len(different), raw_byte_differences=len(changed_bytes)))
            for address in changed_bytes:
                key = f'0x{address:04x}'; ram_diffs[key] = ram_diffs.get(key, 0)+1
    assert len(comparison_rows) == COMPARE_FRAMES
    comparison = dict(scope='Explicit decoded player/camera/timer/slot4 physics; full RAM differences reported, not assumed equal',
        compared_frames=COMPARE_FRAMES, fields_per_frame=len(keys), compared_values=COMPARE_FRAMES*len(keys),
        physics_match=not physics_diffs, physics_mismatches=physics_diffs,
        raw_ram_differing_addresses=ram_diffs,
        raw_ram_differing_bytes=sum(r['raw_byte_differences'] for r in comparison_rows), frames=comparison_rows)
    (out / 'comparison.json').write_text(json.dumps(comparison, indent=2)+'\n')
    assert not physics_diffs, f'{len(physics_diffs)} decoded native/FCEUX mismatches; see comparison.json'
    assert sha(out / 'movie.fm2') == MOVIE_SHA
    return dict(**complete, decoded_comparison=dict(frames=COMPARE_FRAMES, fields=len(keys), values=COMPARE_FRAMES*len(keys), match=True),
        full_ram_comparison='diagnostic only', raw_ram_differing_bytes=comparison['raw_ram_differing_bytes'],
        before_counter_minus_after=sorted({int(before[int(a['owner'])]['emulator_counter'])-f for f,a in after.items()}),
        terminal_ram_sha256=hashlib.sha256(bytes.fromhex(observed[-1]['ram_hex'])).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--movie', type=Path)
    parser.add_argument('--native-run', type=Path)
    parser.add_argument('--episode', choices=[EPISODE])
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    definition, movie, native, native_ram, inputs = check(args.movie, args.native_run, args.episode)
    definition_sha = sha(DEFINITION)
    if args.check:
        assert args.out is None
        print(f'E059 verification definition: {len(definition["hashes_sha256"])} pins, 17868 input rows, 12160 completed frames, 156 samples, 53 native pairs; no emulator started.')
        return
    assert args.movie is not None and args.out is not None
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    status = subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True)
    assert not status, 'Commit the frozen verification definition before execution'
    out = args.out.resolve(); assert out.parent == ROOT / 'local/experiments/E059'
    out.mkdir(parents=True, exist_ok=False)
    copied = out / 'movie.fm2'; copied.write_bytes(movie.read_bytes())
    config = out / 'config'; config.mkdir()
    (config / 'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out / 'qt-config/TasEmulators.org'; qt.mkdir(parents=True)
    (qt / 'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command = [str(FCEUX), '--sound', '0', '--pal', '0', '--newppu', '0', '--no-config', '1',
               '--playmov', str(copied), '--loadlua', str(HERE / 'verify.lua'), str(ROM)]
    start = dict(experiment='E059', kind='original-start selected-movie diagnostic', original_start=True,
        started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), source=dict(commit=commit, dirty=False),
        command=command, movie=str(movie.relative_to(ROOT)), native_run=str(native.relative_to(ROOT)), episode=EPISODE,
        limit=LIMIT, trace_windows=[[1,32],[12037,LIMIT]], trace_rows=156,
        input_policy='Exact complete selected FM2 commands and both ports; no joypad or memory writes in observer',
        hashes_sha256={**definition['hashes_sha256'], 'definition-verification.json': sha(DEFINITION),
                       'movie.fm2': sha(copied), 'fceux_config': sha(config/'fceux.cfg'), 'qt_config': sha(qt/'fceux.ini')})
    (out/'start.json').write_text(json.dumps(start, indent=2)+'\n')
    report = dict(status='running', start_sha256=sha(out/'start.json'), actual_completed_frames_verified=False)
    (out/'run.json').write_text(json.dumps(report, indent=2)+'\n')
    process = None; began = time.monotonic()
    try:
        with (out/'run.log').open('w') as log:
            process = subprocess.Popen(command, cwd=ROOT, start_new_session=True,
                env=dict(os.environ, E059_VERIFY_OUT=str(out), FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log, stderr=subprocess.STDOUT)
            report['child_pid'] = process.pid
            while process.poll() is None:
                if (out/'failure.txt').exists(): raise RuntimeError((out/'failure.txt').read_text())
                text = (out/'run.log').read_text(errors='replace')
                if 'Lua thread bombed out' in text or 'Lua error' in text: raise RuntimeError('Lua error detected')
                if time.monotonic()-began > 180: raise TimeoutError('180-second replay limit')
                time.sleep(0.1)
            assert process.returncode == 0, f'FCEUX exit {process.returncode}'
        text = (out/'run.log').read_text(errors='replace')
        assert 'Lua thread bombed out' not in text and 'Lua error' not in text
        assert sha(DEFINITION) == definition_sha, 'Verification definition changed during replay'
        check(args.movie, args.native_run, args.episode)
        report.update(validate(out, native_ram, inputs))
        report.update(status='complete', actual_completed_frames_verified=True)
    except Exception as error:
        report.update(status='failed', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        if process is not None and process.poll() is None:
            try: os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError: pass
            try: process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                try: os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                process.wait()
        report['elapsed_seconds'] = time.monotonic()-began
        report['exit_code'] = process.returncode if process is not None else None
        report['outputs_sha256'] = {p.name: sha(p) for p in out.iterdir() if p.is_file() and p.name != 'run.json'}
        (out/'run.json').write_text(json.dumps(report, indent=2)+'\n')
    print('E059: 12160 completed frames, 156 RAM samples, 53 decoded native comparisons passed.')


if __name__ == '__main__':
    main()
