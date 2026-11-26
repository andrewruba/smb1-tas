#!/usr/bin/env python3
"""E018 two-hop stage A: deterministic configs only; never starts an emulator."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

ARM = Path(__file__).resolve().parent
ROOT = ARM.parents[2]
SEED = ROOT / 'experiments/E009-grounded-turn/candidates/fastest-grounded-water.fm2'
SEED_SHA256 = '219716e35dc3d845ae63ae9db5f60543f78bcb038ed9ffdaa77b2a2a27c7312b'
TARGET = {'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,
          '0x000e':8,'0x074e':0,'0x0750':2,'0x0751':0}


def compress(masks):
    edits = []
    for frame, buttons in sorted(masks.items()):
        if edits and edits[-1]['buttons'] == buttons and edits[-1]['frame'] + edits[-1]['length'] == frame:
            edits[-1]['length'] += 1
        else:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
    return edits


def stage_a():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest() == SEED_SHA256
    floor_masks = {frame:'.L....B.' for frame in range(16513,16561)}
    no_facing = dict(floor_masks)
    for frame in [16514,16515]:
        no_facing[frame] = '.L.....A'
    trials = [dict(id='noop', edits=[]),
              dict(id='control-lb-only', edits=compress(floor_masks)),
              dict(id='control-la16514-h2-no-prep', edits=compress(no_facing))]
    for prep, facing, hold in itertools.product([16513,16514], ['R','LR'], [1,2,3,4,6,8]):
        masks = dict(floor_masks)
        masks[prep] = 'R.......' if facing == 'R' else 'RL......'
        for frame in range(prep + 1, prep + 1 + hold):
            masks[frame] = '.L.....A'
        trials.append(dict(id=f'p{prep}-{facing}-h{hold}', edits=compress(masks)))
    assert len(trials) == 27
    assert len({json.dumps(t['edits'],sort_keys=True) for t in trials}) == 27
    return dict(branch_frame=16512, end_frame=16850, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out', type=Path)
    group.add_argument('--check', action='store_true')
    args = parser.parse_args()
    config = stage_a()
    if args.check:
        assert json.loads((ARM / 'stage-a.json').read_text()) == config
        print('Stage A exactly regenerates 27 entries; seed hash matches; no emulator invoked.')
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x') as file:
            json.dump(config, file, indent=2)
            file.write('\n')
        print('Wrote 27 planned entries:', args.out)
