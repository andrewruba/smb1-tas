#!/usr/bin/env python3
"""Build a finite V2 timing batch from the recorded direct 1-1 flag grabs."""

import csv
from hashlib import sha256
import json

from contact import BRANCH, COMMON, LAST, LOCAL, PLAN, PARENTS, ROOT, digest, read_movie


SOURCE = LOCAL / 'contact-001'
OUT = LOCAL / 'generated/grab-timing.json'
SELECTION = LOCAL / 'generated/grab-selection.json'
LIMIT = 96
END = 2520


def select():
    run = json.loads((SOURCE / 'run.json').read_text())
    assert run['status'] == 'complete' and run['definition_sha256'] == digest(PLAN)
    assert run['outputs_sha256']['grabs.csv'] == digest(SOURCE / 'grabs.csv')
    plan = json.loads(PLAN.read_text())
    seeds = {seed['id']: seed for seed in plan['seeds']}
    movement = (0x03, 0x1d, 0x33, 0x45, 0x57, 0x86, 0x9f, 0xce, 0x400, 0x416,
                0x433, 0x479, 0x490, 0x700, 0x702, 0x703, 0x705, 0x709, 0x70a, 0x70f,
                0x71a, 0x71c, 0x723, 0x77f, 0x785, 0x7f8, 0x7f9, 0x7fa)
    representatives = {}
    with (SOURCE / 'grabs.csv').open() as stream:
        for row in csv.DictReader(stream):
            frame = int(row['frame'])
            ram = bytes.fromhex(row['ram_hex'])
            masks = bytes.fromhex(row['masks_hex'])
            assert row['seed'] in seeds and BRANCH < frame <= LAST
            assert len(masks) == frame - BRANCH and all(mask in plan['actions'] for mask in masks)
            assert len(ram) == 2048 and ram[0xe] == 5 and ram[0x1d] == 3
            assert ram[0xce] == int(row['y']) and ram[0x45] == int(row['moving'])
            assert ram[0x400] / 256 == float(row['fraction'])
            group = (frame, bytes(ram[address] for address in movement))
            representatives.setdefault(group, (row, ram, masks))
    ranked = sorted(representatives.values(), key=lambda point: (
        not (165 <= point[1][0xce] <= 167 and point[1][0x45] == 1),
        int(point[0]['frame']), point[1][0x45] != 1, -point[1][0x400],
        point[0]['seed'], point[2]))
    return ranked[:LIMIT], len(representatives), seeds


def config(selection, seeds):
    _, _, _, baseline = read_movie(PARENTS['stock'][0])
    trials = []
    provenance = {}
    for index, (row, ram, inputs) in enumerate(selection, 1):
        name = f'grab-{index:02d}'
        seed = seeds[row['seed']]
        _, _, _, movie = read_movie(ROOT / seed['path'])
        masks = [entry[1] for entry in movie]
        masks[BRANCH:BRANCH + len(inputs)] = inputs
        edits = []
        for frame in range(COMMON + 1, LAST + 1):
            mask = masks[frame-1]
            if mask != baseline[frame-1][1]:
                buttons = ''.join(button if mask & (128 >> i) else '.'
                                  for i, button in enumerate('RLDUTSBA'))
                edits.append(dict(frame=frame, length=1, buttons=buttons))
        assert masks[LAST:] == [entry[1] for entry in baseline[LAST:]]
        trials.append(dict(id=name, edits=edits))
        provenance[name] = {key: value for key, value in row.items() if key != 'ram_hex'}
        provenance[name]['grab_ram_sha256'] = sha256(ram).hexdigest()
    active = {'0x075f': 0, '0x0770': 1, '0x0772': 3}
    definitions = [
        ('grab', 'diagnostic', 1279, LAST, {**active, '0x000e': 5, '0x001d': 3}),
        ('castle', 'diagnostic', 1279, 1550, {**active, '0x000e': 5, '0x0746': 2}),
        ('timer_write', 'diagnostic', 1500, 1900, {**active, '0x000e': 5, '0x0746': 4,
                                                 '0x0796': 6}),
        ('one_two', 'section', 2340, END, {**active, '0x000e': 8, '0x075c': 1,
                                         '0x074e': 2, '0x0750': 192, '0x0751': 0,
                                         '0x006d': 0}),
    ]
    job = dict(schema_version=2, branch_frame=COMMON, end_frame=END, trials=trials,
               milestones=[dict(id=key, kind=kind, start_frame=first, end_frame=last, when=when)
                           for key, kind, first, last, when in definitions],
               references={}, continuations=[],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=COMMON + (len(trials) + 2) * (END - COMMON)))
    return job, provenance


if __name__ == '__main__':
    selected, groups, seeds = select()
    job, provenance = config(selected, seeds)
    with OUT.open('x') as output:
        output.write(json.dumps(job, indent=2) + '\n')
    with SELECTION.open('x') as output:
        output.write(json.dumps(dict(groups=groups, selected=provenance), indent=2) + '\n')
    print(f'{len(selected)} timing replays from {groups} logged movement classes')
