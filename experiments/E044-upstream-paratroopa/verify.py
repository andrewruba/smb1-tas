#!/usr/bin/env python3
"""Pinned original-start FCEUX check of the selected E044 hold-5 history."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    plan = json.loads((HERE/'verification-plan.json').read_text())
    for name, digest in plan['files_sha256'].items():
        assert sha(ROOT/name) == digest, name
    tc = json.loads((ROOT/'toolchain.json').read_text())
    binary = Path(tc['fceux']['binary_path'])
    rom = ROOT/tc['baseline']['local_rom_path']
    assert sha(binary) == tc['fceux']['binary_sha256']
    assert sha(rom) == plan['rom_sha256']
    movie = ROOT/plan['movie']
    assert sha(movie) == plan['movie_sha256']
    if args.check:
        print('E044 selected replay pins pass; no emulator started.')
        return
    assert args.out is not None
    out = args.out.resolve()
    assert out.parent == ROOT/'local/experiments/E044'
    out.mkdir(parents=True, exist_ok=False)
    config = out/'config'
    config.mkdir()
    (config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out/'qt-config/TasEmulators.org'
    qt.mkdir(parents=True)
    (qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command = [str(binary), '--sound', '0', '--pal', '0', '--newppu', '0',
               '--no-config', '1', '--playmov', str(movie), '--loadlua',
               str(HERE/'verify.lua'), str(rom)]
    report = dict(status='running', original_start=True, first=16036, last=16120,
                  movie=plan['movie'], command=command, new_input_histories=0,
                  plan_sha256=sha(HERE/'verification-plan.json'),
                  source_commit=subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
                  source_dirty=bool(subprocess.check_output(['git','status','--porcelain'], cwd=ROOT)),
                  hashes={name:sha(path) for name,path in
                          dict(movie=movie, rom=rom, emulator=binary,
                               driver=Path(__file__), worker=HERE/'verify.lua').items()})
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run(command, cwd=ROOT, env=dict(os.environ,
                E044_VERIFY_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
                XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
        assert (out/'complete.txt').read_text() == 'ok\n'
        observed = rows(out/'trace.csv')
        assert [int(r['frame']) for r in observed] == list(range(16036,16121))
        native_dir = ROOT/'local/experiments/E044/observed-001'
        native = {int(r['frame']):r['ram_hex'] for r in rows(native_dir/'geometry-ram.csv')
                  if r['trial_id']=='hold-5'}
        native[16036] = (native_dir/'branch-ram.hex').read_text().strip()
        for row in observed:
            assert row['ram_hex'] == native[int(row['frame'])], row['frame']
        all_hooks = rows(out/'hooks.csv')
        decisive = [r for r in all_hooks if r['frame']=='16069' and r['cpu_x']=='0']
        assert [r['site'] for r in decisive] == [
            'stomp_entry','demote_before','demote_after','bounce_before','bounce_after']
        memories = [bytes.fromhex(r['ram_hex']) for r in decisive]
        assert memories[0][0x16] == memories[1][0x16] == 14
        assert all(b[0x16] == 0 for b in memories[2:])
        assert memories[-1][0x9f] == 252 and memories[-1][0x0e] == 8
        landing = bytes.fromhex(native[16086])
        assert (landing[0x1d],landing[0xce],landing[0x57],landing[0x700]) == (0,176,40,40)
        report.update(status='complete', full_ram_pairs=85, compared_ram_bytes=85*2048,
                      decisive_hook_count=5, observed_hook_count=len(all_hooks),
                      note='Selected stomp and landing only; no faster room or full-run timing claim.')
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['outputs_sha256'] = {p.name:sha(p) for p in out.iterdir()
                                   if p.is_file() and p.name!='validation.json'}
        (out/'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('E044 FCEUX: 85 full RAM pairs and the five-hook stomp chain match.')


if __name__ == '__main__':
    main()
