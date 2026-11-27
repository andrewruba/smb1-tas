#!/usr/bin/env python3
"""Offline current-pack evidence and ordinary fixed-camera prerequisite bound."""
from pathlib import Path
import csv
import hashlib
import json

ROOT=next(p for p in Path(__file__).resolve().parents if (p/'toolchain.json').is_file())
HERE=Path(__file__).resolve().parent
PATHS=[
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'local/experiments/E056/stair-pass-001/trace.csv',
    'experiments/E056-five-enemy-retreat/final-summary.json',
    'experiments/E056-five-enemy-retreat/stair-pass/evidence.json',
    'experiments/E056-five-enemy-retreat/RESULTS.md',
]
with (ROOT/PATHS[2]).open()as f:
    rows={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in csv.DictReader(f)}


def enemy(b,s):
    return dict(slot=s,flag=b[15+s],id=b[22+s],state=b[30+s],
                x=b[110+s]*256+b[135+s]+b[1025+s]/256,
                y=b[207+s],y_high=b[182+s],raw_speed=b[88+s],
                direction=b[70+s],vy=b[160+s],force=b[1076+s],
                position_fraction=b[1047+s],offscreen_mask=b[0x3d8+s],
                collision_bits=b[0x491+s],box=list(b[0x4b0+4*s:0x4b4+4*s]))


b=rows[7900]
inventory=[enemy(b,s)for s in range(5)]
assert [e['id']for e in inventory]==[18,17,18,18,18]
assert all(e['flag']for e in inventory)
assert [inventory[s]['x']for s in (0,2,3,4)]==[3240,3303,3382.5,3328]
assert all(inventory[s]['raw_speed']==248 for s in (0,2,4))
assert inventory[3]['raw_speed']==0 and inventory[3]['state']==5
camera=b[0x71a]*256+b[0x71c]
assert camera==3188 and b[9]==101 and b[0x78f]==108
masked_history=[dict(frame=f,**enemy(rows[f],3))for f in range(7738,7743)]
assert masked_history[2]['offscreen_mask']==0
assert masked_history[3]['offscreen_mask']==4

# Position-only projection of oldest0 with its current -0.5 movement and
# unchanged camera. Offscreen bbox is evaluated before this frame's movement;
# horizontal erasure is checked afterward. These are not gameplay updates.
projected=[]
for f in range(7901,8151):
    pre_x=3240-(f-7901)*0.5
    post_x=pre_x-0.5
    masked=int(pre_x)<=camera-8
    counter=(101+f-7900)&255
    projected.append(dict(frame=f,pre_x=pre_x,post_x=post_x,masked=masked,
                          counter=counter,enemy_collision_eligible=not masked and bool(counter&1),
                          erased=int(post_x)<camera-72))
mask_frame=next(r['frame']for r in projected if r['masked'])
last_collision=max(r['frame']for r in projected if r['enemy_collision_eligible'])
erase_frame=next(r['frame']for r in projected if r['erased'])
assert (mask_frame,last_collision,erase_frame)==(8020,8018,8149)
terrain={}
for x in range(3104,3504,16):
    base=(0x5d0 if (x//256)&1 else 0x500)+(x%256)//16
    terrain[x]={32+i*16:b[base+16*i]for i in range(13)if b[base+16*i]}
assert all(terrain[x]=={208:0x54,224:0x54}for x in range(3104,3328,16))
facts=dict(scope='Offline current E0567900 pack; no emulator, inputs, or game-state writes.',
    pins_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()for p in PATHS},
    player=dict(x=b[109]*256+b[134]+b[1024]/256,y=b[206],size=b[0x754],status=b[0x756],
                state=b[29],speed=b[87],camera=camera,side_timer=b[0x785],frenzy_timer=b[0x78f]),
    inventory=inventory,terrain=terrain,oldslot3_mask_transition=masked_history,
    current_gaps=dict(slot2_minus_old0=63,slot4_minus_old0=88,egg3_minus_old0=142.5),
    conditional_old0_projection=dict(first_masked=mask_frame,last_odd_collision=last_collision,
                                    left_erasure=erase_frame,next_empty_slot_visit=8150,
                                    next_frenzy_expiry=8008,
                                    selected=[r for r in projected if r['frame']in(8008,8018,8019,8020,8148,8149,8150)]),
    limits=['Projection assumes normal unfrozen updates, unchanged camera and no new writer/contact.',
            'Camera advance can only shorten these left-side windows.',
            'A replacement after old0 erases is a different objective from turning old0 alive.'])
import argparse
p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
rendered=json.dumps(facts,indent=2)+'\n'
if args.write: (HERE/'facts.json').write_text(rendered)
else: assert (HERE/'facts.json').read_text()==rendered
print(json.dumps(dict(pins=len(PATHS),inventory_slots=len(inventory),
                     first_masked=mask_frame,last_enemy_collision=last_collision,erasure=erase_frame),indent=2))
