#!/usr/bin/env python3
"""Read retained evidence and enumerate ordinary source gravity; no emulator."""
from pathlib import Path
import sys
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
PATHS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'local/experiments/E025/fresh-r000-001/trace.csv',
    'local/experiments/E025/fresh-r000-001/columns.csv',
    'local/experiments/E016/fceux-upstream-tie-001/trace.csv',
    'local/experiments/E016/fceux-upstream-transient-001/trace.csv',
    'experiments/E015-bill-route-rebuild/shell/README.md',
    'experiments/E015-bill-route-rebuild/double-stomp/CONTINUATION.md',
    'experiments/E049-enemy-assisted-endings/source-review/shell-flag-prerequisites.md',
    'experiments/E050-eight-two-screen-edge/timeline-review/README.md',
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/README.md',
]


def rows(path):
    with (ROOT / path).open() as f:
        yield from csv.DictReader(f)


def summarize(path, e025=False):
    arc, changes, last = [], [], None
    slot = 1 if e025 else 3
    for r in rows(path):
        frame = int(r['frame'])
        if not 12200 <= frame <= 12430:
            continue
        def read(key):
            return int(r[(('enemy_' + key) if e025 else key) + str(slot)])
        flag, eid, state = read('flag'), read('id'), read('state')
        item = dict(frame=frame, slot=slot, flag=flag, id=eid, state=state,
                    x=read('page') * 256 + read('x'), y=read('y'), direction=read('dir'))
        if flag and eid == 14:
            arc.append(item)
        key = flag, eid, state, item['direction']
        if key != last and frame >= 12208:
            changes.append(item)
        last = key
    minimum = min(a['y'] for a in arc)
    return dict(first=arc[0], last=arc[-1], minimum_y=minimum,
                minimum_rows=[a for a in arc if a['y'] == minimum], changes=changes)


# Exact ordinary downward-gravity update order, scoped to a terrain-launched
# green paratroopa: Y104, vy-3, force0, all inherited YMF_Dummy values.
minimums = []
for initial_dummy in range(256):
    y, vy, force, dummy = 104, -3, 0, initial_dummy
    minimum = y
    for _ in range(35):
        total = dummy + force
        dummy = total & 255
        y += vy + (total >> 8)
        total = force + 28
        force = total & 255
        vy += total >> 8
        if vy >= 3 and force >= 128:
            vy, force = 3, 0
        minimum = min(minimum, y)
    minimums.append(minimum)
assert min(minimums) == 61 and max(minimums) == 62

terrain = {}
for r in rows(PATHS[3]):
    x = int(r['world_column']) * 16
    if int(r['visit']) == 12 and 3056 <= x <= 3472:
        terrain[x] = dict(frame=int(r['frame']), tiles_hex=r['tiles_hex'])
assert bytes.fromhex(terrain[3296]['tiles_hex'])[3] == 0x61
assert bytes.fromhex(terrain[3312]['tiles_hex'])[3] == 0x61
assert not any(bytes.fromhex(terrain[3264]['tiles_hex']))
assert not any(bytes.fromhex(terrain[3280]['tiles_hex']))
traces = {
    'R000': summarize(PATHS[2], True),
    'E016_upstream_tie': summarize(PATHS[4]),
    'E016_upstream_transient': summarize(PATHS[5]),
}
assert traces['R000']['minimum_y'] == 62
assert traces['E016_upstream_tie']['minimum_y'] == 61
assert traces['E016_upstream_transient']['minimum_y'] == 61
facts = dict(
    scope='Source arithmetic and existing traces only; no input trials or replay.',
    sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PATHS},
    traces=traces, terrain=terrain,
    ordinary_hop=dict(initial_y=104, initial_vy=-3, initial_force=0,
                      gravity=28, inherited_position_fraction_cases=256,
                      minimum_y_counts={str(y): minimums.count(y) for y in sorted(set(minimums))}),
    final_wall=dict(x=3296, top_y=80, forward_probe_y_offset=20,
                    maximum_clearing_enemy_y=59),
    limits=['Arbitrary inherited initial velocity is not covered by the ordinary-hop enumeration.',
            'No affordable changed launch source or final shell conversion has been demonstrated.',
            'Correct next-section readiness and full-run displayed axe remain scoring authorities.'],
)
(HERE / 'facts.json').write_text(json.dumps(facts, indent=2) + '\n')
print(json.dumps(dict(pinned_inputs=len(PATHS), ordinary_hop=facts['ordinary_hop'],
                     observed_minimum_y={k:v['minimum_y'] for k,v in traces.items()}), indent=2))
