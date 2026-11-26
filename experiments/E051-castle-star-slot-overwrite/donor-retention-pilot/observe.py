#!/usr/bin/env python3
"""Run one frozen E051 donor retention jump in original-start, pinned FCEUX."""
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

from check_definition import check
from generate import HERE, ROOT, WAITS, movie_bytes, sha


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def validate(out, wait, plan):
    assert not (out / 'failure.txt').exists(), 'Worker failure file exists'
    complete = json.loads((out / 'complete.json').read_text())
    assert complete['actual_completed_frames'] == complete['end_counter'] == 9800
    assert 1 <= complete['yield_calls'] <= 9808
    sequence = rows(out / 'sequence.csv')
    assert [int(r['sequence']) for r in sequence] == list(range(1, len(sequence) + 1))
    assert len(sequence) == complete['sequence_rows'] <= 6*9800 + 64
    before, after, calls, returns = {}, {}, {}, {}
    completed_owners = set()
    active = None
    bootstrap = 0
    starts = []
    for row in sequence:
        owner, kind, n = int(row['owner']), row['kind'], int(row['sequence'])
        counter = int(row['emulator_counter'])
        assert 0 <= counter <= 9800
        if kind == 'before':
            assert active is None and owner > 0 and owner not in before
            before[owner] = row; active = owner
        elif kind == 'after':
            assert owner == (active or 0)
            if counter == 0:
                assert not after
                bootstrap += 1
            else:
                assert active is not None and counter == len(after) + 1
                assert owner not in completed_owners
                assert int(before[owner]['sequence']) < n
                after[counter] = row
                completed_owners.add(owner)
            active = None
        elif kind in ('yield_call', 'yield_return'):
            dest = calls if kind == 'yield_call' else returns
            k = int(row['yield_call']); assert k not in dest
            dest[k] = n
        else:
            assert kind == 'start'; starts.append(row)
    assert len(starts) == 1 and int(starts[0]['emulator_counter']) == 0
    assert active is None
    assert set(after) == set(range(1, 9801))
    assert len(before) == complete['before_callbacks'] <= 9802
    assert bootstrap == complete['bootstrap_after_callbacks'] <= 2
    assert set(calls) == set(returns) == set(range(1, complete['yield_calls'] + 1))
    assert all(calls[k] < returns[k] for k in calls)
    assert all(returns[k] < calls[k+1] for k in range(1, complete['yield_calls']))
    observed = rows(out / 'trace.csv')
    expected = list(range(1, 33)) + list(range(7300, 9801))
    assert [int(r['frame']) for r in observed] == expected
    assert len(observed) == complete['trace_rows'] == 2533
    archived = {int(r['frame']): r['ram_hex'] for r in rows(ROOT / plan['references'][str(wait)]['trace'])
                if int(r['frame']) in expected}
    pairs = 0
    for row in observed:
        frame = int(row['frame'])
        assert int(row['owner']) == int(after[frame]['owner'])
        ram = bytes.fromhex(row['ram_hex']); assert len(ram) == 2048
        if frame <= 7687:
            assert ram == bytes.fromhex(archived[frame]), f'Historical full-RAM mismatch at frame {frame}'
            pairs += 1
    assert pairs == 420
    assert (out / 'movie.fm2').read_bytes() == movie_bytes(wait)
    return dict(**complete, historical_full_ram_pairs=pairs,
        historical_byte_comparisons=pairs*2048,
        comparison_scope='sampled completed-wait prefix through7687',
        before_counter_minus_after=sorted({int(before[int(a['owner'])]['emulator_counter']) - f
                                          for f, a in after.items()}),
        terminal_ram_sha256=hashlib.sha256(bytes.fromhex(observed[-1]['ram_hex'])).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--wait', type=int, choices=WAITS)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    plan, pins = check()
    if args.check:
        assert args.out is None
        print(f'E051 donor retention: {pins} pins; 2 movies /19600 completed frames defined; no emulator started.')
        return
    assert args.wait is not None and args.out is not None
    source_commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    source_status = subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True)
    assert not source_status, 'Commit the frozen definition and launch from a clean tree'
    out = args.out.resolve()
    assert out.parent == ROOT / 'local/experiments/E051'
    out.mkdir(parents=True, exist_ok=False)
    movie = out / 'movie.fm2'; movie.write_bytes(movie_bytes(args.wait))
    config = out / 'config'; config.mkdir()
    (config / 'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out / 'qt-config/TasEmulators.org'; qt.mkdir(parents=True)
    (qt / 'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    binary = Path(plan['runtime']['binary']); rom = ROOT / plan['runtime']['rom']
    command = [str(binary), '--sound', '0', '--pal', '0', '--newppu', '0', '--no-config', '1',
               '--playmov', str(movie), '--loadlua', str(HERE / 'observe.lua'), str(rom)]
    manifest = dict(experiment='E051', arm='donor-retention-pilot', wait=args.wait,
        attribution=plan['source']['attribution'], original_start=True, command=command,
        started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        source=dict(commit=source_commit, dirty=False), bounds=plan['bounds'],
        hashes_sha256={name: sha(path) for name, path in dict(
            movie=movie, donor=ROOT / plan['source']['path'], rom=rom, emulator=binary,
            driver=HERE / 'observe.py', worker=HERE / 'observe.lua', generator=HERE / 'generate.py',
            checker=HERE / 'check_definition.py', plan=HERE / 'plan.json',
            definition=HERE / 'definition.json', reference=ROOT / plan['references'][str(args.wait)]['trace'],
            reference_run=ROOT / plan['references'][str(args.wait)]['run'],
            reference_start=ROOT / plan['references'][str(args.wait)]['start'],
            fceux_config=config / 'fceux.cfg', qt_config=qt / 'fceux.ini').items()})
    (out / 'start.json').write_text(json.dumps(manifest, indent=2) + '\n')
    report = dict(status='running', start_sha256=sha(out / 'start.json'), wait=args.wait,
                  actual_completed_frames_verified=False)
    (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    process = None
    began = time.monotonic()
    try:
        with (out / 'run.log').open('w') as log:
            process = subprocess.Popen(command, cwd=ROOT, start_new_session=True,
                env=dict(os.environ, E051_DONOR_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
                         XDG_CONFIG_HOME=str(out / 'qt-config')),
                stdout=log, stderr=subprocess.STDOUT)
            report['child_pid'] = process.pid
            while process.poll() is None:
                if (out / 'failure.txt').exists():
                    raise RuntimeError((out / 'failure.txt').read_text())
                log_text = (out / 'run.log').read_text(errors='replace')
                if 'Lua thread bombed out' in log_text or 'Lua error' in log_text:
                    raise RuntimeError('Lua error detected; terminating replay')
                if time.monotonic() - began > 180:
                    raise TimeoutError('180-second replay limit')
                time.sleep(0.1)
            assert process.returncode == 0, f'FCEUX exit {process.returncode}'
        log_text = (out / 'run.log').read_text(errors='replace')
        assert 'Lua thread bombed out' not in log_text and 'Lua error' not in log_text
        check()
        report.update(validate(out, args.wait, plan))
        report.update(status='complete', actual_completed_frames_verified=True)
    except Exception as error:
        report.update(status='failed', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        if process is not None and process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
        report['elapsed_seconds'] = time.monotonic() - began
        report['exit_code'] = process.returncode if process is not None else None
        report['outputs_sha256'] = {p.name: sha(p) for p in out.iterdir()
                                    if p.is_file() and p.name != 'run.json'}
        (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'E051 retention wait{args.wait}: 9800 completed frames; 2533 full-RAM snapshots; historical control passed.')


if __name__ == '__main__':
    main()
