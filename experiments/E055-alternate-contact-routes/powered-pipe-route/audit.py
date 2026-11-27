#!/usr/bin/env python3
"""Verify source/evidence identities and selected terrain without emulation."""
import sys
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
paths = ['external/smb1-disassembly/src/prg.asm',
 'external/smb1-disassembly/src/ram.asm',
 'local/experiments/E025/fresh-r000-001/trace.csv',
 'local/experiments/E025/fresh-r000-001/columns.csv',
 'experiments/E053-powered-route-prerequisites/powered-geometry/README.md',
 'experiments/E053-powered-route-prerequisites/RESULTS.md',
 'experiments/E033-position-geometry-audit/entrance-prerequisites.md',
 'experiments/E042-top-clip-force-phase/direct-recovery/geometry/RESULTS.md',
 'experiments/E042-top-clip-force-phase/direct-gap/README.md',
 'experiments/E042-top-clip-force-phase/direct-gap/pipe-geometry/evidence/summary.json',
 'experiments/E044-upstream-paratroopa/coast-audit.md']
columns = list(csv.DictReader((ROOT/paths[3]).open()))
castle = [r for r in columns if 14<=int(r['visit'])<=18]
assert len(castle)==332
# Ordinary ground/underground brick graphics; neither occurs in these loaded rooms.
assert not any(t in (0x51,0x52) for r in castle for t in bytes.fromhex(r['tiles_hex']))
four_two = {int(r['world_column'])*16:bytes.fromhex(r['tiles_hex'])
            for r in columns if int(r['visit'])==9}
assert all(four_two[x][3]==0x52 for x in range(640,768,16))
assert four_two[1152][8]==0x12 and four_two[1168][8]==0x13
assert four_two[1248][4]==0x12 and four_two[1264][4]==0x13
assert four_two[1344][8]==0x10 and four_two[1360][8]==0x11
selected = []
power = []
for r in csv.DictReader((ROOT/paths[2]).open()):
    f=int(r['frame'])
    if f in [6584,6784,6785,6803,6843,7172,15274,15719,15917,16163,16184,16354]:
        selected.append({k:int(r[k]) for k in ['frame','visit','engine','state','x_page',
            'x','x_sub','y','speed','y_speed','camera_page','camera_x','player_size','player_status']})
    if int(r['visit'])==9 and int(r['enemy_flag5']) and int(r['enemy_id5'])==46:
        power.append({k:int(r[k]) for k in ['frame','x_page','x','x_sub','y',
            'enemy_state5','enemy_page5','enemy_x5','enemy_y5']})
facts = dict(scope='Source and unchanged retained evidence only; no new inputs or emulator execution.',
 sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
 loaded_8_4_columns=len(castle),ordinary_brick_tiles_in_8_4=0,
 four_two_powerup=dict(first=power[0],first_state6=next(r for r in power if r['enemy_state5']==6),last=power[-1]),
 selected_r000_rows=selected,
 four_two_selected_columns={str(x):four_two[x].hex() for x in [448,464,480,640,656,752,768,784,800,816,1152,1168,1248,1264,1344,1360]},
 shared_pipe_thresholds=dict(pipe1152=dict(side_clear_y_max=135,top_landing_y=128),
                            pipe1248=dict(side_clear_y_max=71,top_landing_y=64),
                            pipe1344=dict(top_landing_y=128,x_min=1348,x_max=1356),
                            castle_pipe2432=dict(side_clear_y_max=71,top_landing_y=64,x_min=2436,x_max=2444)))
(OUT/'facts.json').write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps({'pinned_inputs':len(paths),'loaded_8_4_columns':len(castle),
                  'selected_r000_rows':len(selected),'four_two_powerup':facts['four_two_powerup']},indent=2))
