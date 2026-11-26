#!/usr/bin/env python3
"""Original-start FCEUX observations of the already selected E042 repeatable pipe correction."""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--movie', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    args = parser.parse_args()
    movie, out = args.movie.resolve(), args.out.resolve()
    assert movie == HERE/'direct-pipe/candidates/contact-a.fm2'
    assert sha(movie) == '687e85ae95d3e85c9d6a5f33736d22f42c863888e46ee4bcdfda114c22809471'
    assert (args.start, args.end) == (7044, 7110)
    assert out.parent == ROOT/'local/experiments/E042'
    assert 1 <= args.start <= args.end <= 8000
    harness_path = ROOT/'scripts/try_inputs.py'
    assert sha(harness_path) == '75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
    spec = importlib.util.spec_from_file_location('e042_harness', harness_path)
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    _, lines, _, inputs = harness.read_movie(movie)
    assert inputs[0][0] in (1, 2) and len(inputs) >= args.end
    assert not any(line.startswith(b'savestate ') for line in lines)
    toolchain = json.loads((ROOT/'toolchain.json').read_text())
    binary = Path(toolchain['fceux']['binary_path'])
    rom = ROOT/toolchain['baseline']['local_rom_path']
    worker = HERE/'verify.lua'
    assert sha(binary) == toolchain['fceux']['binary_sha256']
    assert sha(rom) == harness.ROM_SHA256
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
                 game_source=ROOT/'external/smb1-disassembly/src/prg.asm',
                 game_listing=ROOT/'local/reference/smb1-disassembly/smb1.lst',
                 toolchain=ROOT/'toolchain.json', harness=harness_path)
    report = dict(status='running', movie=str(movie.relative_to(ROOT)), first=args.start,
                  last=args.end, original_start=True, new_input_trials=0,
                  command=command, settings=dict(PAL=0, NewPPU=0), source=harness.git_provenance(),
                  hashes={key:sha(path) for key,path in paths.items()})
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run(command, env=dict(os.environ, E042_OUT=str(out), E042_START=str(args.start),
                E042_END=str(args.end), FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
        assert (out/'complete.txt').read_text() == 'ok\n'
        report.update(status='complete', outputs={path.name:sha(path) for path in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        (out/'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','movie','first','last')}))


if __name__ == '__main__':
    main()
