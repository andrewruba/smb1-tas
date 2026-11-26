#!/usr/bin/env python3
"""Launch one authorized, unchanged E048 FCEUX observation in a fresh directory."""
import argparse
import csv
import json
import os
import subprocess
from pathlib import Path

from check_definition import HERE, ROOT, check, sha


def rows(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--movie', choices=['r000', 'failed-splice', 'verified-suffix'])
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    plan, pin_count = check()
    if args.check:
        print(f'E048: {pin_count} pins checked; no emulator started.')
        return
    assert args.movie and args.out is not None
    item = next(m for m in plan['movies'] if m['id'] == args.movie)
    movie = ROOT/item['path']
    binary = Path(plan['runtime']['binary'])
    rom = ROOT/plan['runtime']['rom']
    out = args.out.resolve()
    assert out.parent == ROOT/'local/experiments/E048'
    out.mkdir(parents=True, exist_ok=False)
    config = out/'config'; config.mkdir()
    (config/'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out/'qt-config/TasEmulators.org'; qt.mkdir(parents=True)
    (qt/'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    command = [str(binary), '--sound', '0', '--pal', '0', '--newppu', '0',
               '--no-config', '1', '--playmov', str(movie), '--loadlua',
               str(HERE/'observe.lua'), str(rom)]
    report = dict(status='running', experiment='E048', movie_id=args.movie,
                  original_start=True, new_input_histories=0, movie=item['path'],
                  command=command, source=dict(
                      commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                      dirty=bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT))),
                  hashes_sha256={name:sha(path) for name,path in dict(
                      movie=movie, rom=rom, emulator=binary, driver=HERE/'observe.py',
                      worker=HERE/'observe.lua', checker=HERE/'check_definition.py',
                      plan=HERE/'plan.json', definition=HERE/'definition.json').items()})
    (out/'run.json').write_text(json.dumps(report, indent=2)+'\n')
    try:
        with (out/'run.log').open('w') as log:
            subprocess.run(command, cwd=ROOT, env=dict(os.environ, E048_OUT=str(out),
                FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out/'qt-config')),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        complete = json.loads((out/'complete.json').read_text())
        assert complete['start_counter'] == 0
        assert complete['end_counter'] == complete['frame_advances'] == complete['after_callbacks'] == 8050
        observed = rows(out/'trace.csv')
        assert [int(r['frame']) for r in observed] == list(range(7932,8051))
        assert complete['trace_rows'] == len(observed) == 119
        ram = {}
        for row in observed:
            frame = int(row['frame'])
            assert int(row['advance_frame']) == frame
            ram[frame] = bytes.fromhex(row['ram_hex'])
            assert len(ram[frame]) == 2048
        archived = {int(r['frame']):r for r in rows(ROOT/item['reference_trace'])}
        comparisons = 0
        for frame, memory in ram.items():
            for name, address in plan['reference_fields'].items():
                assert memory[int(address,16)] == int(archived[frame][name]), (frame, name)
                comparisons += 1
        correct = [f for f,b in ram.items() if all(b[int(a,16)] == v for a,v in plan['target'].items())]
        assert correct and min(correct) == 7933
        hook_rows = rows(out/'hooks.csv')
        assert complete['hook_rows'] == len(hook_rows)
        definitions = {h['site']:h for h in plan['hooks']}
        offsets = set()
        for row in hook_rows:
            frame = int(row['frame']); hook = definitions[row['site']]
            assert hook['window'][0] <= frame <= hook['window'][1]
            offsets.add(int(row['emulator_counter'])-frame)
            assert len(bytes.fromhex(row['ram_hex'])) == 2048
        assert offsets and offsets.issubset({-1,0}), offsets
        assert len(offsets) == 1, 'Hook counter alignment must be consistent'
        assert all(any(r['site'] == site for r in hook_rows) for site in
                   ['initialize_before', 'initialize_after_clear', 'collision_entry', 'collision_parity_pass'])
        report.update(status='complete', **complete, correct_8_1=7933,
                      archived_field_comparisons=comparisons,
                      hook_counter_minus_advance_frame=sorted(offsets),
                      hook_site_counts={site:sum(r['site'] == site for r in hook_rows)
                                        for site in definitions},
                      note='Observed unchanged history; collision-frame prediction is not asserted. No timing gain claimed.')
    except Exception as error:
        report.update(status='failed', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        report['outputs_sha256'] = {p.name:sha(p) for p in out.iterdir()
                                   if p.is_file() and p.name != 'run.json'}
        (out/'run.json').write_text(json.dumps(report, indent=2)+'\n')
    print(f'E048 {args.movie}: 8050 advances, 119 full RAM snapshots and {len(hook_rows)} read-only hooks recorded.')


if __name__ == '__main__':
    main()
