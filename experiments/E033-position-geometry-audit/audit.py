#!/usr/bin/env python3
"""Check compact E033 evidence from existing files only; never emulate."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFS = [
    'external/smb1-disassembly/src/prg.asm',
    'movies/reference/happylee-smb-warps-1715M.fm2',
    'experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2',
    'experiments/E025-next-route-tests/roof/README.md',
    'experiments/E025-next-route-tests/roof/SUPPLEMENT.md',
    'experiments/E031-position-camera-discovery/evidence/summary.json',
    'local/experiments/E025/roof-map-native-001/trace.csv',
    'local/experiments/E025/roof-supplement-001-observed/checkpoints.csv',
    'local/experiments/E025/fresh-r000-001/trace.csv',
]

def rows(relative):
    with (ROOT / relative).open() as source:
        yield from csv.DictReader(source)

def build():
    roof = []
    for r in rows(REFS[6]):
        if int(r['frame']) in (7562, 7563, 7624):
            ram = bytes.fromhex(r['ram_hex'])
            assert ram[0x416] == 248 and ram[0x70a] == 144
            assert ram[0x433] == 0 and ram[0x1d] == 0 and ram[0xce] == 32
            roof.append(dict(frame=int(r['frame']), y=ram[0xce], state=ram[0x1d],
                             vertical_position_fraction=ram[0x416],
                             downward_force=ram[0x70a], vertical_force=ram[0x433]))
    assert len(roof) == 3
    drop = []
    for r in rows(REFS[7]):
        if r['trial_id'] == 'lastground-lr7628-g2' and int(r['frame']) in (7628,7629,7657):
            speed = int(r['speed'])
            drop.append(dict(frame=int(r['frame']),
                             x=int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256,
                             y=int(r['y']), state=int(r['state']),
                             speed=speed if speed<128 else speed-256,
                             facing=int(r['facing'])))
    assert drop[-1]['x'] == 956.1875 and drop[-1]['state'] == 0
    assert drop[-1]['speed'] == -23
    occupancy = []
    for r in rows(REFS[8]):
        if int(r['frame']) in (7140,7172):
            active = [i for i in range(6) if int(r[f'enemy_flag{i}'])]
            occupancy.append(dict(frame=int(r['frame']), occupied_slots=active,
                                  active_ids=[int(r[f'enemy_id{i}']) for i in active]))
    assert occupancy[0]['occupied_slots'] == [0,1,2,3,4]
    assert occupancy[1]['occupied_slots'] == [1,2,3,4]
    refs = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in REFS}
    assert refs[REFS[0]] == '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137'
    assert refs[REFS[1]] == '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
    assert refs[REFS[2]] == 'd813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d'
    return dict(experiment='E033',status='completed',new_input_trials=0,new_emulator_replays=0,
                roof_grounded_samples=roof,retained_drop_samples=drop,
                existing_r000_occupancy=occupancy,
                ordinary_7710_x_bound=823.6875,required_x_at_most=812.9375,deficit_pixels=10.75,
                refs_sha256=refs,
                note='Existing evidence only; no new timing or global optimality claim.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    data=(json.dumps(build(),indent=2)+'\n').encode()
    path=HERE/'evidence.json'
    if args.write:
        path.write_bytes(data)
    else:
        assert path.read_bytes()==data
    print('E033 existing-evidence checks pass; zero new input trials or emulator replays.')

if __name__ == '__main__':
    main()
