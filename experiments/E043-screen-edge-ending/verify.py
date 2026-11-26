#!/usr/bin/env python3
"""Replay the unchanged attributed E043 movie from its original start in FCEUX."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
from datetime import datetime, timezone
from observe import sha, read_movie

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    plan = json.loads((HERE/'verification-plan.json').read_text())
    for path, digest in plan['files_sha256'].items():
        assert sha(ROOT/path) == digest, path
    chain = json.loads((ROOT/'toolchain.json').read_text())
    binary = Path(chain['fceux']['binary_path'])
    rom = ROOT/chain['baseline']['local_rom_path']
    movie = ROOT/plan['movie']
    worker = HERE/'verify.lua'
    assert sha(binary) == chain['fceux']['binary_sha256']
    assert sha(rom) == chain['baseline']['rom_file_sha256']
    spec = importlib.util.spec_from_file_location('e043_verify_harness', ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    headers, inputs = read_movie(movie, h)
    assert len(inputs) == 24429 and not any(row[0] for row in inputs)
    assert 1 <= plan['first'] <= plan['last'] <= len(inputs)
    assert plan['new_input_trials'] == 0
    if args.check:
        print('E043 original-start FCEUX plan, input bytes, source and toolchain checked; no gameplay.')
        return
    assert args.out
    out = args.out.resolve()
    assert out.parent == ROOT/'local/experiments/E043'
    out.mkdir(parents=True, exist_ok=False)
    config = out/'config'
    config.mkdir()
    (config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out/'qt-config/TasEmulators.org'
    qt.mkdir(parents=True)
    (qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command = [str(binary), '--sound', '0', '--pal', '0', '--newppu', '0', '--no-config', '1',
               '--playmov', str(movie), '--loadlua', str(worker), str(rom)]
    paths = dict(movie=movie, rom=rom, emulator=binary, driver=Path(__file__), worker=worker,
                 plan=HERE/'verification-plan.json', parser=HERE/'observe.py',
                 game_source=ROOT/'external/smb1-disassembly/src/prg.asm',
                 game_listing=ROOT/'local/reference/smb1-disassembly/smb1.lst',
                 toolchain=ROOT/'toolchain.json', harness=ROOT/'scripts/try_inputs.py')
    report = dict(status='running', original_start=True, new_input_trials=0,
                  first=plan['first'], last=plan['last'], movie=plan['movie'], movie_header=headers,
                  created_at=datetime.now(timezone.utc).isoformat(), source=h.git_provenance(),
                  settings=dict(PAL=0, NewPPU=0), command=command,
                  hashes={key: sha(path) for key, path in paths.items()})
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run(command, env=dict(os.environ, E043_OUT=str(out),
                E043_START=str(plan['first']), E043_END=str(plan['last']),
                FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
        assert (out/'complete.txt').read_text() == 'ok\n'
        report.update(status='complete', outputs={p.name: sha(p) for p in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        (out/'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key: report[key] for key in ('status', 'movie', 'first', 'last')}))


if __name__ == '__main__':
    main()
