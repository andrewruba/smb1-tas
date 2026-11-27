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
EXPERIMENT_PATH = Path("experiments/E065-minimum-a-late-contacts")
LIMIT = 37525
WALL_SECONDS = 240
HOOK_LIMIT = 14000
SITES = {
    'initialize_area': '0x8fe4', 'area_resources_set': '0x9c58',
    'parse_destination': '0xc231',
    'cannon_allocation': '0xb9ee', 'cannon_accept': '0xba5d',
    'enemy_stomped': '0xd969', 'bounce_applied': '0xd9b2',
    'flying_cheep_spawn': '0xc548', 'land': '0xdd44', 'impede': '0xdf4b',
    'flag_attach': '0xde54', 'pipe_entry_accepted': '0xdf03', 'axe': '0xde0e',
}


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


def check(root):
    definition = json.loads((HERE / 'definition.json').read_text())
    assert definition['completed_frame_limit'] == LIMIT
    assert definition['wall_seconds'] == WALL_SECONDS
    assert definition['new_input_histories'] == 0 and definition['unchanged_replays'] == 1
    assert definition['hook_addresses'] == SITES and definition['hook_row_limit'] == HOOK_LIMIT
    for path, digest in definition['hashes_sha256'].items():
        repo_path = Path(path)
        local_path = HERE / repo_path.name if repo_path.parent == EXPERIMENT_PATH else root / repo_path
        assert sha(local_path) == digest, path
    donor = definition['donor']
    validate_movie(root / donor['archive'], root / donor['movie'], donor)
    runtime = json.loads((root / 'toolchain.json').read_text())
    binary = Path(runtime['fceux']['binary_path'])
    rom = root / runtime['baseline']['local_rom_path']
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
    assert 0 < len(trace) == complete['trace_rows'] <= LIMIT
    frames = [int(row['frame']) for row in trace]
    assert frames == sorted(set(frames)) and frames[-1] == LIMIT
    assigned = {int(row['owner']): frame for frame, row in after.items()}
    for row in trace:
        assert assigned[int(row['owner'])] == int(row['frame'])
        snapshot = bytes.fromhex(row['ram_hex'])
        assert len(snapshot) == 2048 and snapshot[0x75f] == 7 and 1 <= snapshot[0x75c] <= 3
    hooks = rows(out / 'hooks.csv')
    assert len(hooks) == complete['hook_rows'] <= HOOK_LIMIT
    for row in hooks:
        owner = int(row['owner'])
        assert owner == 0 or owner in before
        assert 0 <= int(row['emulator_counter']) <= LIMIT
        assert row['site'] in SITES
        assert len(bytes.fromhex(row['ram_hex'])) == 2048
    return complete, timeline(trace, hooks, assigned)


def timeline(trace, hooks, assigned):
    from catalog import summarize
    return summarize(trace, hooks, assigned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--catalog', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    definition, binary, rom = check(root)
    if args.check:
        if args.out is not None or args.catalog is not None:
            parser.error('--check cannot be combined with --out or --catalog')
        print('E065 archive, original FM2, pin set and observation bounds checked. No replay was launched.')
        return
    if args.catalog is not None:
        if args.out is not None:
            parser.error('--catalog cannot be combined with --out')
        out = args.catalog.resolve()
        report = json.loads((out / 'run.json').read_text())
        assert report['status'] == 'complete' and report['definition_sha256'] == sha(HERE / 'definition.json')
        for path, digest in report['outputs_sha256'].items():
            assert sha(out / path) == digest, path
        _, result = validate(out)
        assert result == json.loads((out / 'timeline.json').read_text())
        print(json.dumps(result, indent=2))
        return
    if args.out is None:
        parser.error('--out is required for execution')
    assert HERE == root / EXPERIMENT_PATH, 'Install the committed package before starting its only replay'
    experiment = EXPERIMENT_PATH
    subprocess.run(['git', 'ls-files', '--error-unmatch', str(experiment / 'definition.json')],
                   cwd=root, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', str(experiment)],
                   cwd=root, check=True)
    movie = root / definition['donor']['movie']
    out = args.out.resolve()
    assert out == root / 'local/experiments/E065/official-001', 'Only official-001 is authorized'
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
                  commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
                  definition_sha256=sha(HERE / 'definition.json'), movie_sha256=sha(movie))
    (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    process = None
    began = time.monotonic()
    try:
        with (out / 'run.log').open('w') as log:
            process = subprocess.Popen(command, cwd=root, start_new_session=True,
                env=dict(os.environ, SMB1_E065_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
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
        check(root)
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
