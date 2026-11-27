#!/usr/bin/env python3
"""Check every retained E061 summary and sample against hashed native archives."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(path):
    evidence = json.loads(path.read_text())
    run = ROOT / evidence['run_path']
    assert sha(run / 'run.json') == evidence['run_sha256']
    report = json.loads((run / 'run.json').read_text())
    assert report['status'] == 'complete'
    assert report['source']['commit'] == evidence['source_commit']
    assert report['counters'] == evidence['counters']
    for name, digest in report['outputs_sha256'].items():
        assert sha(run / name) == digest, name
    for name, digest in report['candidate_sha256'].items():
        assert sha(run / 'candidates' / name) == digest, name
    assert sha(run / 'trace.csv') == evidence['trace_sha256']
    with (run / 'milestones.csv').open() as stream:
        assert len(list(csv.DictReader(stream))) == evidence['milestone_count'] == 0
    computed = {}
    selected = {(r['episode_id'], int(r['frame'])): r for r in evidence['selected_ram']}
    matched = set()
    end = report['config']['end_frame']
    with (run / 'trace.csv').open() as stream:
        for row in csv.DictReader(stream):
            ep, frame = row['episode_id'], int(row['frame'])
            b = bytes.fromhex(row['ram_hex']); assert len(b) == 2048
            x = (b[0x6d]*256 + b[0x86])*256 + b[0x400]
            d = computed.setdefault(ep, dict(first_stair_collision=None,
                best_low_x_fixed256=None, grounded_lower_frames=[]))
            if 'best_collision_eligible_x_fixed256' in evidence['episodes'][ep]:
                d.setdefault('best_collision_eligible_x_fixed256', None)
            eligible = b[0xb5] == 1 and b[0xe] == 8
            if eligible and 3275*256 <= x < 3310*256 and not b[0x490]&1 and d['first_stair_collision'] is None:
                d['first_stair_collision'] = dict(frame=frame, x_fixed256=x, y=b[0xce], speed=b[0x57])
            if eligible and 188 <= b[0xce] <= 207 and 3264*256 <= x < 3310*256:
                d['best_low_x_fixed256'] = max(d['best_low_x_fixed256'] or 0, x)
                if 'best_collision_eligible_x_fixed256' in d and b[0xce] <= 206:
                    d['best_collision_eligible_x_fixed256'] = max(d['best_collision_eligible_x_fixed256'] or 0, x)
            if eligible and b[0xce] == 192 and b[0x1d] == 0:
                d['grounded_lower_frames'].append(dict(frame=frame, x_fixed256=x))
            if frame == end:
                d['terminal'] = dict(x_fixed256=x, y=b[0xce], y_high=b[0xb5], engine=b[0xe])
            key = ep, frame
            if key in selected:
                assert row == selected[key]
                matched.add(key)
    assert computed == evidence['episodes']
    assert matched == set(selected)
    print(f'{path.name}: {len(computed)} episodes, {len(matched)} selected RAM snapshots and all archive hashes verified.')


if __name__ == '__main__':
    for name in ('pilot.json', 'early.json'):
        check(HERE / 'evidence' / name)
