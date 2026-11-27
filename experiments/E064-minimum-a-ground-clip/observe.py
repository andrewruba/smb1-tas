#!/usr/bin/env python3
"""Read-only original-start observation of the official minimum-A movie."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 15000
WALL_SECONDS = 180
SITES = {
    'initialize_area', 'parse_destination', 'enemy_stomped', 'land',
    'pipe_entry_accepted', 'impede',
}
STAGE_FIELDS = (0x75f, 0x75c, 0x770, 0x772, 0x0e, 0x74e, 0x750, 0x751)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def validate_movie(archive, movie, info):
    with zipfile.ZipFile(archive) as package:
        assert package.namelist() == [info['zip_member']], 'unexpected archive member list'
        assert package.read(info['zip_member']) == movie.read_bytes(), 'archive mismatch'
    header = {}
    inputs = []
    for line in movie.read_bytes().decode('ascii').splitlines():
        if line.startswith('|'):
            parts = line.split('|')
            assert len(parts) == 6 and parts[0] == '' and parts[3:] == ['', '', '']
            assert parts[1] == '0', 'unexpected reset or other FM2 command'
            mask = parts[2]
            assert len(mask) == 8 and all(
                char in ('.', symbol) for char, symbol in zip(mask, 'RLDUTSBA')
            )
            inputs.append(mask)
        elif line:
            assert not inputs, 'header after input rows'
            key, separator, value = line.partition(' ')
            assert separator and key not in header
            header[key] = value
    required = {
        'version': '3', 'emuVersion': '22020', 'palFlag': '0', 'NewPPU': '0',
        'FDS': '0', 'fourscore': '0', 'microphone': '0', 'port0': '1',
        'port1': '0', 'port2': '0', 'romChecksum': 'base64:jjYwGG411HcjG/j9UOVM3Q==',
    }
    assert all(header.get(key) == value for key, value in required.items())
    assert not any(key.lower() in ('savestate', 'savestatefilename', 'binary') for key in header)
    assert len(inputs) == info['input_rows'] >= LIMIT
    startup = [(frame, mask) for frame, mask in enumerate(inputs[:197], 1) if mask != '........']
    assert startup == [(41, '....T...'), (197, 'RL....B.')]
    return header


def check():
    definition = json.loads((HERE / 'definition.json').read_text())
    assert definition['completed_frame_limit'] == LIMIT
    assert definition['wall_seconds'] == WALL_SECONDS
    assert definition['new_input_histories'] == 0 and definition['unchanged_replays'] == 1
    for path, digest in definition['hashes_sha256'].items():
        assert sha(ROOT / path) == digest, path
    donor = definition['donor']
    validate_movie(ROOT / donor['archive'], ROOT / donor['movie'], donor)
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    binary = Path(runtime['fceux']['binary_path'])
    rom = ROOT / runtime['baseline']['local_rom_path']
    assert sha(binary) == runtime['fceux']['binary_sha256']
    assert sha(rom) == runtime['baseline']['rom_file_sha256']
    return definition, binary, rom


def validate(out):
    assert not (out / 'failure.txt').exists()
    complete = json.loads((out / 'complete.json').read_text())
    assert complete['actual_completed_frames'] == complete['end_counter'] == LIMIT
    sequence = rows(out / 'sequence.csv')
    assert [int(r['sequence']) for r in sequence] == list(range(1, len(sequence) + 1))
    assert len(sequence) == complete['sequence_rows'] <= 6 * LIMIT + 64
    before, after, calls, returns = {}, {}, {}, {}
    active = None
    bootstrap = 0
    starts = []
    for row in sequence:
        owner, kind = int(row['owner']), row['kind']
        n, counter = int(row['sequence']), int(row['emulator_counter'])
        assert 0 <= counter <= LIMIT
        if kind == 'before':
            assert active is None and owner > 0 and owner not in before
            before[owner] = row
            active = owner
        elif kind == 'after':
            assert owner == (active or 0)
            if counter == 0:
                assert not after
                bootstrap += 1
            else:
                assert active is not None and counter == len(after) + 1
                assert int(before[owner]['sequence']) < n
                after[counter] = row
            active = None
        elif kind in ('yield_call', 'yield_return'):
            dest = calls if kind == 'yield_call' else returns
            k = int(row['yield_call'])
            assert k not in dest
            dest[k] = n
        else:
            assert kind == 'start'
            starts.append(row)
    assert len(starts) == 1 and int(starts[0]['emulator_counter']) == 0
    assert active is None and set(after) == set(range(1, LIMIT + 1))
    assert len(before) == complete['before_callbacks'] <= LIMIT + 2
    assert list(before) == list(range(1, len(before) + 1))
    assert bootstrap == complete['bootstrap_after_callbacks'] <= 2
    assert set(calls) == set(returns) == set(range(1, complete['yield_calls'] + 1))
    assert all(calls[k] < returns[k] for k in calls)
    assert all(returns[k] < calls[k + 1] for k in range(1, complete['yield_calls']))
    trace = rows(out / 'trace.csv')
    assert len(trace) == complete['trace_rows'] == LIMIT
    assert [int(row['frame']) for row in trace] == list(range(1, LIMIT + 1))
    assigned = {int(row['owner']): frame for frame, row in after.items()}
    for row in trace:
        assert assigned[int(row['owner'])] == int(row['frame'])
        assert len(bytes.fromhex(row['ram_hex'])) == 2048
    hooks = rows(out / 'hooks.csv')
    assert len(hooks) == complete['hook_rows'] <= 4 * LIMIT
    for row in hooks:
        owner = int(row['owner'])
        assert owner == 0 or owner in before
        assert 0 <= int(row['emulator_counter']) <= LIMIT
        assert row['site'] in SITES
        assert len(bytes.fromhex(row['ram_hex'])) == 2048
    return complete, timeline(trace, hooks, assigned)


def position(frame, ram):
    x = ram[0x6d] * 256 + ram[0x86] + (ram[0x400] >> 4) / 16
    camera = ram[0x71a] * 256 + ram[0x71c]
    return {
        'frame': frame, 'x': x, 'y': ram[0xce], 'y_high': ram[0xb5],
        'x_speed_raw': ram[0x57], 'y_speed_raw': ram[0x9f],
        'y_position_fraction': ram[0x416], 'y_speed_fraction': ram[0x433],
        'camera': camera, 'separation': x - camera, 'state': ram[0x1d],
        'size': ram[0x754], 'status': ram[0x756], 'side_timer': ram[0x785],
        'interval': ram[0x77f], 'screen_timer': ram[0x7a0],
        'pointer': ram[0x750], 'entrance': ram[0x751],
    }


def timeline(trace, hooks, assigned):
    first = {}
    stage_signature_changes = []
    previous = None
    peak_separation = None
    side_timer_reload = []
    prior_timer = None
    accepted_pipe = []
    for row in trace:
        frame = int(row['frame'])
        ram = bytes.fromhex(row['ram_hex'])
        signature = tuple(ram[address] for address in STAGE_FIELDS)
        world, level, game, task, engine, kind, pointer, entrance = signature
        if previous != signature and (world == 3 and level == 1 or world == 7 and level == 0):
            stage_signature_changes.append({'frame': frame, 'signature': signature})
        previous = signature
        if game != 1 or task != 3 or engine != 8:
            continue
        if (world, level) == (0, 0):
            first.setdefault('1-1-control', position(frame, ram))
        if signature == (3, 1, 1, 3, 8, 2, 65, 6):
            first.setdefault('4-2-main-control', position(frame, ram))
        if signature == (3, 1, 1, 3, 8, 1, 47, 0):
            first.setdefault('4-2-warp-area-control', position(frame, ram))
        if signature == (7, 0, 1, 3, 8, 1, 48, 0):
            first.setdefault('8-1-control', position(frame, ram))
        if world == 3 and level == 1 and kind == 2 and '4-2-main-control' in first:
            point = position(frame, ram)
            if ram[0xb5] == 1 and (
                peak_separation is None or point['separation'] > peak_separation['separation']
            ):
                peak_separation = point
            if ram[0x785] == 16 and prior_timer != 16:
                side_timer_reload.append(point)
            prior_timer = ram[0x785]
    for hook in hooks:
        if hook['site'] == 'pipe_entry_accepted':
            point = position(assigned.get(int(hook['owner'])), bytes.fromhex(hook['ram_hex']))
            point['emulator_counter'] = int(hook['emulator_counter'])
            accepted_pipe.append(point)
    relative = {}
    main_start = first.get('4-2-main-control')
    if main_start is not None:
        for name in ('4-2-warp-area-control', '8-1-control'):
            if name in first:
                relative[name] = first[name]['frame'] - main_start['frame']
    return {
        'stage_signature_fields': ['world', 'level', 'mode', 'task', 'engine',
                                   'area_type', 'selected_pointer', 'entrance'],
        'stage_signature_changes': stage_signature_changes,
        'first_after_frame_events': first,
        'accepted_4-2_pipe_hooks': accepted_pipe,
        'largest_4-2_main_separation': peak_separation,
        '4-2_side_timer16_episode_starts': side_timer_reload,
        'relative_to_first_4-2_main_control': relative,
        'unowned_hooks': sum(int(row['owner']) not in assigned for row in hooks),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    definition, binary, rom = check()
    if args.check:
        print('E064 official archive, original FM2, source/tool pins and observation bound checked.')
        return
    if args.out is None:
        parser.error('--out is required for execution')
    experiment = HERE.relative_to(ROOT)
    subprocess.run(['git', 'ls-files', '--error-unmatch', str(experiment / 'definition.json')],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', str(experiment)],
                   cwd=ROOT, check=True)
    movie = ROOT / definition['donor']['movie']
    out = args.out.resolve()
    assert out.parent == ROOT / 'local/experiments/E064'
    out.mkdir(parents=True, exist_ok=False)
    copied = out / 'movie.fm2'
    copied.write_bytes(movie.read_bytes())
    config = out / 'config'
    config.mkdir()
    (config / 'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out / 'qt-config/TasEmulators.org'
    qt.mkdir(parents=True)
    (qt / 'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command = [str(binary), '--sound', '0', '--pal', '0', '--newppu', '0', '--no-config', '1',
               '--playmov', str(copied), '--loadlua', str(HERE / 'observe.lua'), str(rom)]
    report = dict(status='running', parent='official-7094S', original_start=True, new_input_histories=0,
                  limit=LIMIT, settings={'PAL': 0, 'NewPPU': 0}, command=command,
                  started_utc=datetime.now(timezone.utc).isoformat(),
                  commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  definition_sha256=sha(HERE / 'definition.json'), movie_sha256=sha(movie))
    (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    process = None
    began = time.monotonic()
    try:
        with (out / 'run.log').open('w') as log:
            process = subprocess.Popen(command, cwd=ROOT, start_new_session=True,
                env=dict(os.environ, SMB1_E064_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
                         XDG_CONFIG_HOME=str(out / 'qt-config')), stdout=log, stderr=subprocess.STDOUT)
            report['child_pid'] = process.pid
            (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
            while process.poll() is None:
                if (out / 'failure.txt').exists():
                    raise RuntimeError((out / 'failure.txt').read_text())
                log_text = (out / 'run.log').read_text(errors='replace')
                if 'Lua thread bombed out' in log_text or 'Lua error' in log_text:
                    raise RuntimeError('Lua error detected')
                if time.monotonic() - began > WALL_SECONDS:
                    raise TimeoutError(f'{WALL_SECONDS}-second observation limit')
                time.sleep(0.1)
        assert process.returncode == 0
        complete, summary = validate(out)
        report.update(complete)
        (out / 'timeline.json').write_text(json.dumps(summary, indent=2) + '\n')
        check()
        assert sha(HERE / 'definition.json') == report['definition_sha256']
        report['status'] = 'complete'
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        report['elapsed_seconds'] = time.monotonic() - began
        report['exit_code'] = process.returncode if process else None
        report['outputs_sha256'] = {p.name: sha(p) for p in out.iterdir() if p.is_file() and p.name != 'run.json'}
        (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'parent', 'actual_completed_frames', 'trace_rows')}))


if __name__ == '__main__':
    main()
