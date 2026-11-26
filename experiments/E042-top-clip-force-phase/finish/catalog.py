#!/usr/bin/env python3
"""Check the completed one-entry suffix repair and retain its failed finish."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'local/experiments/E042/fceux-spliced-finish-001'
BASE = ROOT / 'local/experiments/E025/fresh-r000-001/trace.csv'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def build():
    for name, raw in generate.build().items():
        assert (HERE / name).read_bytes() == raw
    measurement = json.loads((OUT / 'measurement.json').read_text())
    assert measurement['status'] == 'complete' and not measurement['full_completion']
    assert measurement['published_convention_frame'] is None
    assert measurement['events'] == {'lua_start': 0}
    assert measurement['source'] == {'commit': '5726123a1df17951c351374a7c381de7cbd9bdc1', 'dirty': False}
    assert measurement['hashes']['movie'] == generate.EXPECTED
    assert measurement['settings'] == {'PAL': 0, 'NewPPU': 0}
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    paths = dict(driver=ROOT / 'scripts/measure_timing.py', worker=ROOT / 'scripts/measure_timing.lua',
                 emulator=Path(toolchain['fceux']['binary_path']), rom=ROOT / toolchain['baseline']['local_rom_path'])
    for name, path in paths.items():
        assert measurement['hashes'][name] == sha(path)
    assert measurement['hashes']['emulator'] == toolchain['fceux']['binary_sha256']
    assert measurement['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
    assert sha(OUT / 'trace.csv') == measurement['trace_sha256']
    assert sha(BASE) == '558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c'
    trace = {int(r['frame']): r for r in rows(OUT / 'trace.csv')}
    baseline = {int(r['frame']): r for r in rows(BASE)}
    target = {'world': 7, 'level': 0, 'mode': 1, 'task': 3, 'engine': 8,
              'area_type': 1, 'area_pointer': 48, 'entrance_page': 0}
    ready = min(f for f, r in trace.items() if all(int(r[k]) == v for k, v in target.items()))
    assert ready == 7933 and max(trace) == 19000
    aliases = dict(world='world', level='level', engine='engine', x_page='x_page', x='x',
                   x_sub='x_sub', speed='x_speed', force='x_force', y='y',
                   camera_page='camera_page', camera_x='camera_x', interval='interval')
    for frame in range(7933, 8027):
        assert all(baseline[frame][a] == trace[frame][b] for a, b in aliases.items()), frame
    first = {a: [baseline[8027][a], trace[8027][b]] for a, b in aliases.items()
             if baseline[8027][a] != trace[8027][b]}
    assert first == {'y': ['173', '165']}
    evidence = [OUT / 'measurement.json', OUT / 'trace.csv', OUT / 'events.csv',
                HERE / 'inputs.json', BASE]
    return dict(experiment='E042', stage='finish', status='failed_continuation',
        explicit_new_histories=1, movie_sha256=generate.EXPECTED,
        correct_8_1=ready, matching_logged_fields=len(aliases), matching_updates=94,
        first_logged_movement_difference=dict(frame=8027, fields=first),
        full_completion=False, displayed_finish=None, measurement=measurement,
        evidence_sha256={str(path.relative_to(ROOT)): sha(path) for path in evidence},
        scope='The deterministic suffix restores startup and matches logged movement through8026. Y diverges8027 and the run never completes by19000. This is consistent with a changed bounce phase but the limited trace does not prove the cause. Matching fields do not establish full-state equivalence. Retain this failed repair; no timing gain.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    raw = (json.dumps(build(), indent=2) + '\n').encode()
    path = HERE / 'results.json'
    if args.write:
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    print('E042 finish: exact one-entry repair reaches8-1 at7933 but diverges8027 and does not complete; failure retained.')
