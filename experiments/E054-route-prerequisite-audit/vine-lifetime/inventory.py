#!/usr/bin/env python3
"""Read verified local source only; inventory stock vine and item coordinates."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
paths = ['external/smb1-disassembly/src/prg.asm',
         'external/smb1-disassembly/src/ram.asm',
         'external/smb1-disassembly/src/levels/objects.asm',
         'external/smb1-disassembly/src/levels/levels.asm',
         'experiments/E019-code-inconsistencies/LOADING_AUDIT.md']
source = (ROOT/paths[2]).read_text()
levels = {'L_GroundArea4':'6-2', 'L_GroundArea5':'3-1', 'L_GroundArea9':'2-1',
          'L_GroundArea18':'5-2', 'L_UndergroundArea2':'normal4-2'}
types = {0:'question mushroom/flower',3:'hidden1-up (conditional rendering)',
         4:'brick mushroom/flower',6:'star',8:'brick1-up'}
result = []
for match in re.finditer(r'^(L_\w+):\n(.*?)(?=^L_\w+:|\Z)',source,re.M|re.S):
    label,body = match.groups()
    raw = [int(x,16) for line in body.splitlines() if '.db' in line
           for x in re.findall(r'\$([0-9a-fA-F]{2})',line.split(';')[0])]
    page = 0
    records = []
    for offset in range(2,len(raw),2):
        if raw[offset] == 253:
            break
        a,b = raw[offset:offset+2]
        row = a & 15
        if b & 128:
            page += 1
        if row == 13 and not b & 64:
            if not b & 128:
                page = b & 31
            continue
        if row < 12 and not b & 112:
            records.append(dict(type=b&15,x=page*256+(a&240),y=row*16+32,
                                offset=offset-2,bytes=[a,b]))
    for vine in [r for r in records if r['type']==5]:
        items = [dict(r,kind=types[r['type']],dx=r['x']-vine['x'])
                 for r in records if r['type'] in types]
        items.sort(key=lambda r:abs(r['dx']))
        result.append(dict(level=levels[label],source_label=label,vine=vine,
                           nearby_item_records=items))
assert len(result)==5
four_two = next(r for r in result if r['level']=='normal4-2')
assert (four_two['vine']['x'],four_two['vine']['y']) == (1024,80)
assert [(r['x'],r['y'],r['type']) for r in four_two['nearby_item_records'][:2]] == [(880,144,0),(1296,144,6)]
facts = dict(scope='Source-only inventory. No emulation or gameplay reachability assertion.',
    sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
    vines=result,
    ordinary_vine_child=dict(id=47,flag=1,handler_requires_slot=5,
                            lifecycle_clear='scene initialization, KillAllEnemies, or later primary-vine cleanup'),
    retained_vine_fields=dict(flag_offset='0x0398',height='0x0399',
                             object_offsets='0x039a',start_y='0x039d'))
(OUT/'facts.json').write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps({'pinned_inputs':len(paths),'vine_records':len(result),
                  'nearest_items':[{k:r[k] for k in ['level','vine']} | {'nearest':r['nearby_item_records'][0]}
                                   for r in result]},indent=2))
