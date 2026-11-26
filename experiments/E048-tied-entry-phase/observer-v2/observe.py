#!/usr/bin/env python3
"""Calibrate, then observe unchanged E048 movies with callback-owned frame counts."""
import argparse
import csv
import json
import os
import subprocess
import time
from pathlib import Path

from check_definition import HERE, ROOT, check, sha


def rows(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def validate(out, mode, item, plan, calibration_ram=None):
    assert not (out/'failure.txt').exists(), (out/'failure.txt').read_text() if (out/'failure.txt').exists() else ''
    limit = 32 if mode == 'calibration' else 8050
    complete = json.loads((out/'complete.json').read_text())
    assert complete['actual_completed_frames'] == complete['end_counter'] == limit
    assert 1 <= complete['yield_calls'] <= limit+8
    events = rows(out/'sequence.csv')
    assert [int(r['sequence']) for r in events] == list(range(1,len(events)+1))
    assert len(events) == complete['sequence_rows'] <= 6*limit+2048
    before, after, call, returned = {}, {}, {}, {}
    for row in events:
        owner = int(row['owner']); kind = row['kind']; n = int(row['sequence'])
        assert 0 <= int(row['emulator_counter']) <= limit
        if kind == 'before':
            assert owner > 0 and owner not in before; before[owner] = row
        elif kind == 'after':
            assert owner not in after; after[owner] = row
        elif kind in ('yield_call','yield_return'):
            dest = call if kind == 'yield_call' else returned
            k = int(row['yield_call']); assert k not in dest; dest[k] = n
        else:
            assert kind in ('start','hook')
    assert set(call) == set(returned) == set(range(1,complete['yield_calls']+1))
    assert all(call[k] < returned[k] for k in call)
    positive = {o:r for o,r in after.items() if int(r['emulator_counter']) > 0}
    assert [int(r['emulator_counter']) for r in positive.values()] == list(range(1,limit+1))
    assert len(after)-len(positive) == complete['bootstrap_after_callbacks'] <= 2
    assert len(before) == complete['before_callbacks']
    assert set(before).issubset(after), 'Unclosed before callback'
    for owner,a in positive.items():
        assert owner in before and int(before[owner]['sequence']) < int(a['sequence'])
    owner_by_frame = {int(r['emulator_counter']):o for o,r in positive.items()}
    observed = rows(out/'trace.csv')
    expected = list(range(1,33)) + (list(range(7932,8051)) if mode == 'observation' else [])
    assert [int(r['frame']) for r in observed] == expected
    assert complete['trace_rows'] == len(observed)
    ram = {}
    for row in observed:
        frame = int(row['frame']); assert int(row['owner']) == owner_by_frame[frame]
        ram[frame] = bytes.fromhex(row['ram_hex']); assert len(ram[frame]) == 2048
    archived = {int(r['frame']):r for r in rows(ROOT/item['reference_trace'])}
    comparisons = 0
    for frame,b in ram.items():
        for field,address in plan['reference_fields'].items():
            assert b[int(address,16)] == int(archived[frame][field]), (frame,field)
            comparisons += 1
    if calibration_ram is not None:
        assert all(ram[f] == calibration_ram[f] for f in range(1,33)), 'Startup RAM differs from calibration'
    hook_rows = rows(out/'hooks.csv')
    assert len(hook_rows) == complete['hook_rows'] <= 2048
    sites = {h['site']:h for h in plan['hooks']}
    seq = {int(r['sequence']):r for r in events}
    offsets = set()
    for row in hook_rows:
        frame,owner,n = int(row['frame']),int(row['owner']),int(row['sequence'])
        assert owner_by_frame[frame] == owner
        assert int(before[owner]['sequence']) < n < int(after[owner]['sequence'])
        assert seq[n]['kind'] == 'hook' and int(seq[n]['owner']) == owner
        assert seq[n]['emulator_counter'] == row['emulator_counter']
        assert row['site'] in sites and len(bytes.fromhex(row['ram_hex'])) == 2048
        window = ([1,32] if mode == 'calibration' else [7650,7800]) if row['site'].startswith('initialize_') else [8020,8040]
        assert window[0] <= frame <= window[1]
        offsets.add(int(row['emulator_counter'])-frame)
    if mode == 'observation':
        assert all(any(r['site'] == s for r in hook_rows) for s in
                   ['initialize_before','initialize_after_clear','collision_entry','collision_parity_pass'])
        correct = [f for f,b in ram.items() if all(b[int(a,16)] == v for a,v in plan['target'].items())]
        assert min(correct) == 7933
    return dict(**complete, archived_field_comparisons=comparisons,
        before_counter_minus_after=sorted({int(before[o]['emulator_counter'])-int(a['emulator_counter']) for o,a in positive.items()}),
        hook_counter_minus_after=sorted(offsets),
        hook_site_counts={s:sum(r['site']==s for r in hook_rows) for s in sites},
        startup_ram_pairs=32 if calibration_ram is not None else 0), ram


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--calibrate', action='store_true')
    choice.add_argument('--movie', choices=['r000','failed-splice','verified-suffix'])
    parser.add_argument('--calibration', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args(); plan,pins = check()
    if args.check:
        print(f'E048 v2: {pins} pins checked; no emulator started.'); return
    assert args.out is not None and (args.calibrate or args.movie)
    mode = 'calibration' if args.calibrate else 'observation'
    movie_id = 'r000' if args.calibrate else args.movie
    item = next(m for m in plan['movies'] if m['id']==movie_id)
    calibration_ram, calibration_identity = None,None
    if mode == 'observation':
        assert args.calibration is not None
        directory = args.calibration.resolve()
        assert directory.parent == ROOT/'local/experiments/E048'
        previous = json.loads((directory/'run.json').read_text())
        assert previous['status']=='complete' and previous['mode']=='calibration' and previous['movie_id']=='r000'
        for name in ['plan','definition','worker','driver','checker']:
            path = HERE/({'worker':'observe.lua','driver':'observe.py','checker':'check_definition.py'}.get(name,name+'.json'))
            assert previous['hashes_sha256'][name] == sha(path), name
        for name,digest in previous['outputs_sha256'].items(): assert sha(directory/name)==digest
        _,calibration_ram = validate(directory,'calibration',plan['movies'][0],plan)
        calibration_identity = dict(path=str(directory),run_sha256=sha(directory/'run.json'))
    out = args.out.resolve(); assert out.parent == ROOT/'local/experiments/E048'
    out.mkdir(parents=True,exist_ok=False)
    config=out/'config';config.mkdir()
    (config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt=out/'qt-config/TasEmulators.org';qt.mkdir(parents=True)
    (qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    binary=Path(plan['runtime']['binary']);movie=ROOT/item['path'];rom=ROOT/plan['runtime']['rom']
    command=[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1',
             '--playmov',str(movie),'--loadlua',str(HERE/'observe.lua'),str(rom)]
    report=dict(status='running',experiment='E048',version=2,mode=mode,movie_id=movie_id,
        original_start=True,new_input_histories=0,command=command,calibration=calibration_identity,
        source=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                    dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT))),
        hashes_sha256={k:sha(p) for k,p in dict(movie=movie,rom=rom,emulator=binary,
            driver=HERE/'observe.py',worker=HERE/'observe.lua',checker=HERE/'check_definition.py',
            plan=HERE/'plan.json',definition=HERE/'definition.json').items()})
    (out/'run.json').write_text(json.dumps(report,indent=2)+'\n')
    process=None
    try:
        with (out/'run.log').open('w') as log:
            process=subprocess.Popen(command,cwd=ROOT,env=dict(os.environ,E048_V2_OUT=str(out),
                E048_V2_MODE=mode,FCEUX_CONFIG_DIR=str(config),XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log,stderr=subprocess.STDOUT)
            deadline=time.monotonic()+180
            while process.poll() is None:
                if (out/'failure.txt').exists(): raise RuntimeError((out/'failure.txt').read_text())
                if 'Lua thread bombed out' in (out/'run.log').read_text(errors='replace'):
                    raise RuntimeError('Lua error detected; terminating failed replay')
                if time.monotonic()>deadline: raise TimeoutError('180-second replay limit')
                time.sleep(0.1)
            assert process.returncode==0, process.returncode
        result,_=validate(out,mode,item,plan,calibration_ram)
        report.update(status='complete',**result)
    except Exception as error:
        report.update(status='failed',error=f'{type(error).__name__}: {error}',
            actual_completed_frames_verified=False)
        raise
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try: process.wait(timeout=2)
            except subprocess.TimeoutExpired: process.kill();process.wait()
        report['outputs_sha256']={p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='run.json'}
        (out/'run.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'E048 v2 {mode}/{movie_id}: callback counts, archived fields and provenance pass.')


if __name__=='__main__':
    main()
