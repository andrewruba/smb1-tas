#!/usr/bin/env python3
"""Read-only definition check. Does not start an emulator."""
import hashlib
import json
from pathlib import Path
import generate
import predict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def check():
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name, digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    for name, data in generate.build().items():
        assert (HERE/name).read_bytes() == data, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'], plan['end_frame'], plan['explicit_entries'], plan['conditional_entries']) == (16036,16420,4,0)
    assert plan['target'] == generate.TARGET
    assert plan['observer_snapshot_count'] == 1920
    assert predict.check() == json.loads((HERE/'source-evidence.json').read_text())['vertical_arithmetic']
    worker = (HERE/'observe.lua').read_text()
    assert 'for i=0,5 do' in worker and 'f=job.branch_frame+1,finish' in worker
    assert 'memory.write' not in worker and 'memory.set' not in worker
    assert 'frames==base_frames' in worker and "trial.id=='noop'" in worker
    for label in ('vertical_force_down', 'jump_origin_y', 'jump_origin_page', 'diff_to_halt_jump', 'enemy_collision'):
        assert label in worker
    return pins


if __name__ == '__main__':
    print(f'E044: {len(check())} pinned files and four exact histories pass; no gameplay.')
