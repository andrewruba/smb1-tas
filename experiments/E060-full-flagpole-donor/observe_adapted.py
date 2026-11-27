#!/usr/bin/env python3
"""Observe two fixed adapted donor tests; not unchanged cross-core verification."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 6000
MOVIES = {
    'title42': 'experiments/E060-full-flagpole-donor/source/destroyer3886-title42.fm2',
    'control197': 'experiments/E060-full-flagpole-donor/source/destroyer3886-control197.fm2',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def check():
    definition = json.loads((HERE / 'definition-adapted.json').read_text())
    assert definition['limit'] == LIMIT and definition['new_input_histories'] == 2
    assert definition['wall_seconds_per_replay'] == 120 and definition['original_start'] is True
    assert definition['movies'] == MOVIES
    required = set(MOVIES.values()) | {
        'experiments/E060-full-flagpole-donor/convert.py',
        'experiments/E060-full-flagpole-donor/adapt_start.py',
        'experiments/E060-full-flagpole-donor/observe_adapted.py',
        'experiments/E060-full-flagpole-donor/observe.lua',
        'local/reference/destroyer3886-no-walk-10643S.bk2',
        'local/reference/destroyer3886-no-walk-10643S.fm2',
        'toolchain.json',
    }
    assert required <= set(definition['hashes_sha256']), 'Missing frozen adaptation dependency'
    for path, digest in definition['hashes_sha256'].items():
        assert sha(ROOT / path) == digest, path
    subprocess.run(['python3', str(HERE / 'convert.py'), '--check'], cwd=ROOT, check=True)
    subprocess.run(['python3', str(HERE / 'adapt_start.py'), '--check'], cwd=ROOT, check=True)
    return definition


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
    assert [int(r['frame']) for r in trace] == list(range(1, LIMIT + 1))
    assert len(trace) == complete['trace_rows']
    for row in trace:
        assert int(row['owner']) == int(after[int(row['frame'])]['owner'])
        assert len(bytes.fromhex(row['ram_hex'])) == 2048
    return complete


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--parent', choices=['title42', 'control197'])
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    definition = check()
    if args.check:
        print('E060 two adapted donor tests, exact reconstruction and 6000-frame bounds checked; no gameplay or original cross-core sync claim.')
        return
    assert args.parent and args.out
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True), 'Commit definition first'
    runtime = json.loads((ROOT / 'toolchain.json').read_text())
    binary = Path(runtime['fceux']['binary_path'])
    rom = ROOT / runtime['baseline']['local_rom_path']
    assert sha(binary) == runtime['fceux']['binary_sha256']
    assert sha(rom) == runtime['baseline']['rom_file_sha256']
    movie = ROOT / definition['movies'][args.parent]
    out = args.out.resolve()
    assert out.parent == ROOT / 'local/experiments/E060'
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
    report = dict(status='running', parent=args.parent, original_start=True, new_input_histories=2,
                  executed_adapted_histories=1, adapted_donor_test=True,
                  original_cross_core_sync_verified=False,
                  limit=LIMIT, settings={'PAL': 0, 'NewPPU': 0}, command=command,
                  started_utc=datetime.now(timezone.utc).isoformat(),
                  commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  definition_sha256=sha(HERE / 'definition-adapted.json'), movie_sha256=sha(movie))
    (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    process = None
    began = time.monotonic()
    try:
        with (out / 'run.log').open('w') as log:
            process = subprocess.Popen(command, cwd=ROOT, start_new_session=True,
                env=dict(os.environ, E060_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
                         XDG_CONFIG_HOME=str(out / 'qt-config')), stdout=log, stderr=subprocess.STDOUT)
            report['child_pid'] = process.pid
            (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
            while process.poll() is None:
                if (out / 'failure.txt').exists():
                    raise RuntimeError((out / 'failure.txt').read_text())
                log_text = (out / 'run.log').read_text(errors='replace')
                if 'Lua thread bombed out' in log_text or 'Lua error' in log_text:
                    raise RuntimeError('Lua error detected')
                if time.monotonic() - began > 120:
                    raise TimeoutError('120-second observation limit')
                time.sleep(0.1)
        assert process.returncode == 0
        report.update(validate(out))
        check()
        assert sha(HERE / 'definition-adapted.json') == report['definition_sha256']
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
