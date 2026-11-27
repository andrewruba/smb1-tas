#!/usr/bin/env python3
"""Reproduce the saved cadence facts using pinned files only; no gameplay."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'toolchain.json').is_file()
            and (p / 'AGENTS.md').is_file())
PINS = {
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/README.md': '73aff77dd8ac724c2d690d05d6bf1270e4e487ee2d19915c495f7b967ef050e3',
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/facts.json': '48712c2ec94fe09f6a1f57116565ecd48eab875a5f07be7b0991682d89367611',
    'external/smb1-disassembly/src/levels/enemies.asm': '6757f4541c62467555302e26135faad42ef2ecc4ae6a267b29ad20c52615efe2',
    'external/smb1-disassembly/src/levels/objects.asm': 'b9fbea0d03404a66977e3f4f400db56e48ece23f104da5e5d383683573b3198b',
    'external/smb1-disassembly/src/prg.asm': '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137',
    'external/smb1-disassembly/src/ram.asm': 'c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164',
    'local/experiments/E025/fresh-r000-001/columns.csv': '4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477',
    'local/experiments/E043/r000-001/observation.json': 'f00007256bab79e462c6605c2c1e3b0c97bc5cefbe3d077e108e15f5e2ebfdc0',
    'local/experiments/E043/r000-001/ram.csv': 'ece0537e34dfcae517852232f5076e19d822adf35daeabf41a359481455b9329',
    'movies/reference/happylee-smb-warps-1715M.fm2': '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b',
}
SELECTED = {3981,4568,4610,4611,4612,4653,4654,4931,4996,5007,5008,
            5009,5265,5309,5324,5362,5424}
ITEMS = {0xc1:'mushroom/flower',0x55:'mushroom/flower',0x5a:'mushroom/flower',
         0x56:'vine',0x5b:'vine',0x57:'star',0x5c:'star',0x59:'1up',
         0x5e:'1up',0x60:'hidden1up'}

def rows(path):
    with (ROOT / path).open() as handle:
        yield from csv.DictReader(handle)

def calculate():
    for path, expected in PINS.items():
        actual = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        assert actual == expected, f'Changed pinned input: {path}'
    result = {'new_input_histories':0, 'new_emulated_frames':0, 'pins':PINS,
              'timer_deviations':[], 'selected_states':[], 'item_tiles':[],
              'indexed_and_direct_writers':[]}
    previous = None
    frames = []
    for row in rows('local/experiments/E043/r000-001/ram.csv'):
        frame = int(row['frame'])
        if not 3981 <= frame <= 5450:
            continue
        ram = bytes.fromhex(row['ram_hex'])
        assert len(ram) == 2048
        frames.append(frame)
        state = {'frame':frame, 'player_x':ram[0x6d]*256+ram[0x86]+ram[0x400]/256,
                 'player_y':ram[0xce], 'camera':ram[0x71a]*256+ram[0x71c],
                 'timer':ram[0x78f], 'powerup_type':ram[0x39],
                 'slot5_flag':ram[0x14], 'slot5_id':ram[0x1b],
                 'slot5_state':ram[0x23],
                 'slot5_x':ram[0x73]*256+ram[0x8c]+ram[0x406]/256,
                 'slot5_y':ram[0xd4],
                 'ordinary_slots':[[ram[0xf+i],ram[0x16+i],ram[0x1e+i]]
                                   for i in range(5)]}
        if previous and ram[0x78f] != max(0, previous[1]-1):
            result['timer_deviations'].append({
                'frame':frame, 'before':previous[1], 'after':ram[0x78f],
                'slot5_before':previous[2:], 'slot5_after':[ram[0x14],ram[0x1b]]})
        if frame in SELECTED:
            result['selected_states'].append(state)
        previous = (frame, ram[0x78f], ram[0x14], ram[0x1b])
    assert frames == list(range(3981,5451))

    items = {}
    for row in rows('local/experiments/E025/fresh-r000-001/columns.csv'):
        if row['world'] != '3' or row['level'] != '0':
            continue
        for index, value in enumerate(bytes.fromhex(row['tiles_hex'])):
            if value in ITEMS:
                x, y = int(row['world_column'])*16, index*16+32
                items[(x,y,value)] = {'x':x,'y':y,'tile':value,'kind':ITEMS[value],
                                      'observed_parse_frame':int(row['frame'])}
    result['item_tiles'] = list(items.values())
    label = ''
    source = ROOT / 'external/smb1-disassembly/src/prg.asm'
    for line, text in enumerate(source.read_text().splitlines(),1):
        if text and not text[0].isspace() and ':' in text:
            label = text.split(':')[0]
        if re.search(r'STA (EnemyFrameTimer|FrenzyEnemyTimer)',text):
            result['indexed_and_direct_writers'].append({
                'line':line,'label':label,'instruction':text.strip().split(';')[0].strip()})
    earliest = 3981 + math.ceil((2360-40)/2.5)
    result['ordinary_item_bound'] = {
        'earliest_reveal_grant':earliest,'deadline':5517,
        'max_integer_item_x':2368+5517-earliest,
        'max_camera_for_live_item':2368+5517-earliest+72,
        'earliest_live_at_camera3200':earliest+3128-2368}
    assert [a['frame'] for a in result['timer_deviations'] if a['after']==0] == [4653,5008]
    assert len(result['selected_states']) == 17 and len(result['timer_deviations']) == 13
    assert len(result['item_tiles']) == 3 and len(result['indexed_and_direct_writers']) == 12
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Regenerate only adjacent facts.json')
    args = parser.parse_args()
    data = (json.dumps(calculate(),indent=2,sort_keys=True)+'\n').encode()
    output = HERE / 'facts.json'
    if args.write:
        output.write_bytes(data)
    else:
        assert output.read_bytes() == data, 'Saved facts differ from exact reconstruction'
    print('PASS: 10 pins; 1470 RAM rows; 17 states; 13 deviations; 12 stores; 3 item tiles; zero gameplay')

if __name__ == '__main__':
    main()
