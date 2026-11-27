#!/usr/bin/env python3
"""Reconstruct compact E060 observations from immutable local replay archives."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = ['donor-002', 'r000-001', 'title42-001', 'control197-001']
FIELDS = {
    'world': 0x75f, 'level': 0x75c, 'mode': 0x770, 'task': 0x772,
    'engine': 0xe, 'area_type': 0x74e, 'selected_pointer': 0x750,
    'selected_entrance': 0x751, 'state': 0x1d, 'facing': 0x33,
    'moving': 0x45, 'x_page': 0x6d, 'x': 0x86, 'x_fraction': 0x400,
    'y_high': 0xb5, 'y': 0xce, 'vx': 0x57, 'vy': 0x9f,
    'camera_page': 0x71a, 'camera_x': 0x71c, 'interval': 0x77f,
    'timer_control': 0x747, 'star_task': 0x746, 'saved_pad': 0x6fc,
    'clock_hundreds': 0x7f8, 'clock_tens': 0x7f9, 'clock_ones': 0x7fa,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decoded(b):
    d = {name: b[a] for name, a in FIELDS.items()}
    d['x_fixed256'] = (b[0x6d] * 256 + b[0x86]) * 256 + b[0x400]
    d['camera_world_x'] = b[0x71a] * 256 + b[0x71c]
    d['enemy_slots'] = [dict(slot=i, flag=b[0xf+i], id=b[0x16+i], state=b[0x1e+i],
        x=b[0x6e+i]*256+b[0x87+i], y_high=b[0xb6+i], y=b[0xcf+i]) for i in range(6)]
    return d


def summarize(name):
    out = ROOT / 'local/experiments/E060' / name
    report = json.loads((out / 'run.json').read_text())
    assert report['status'] == 'complete'
    assert report['actual_completed_frames'] == report['trace_rows'] == 6000
    for path, digest in report['outputs_sha256'].items():
        assert sha(out / path) == digest, path
    with (out / 'trace.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert [int(r['frame']) for r in rows] == list(range(1, 6001))
    states = {int(row['frame']): bytes.fromhex(row['ram_hex']) for row in rows}
    assert all(len(b) == 2048 for b in states.values())
    first_control = {}
    engine_events = []
    star_events = []
    previous_engine = None
    previous_star = None
    snapshots = {32, 33, 34, 42, 43, 195, 196, 197, 198, 6000}
    if name == 'control197-001':
        snapshots.update({985, 1580, 1593, 1594, 1919, 1920, 4059, 4060, 4061, 4069, 4070, 4074, 4075, 4087, 4120, 4388, 4391, 4400, 4401, 4402, 5319})
    for f, b in states.items():
        active = b[0x770] == 1 and b[0x772] == 3
        if active and b[0xe] == 8:
            key = f'{b[0x75f]+1}-{b[0x75c]+1}/type{b[0x74e]}'
            if key not in first_control:
                first_control[key] = f
                snapshots.add(f)
        if active and b[0x75f] == b[0x75c] == 0:
            if b[0xe] != previous_engine:
                engine_events.append(dict(frame=f, engine=b[0xe]))
                snapshots.add(f)
                previous_engine = b[0xe]
            if b[0x746] != previous_star:
                star_events.append(dict(frame=f, task=b[0x746]))
                snapshots.add(f)
                previous_star = b[0x746]
    with (out / 'hooks.csv').open() as stream:
        hooks = list(csv.DictReader(stream))
    counts = {}
    selected_hooks = []
    for h in hooks:
        f = int(h['frame']); b = bytes.fromhex(h['ram_hex'])
        assert 1 <= f <= 6000 and len(b) == 2048
        assert h['site'] in {'flag_collision', 'enemy_stomped', 'demote', 'impede'}
        counts[h['site']] = counts.get(h['site'], 0) + 1
        if h['site'] != 'impede' and b[0x770] == 1:
            selected_hooks.append(dict(frame=f, site=h['site'], cpu_x=int(h['cpu_x']),
                                       decoded=decoded(b), ram_hex=h['ram_hex']))
    return dict(local_run=str(out.relative_to(ROOT)), run_sha256=sha(out / 'run.json'),
                source_commit=report['commit'], movie_sha256=report['movie_sha256'],
                trace_sha256=sha(out / 'trace.csv'), hooks_sha256=sha(out / 'hooks.csv'),
                observed_frames=6000, mode1_frames=sum(b[0x770] == 1 for b in states.values()),
                first_control=first_control, first_level_engine_events=engine_events,
                first_level_star_events=star_events, hook_counts=counts,
                gameplay_hooks=selected_hooks,
                snapshots=[dict(frame=f, decoded=decoded(states[f]), ram_hex=states[f].hex())
                           for f in sorted(snapshots)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--runs', nargs='+', default=RUNS)
    args = parser.parse_args()
    result = dict(experiment='E060', scope='Completed-frame and read-only hook observations; no full-run score',
                  hook_scope='Pre-instruction RAM; frame labels are emulator counters, not post-frame states',
                  runs={name: summarize(name) for name in args.runs})
    text = json.dumps(result, indent=2) + '\n'
    target = HERE / 'evidence.json'
    if args.write:
        target.write_text(text)
    else:
        assert target.read_text() == text
    print(json.dumps({name: {k: r[k] for k in ('observed_frames', 'mode1_frames', 'first_control')}
                      for name, r in result['runs'].items()}, indent=2))


if __name__ == '__main__':
    main()
