#!/usr/bin/env python3
"""Read existing observations only; no emulator, inputs, or state changes."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SOURCES = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'experiments/E038-raised-pipe-input-beam/search.lua',
    'experiments/E044-upstream-paratroopa/coast-audit.md',
    'experiments/E044-upstream-paratroopa/earlier-floor-audit.md',
    'local/experiments/E038/approach-001/search.json',
    'local/experiments/E038/approach-001/entries.csv',
    'local/experiments/E038/approach-001/useful.csv',
    'local/experiments/E038/approach-001/paths.csv',
    'local/experiments/E044/observed-001/observation.json',
    'local/experiments/E044/observed-001/geometry-ram.csv',
    'local/experiments/E044/recovery-observed-001/observation.json',
    'local/experiments/E044/recovery-observed-001/geometry-ram.csv',
]

def rows(path):
    with (ROOT / path).open() as f:
        yield from csv.DictReader(f)

def head_region(x, y):
    # Returned $04 is Mario Y's nibble, not the sampled head coordinate.
    return 2392 <= x < 2408 and 126 <= y <= 141 and y % 16 >= 4

def state(r):
    return dict(x=r[0x6d]*256+r[0x86]+r[0x400]/256, y=r[0xce],
                speed=r[0x57]-(256 if r[0x57]>=128 else 0),
                vy=r[0x9f]-(256 if r[0x9f]>=128 else 0),
                state=r[0x1d], engine=r[0xe], tile=r[0x646],
                bounce_timer=r[0x784])

def calculate():
    result = {'new_histories': 0, 'new_emulated_frames': 0,
              'pins': {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
                       for p in SOURCES}, 'e044': {}, 'e038': {}}
    for directory in ('observed-001', 'recovery-observed-001'):
        path=f'local/experiments/E044/{directory}/geometry-ram.csv'
        counts=Counter(); gate_counts=Counter(); histories=Counter(); regions=[]
        for a in rows(path):
            if not a['frame']:
                continue
            f=int(a['frame']); r=bytes.fromhex(a['ram_hex']); s=state(r)
            assert len(r)==2048
            counts[s['tile']]+=1; histories[a['trial_id']]+=1
            if 16125 <= f <= 16183:
                gate_counts[s['tile']]+=1
            if head_region(s['x'],s['y']):
                regions.append([a['trial_id'],f,s])
            if directory=='observed-001' and a['trial_id']=='baseline' and f==16070:
                result['envelope_anchor']={'frame':f,**s}
            if directory=='recovery-observed-001' and a['trial_id']=='jump-16090-h6' and f==16150:
                result['terrain_witness']={'trial_id':a['trial_id'],'frame':f,'state':s,'columns':{}}
                for x in (2384,2400,2416,2432,2448):
                    base=(0x500 if x//256%2==0 else 0x5d0)+(x%256)//16
                    result['terrain_witness']['columns'][str(x)]={str(y):r[base+y-32] for y in range(32,225,16)}
        result['e044'][directory]={'rows':sum(counts.values()),'history_rows':dict(histories),
                                  'tile_counts':{str(k):v for k,v in sorted(counts.items())},
                                  'tile_counts_16125_16183':{str(k):v for k,v in sorted(gate_counts.items())},
                                  'postframe_head_region':regions}
        assert set(gate_counts)=={95} and not regions
    count=Counter()
    for a in rows('local/experiments/E038/approach-001/entries.csv'):
        r=bytes.fromhex(a['ram_hex']); assert len(r)==2048
        count[r[0x646]]+=1
    result['e038']['entry_tile_counts']={str(k):v for k,v in sorted(count.items())}
    assert count=={95:414}
    for filename in ('useful.csv','paths.csv'):
        n=0; regions=[]; support=[]
        for a in rows('local/experiments/E038/approach-001/'+filename):
            n+=1; x=float(a['x']); y=int(a['y'])
            if head_region(x,y): regions.append([int(a['frame']),x,y,int(a['yspeed'])])
            if 2388 <= x < 2420 and y==112 and int(a['state'])==0:
                support.append([int(a['frame']),x])
        result['e038'][filename]={'rows':n,'postframe_head_region':regions,'logged_y112_support':support}
        assert not regions and not support
    run=json.loads((ROOT/'local/experiments/E038/approach-001/search.json').read_text())
    result['e038']['search']={k:run[k] for k in ('status','adaptive_expansions','generated_entry_states','terminal_continuations','best_room_ready')}
    # Deliberately generous ordinary-terrain lower bounds; see README assumptions.
    assert 2188.5625 + 81*2.5 < 2392 <= 2188.5625 + 82*2.5
    assert sum((1,2,3,4,5,6,6,6)) < 176-141
    assert 11*5+1 < 176-116
    assert 8*5+1 < 112-68
    result['conditional_bound']={'earliest_head':16152,'fall_floor_min':9,
        'floor_to_support_min':13,'support_to_pipe_min':10,
        'entry_min':16184,'required_entry':16183,
        'scope':'same fullspeed envelope; ordinary small-Mario terrain only; no enemy bounce or external position writer'}
    return result

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--write',action='store_true')
    args=parser.parse_args(); data=calculate(); path=HERE/'facts.json'
    if args.write:
        path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    else:
        assert json.loads(path.read_text())==data
    print('PASS: 13 pins, 12,640 E044 RAM rows, 414 E038 entry RAM rows; no new gameplay')

if __name__=='__main__': main()
