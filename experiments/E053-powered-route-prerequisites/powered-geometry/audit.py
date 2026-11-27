#!/usr/bin/env python3
"""Read-only powered-size/contact and ordinary-motion bound; never emulate."""
import csv,json,hashlib,math,re
from pathlib import Path
ROOT=Path.cwd()
HERE=ROOT/'local/experiments/next-mechanisms/powered-geometry'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):return list(csv.DictReader(path.open()))
def array(src,label):
 text=src.split(label+':',1)[1].split('\n\n',1)[0]
 return [int(s,16) for line in text.splitlines() for s in re.findall(r'\$([0-9a-fA-F]{2})',line.split(';')[0])]
paths=['external/smb1-disassembly/src/prg.asm','external/smb1-disassembly/src/ram.asm',
 'local/experiments/E025/fresh-r000-001/trace.csv','local/experiments/E025/fresh-r000-001/columns.csv',
 'local/experiments/E046/pilot-001/trace.csv','local/experiments/E046/pilot-001/run.json',
 'local/experiments/E053/acquisition-001/run.json','local/experiments/E053/acquisition-001/episodes.csv',
 'local/experiments/E053/acquisition-001/trace.csv','local/experiments/E053/acquisition-001/milestones.csv',
 'experiments/E049-enemy-assisted-endings/damage-source-review/README.md',
 'experiments/E047-flag-moving-direction/big-mario-contact-audit.md',
 'experiments/E033-position-geometry-audit/entrance-prerequisites.md',
 'experiments/E044-upstream-paratroopa/coast-audit.md','experiments/E046-retimed-paratroopa/source-audit.md']
src=(ROOT/paths[0]).read_text()
x=array(src,'BlockBuffer_X_Adder');y=array(src,'BlockBuffer_Y_Adder');box=array(src,'BoundBoxCtrlData')
assert x[:21]==[8,3,12,2,2,13,13]*3
assert y[:21]==[4,32,32,8,24,8,24,2,32,32,8,24,8,24,18,32,32,24,24,24,24]
assert box[:12]==[2,8,14,32,3,20,13,32,2,20,14,32]
assert max(array(src,'FrictionData'))*2==456
trace={int(r['frame']):r for r in rows(ROOT/paths[2])}
columns=rows(ROOT/paths[3]);terrain={}
for visit in range(14,19):
 selected=[r for r in columns if int(r['visit'])==visit]
 tiles=sorted({c for r in selected for c in bytes.fromhex(r['tiles_hex'])})
 terrain[str(visit)]={'columns':len(selected),'metatiles':tiles}
 assert not(set(tiles)&{0x51,0x52,0x53,0x55,0x56,0x57,0x58,0x59,0x5a,0x5b,0x5c,0x5d,0x5e})
assert [(int(r['world_column'])*16,32+16*i) for r in columns if int(r['visit'])in range(14,19) for i,c in enumerate(bytes.fromhex(r['tiles_hex'])) if c==0x5f]==[(2400,144)]
# Preserved observations, never synthetic game states.
states=[]
for r in rows(ROOT/paths[4]):
 f=int(r['frame'])
 if r['episode_id']=='noop' or not 16065<=f<=16071:continue
 b=bytes.fromhex(r['ram_hex'])
 states.append(dict(episode_id=r['episode_id'],frame=f,counter=b[9],x_256=((b[109]*256+b[134])*256+b[1024]),y=b[206],vy=b[159],player_bbox=list(b[1196:1200]),enemy0_id=b[22],enemy0_bbox=list(b[1200:1204]),enemy0_x=b[110]*256+b[135],enemy0_y=b[207],ram_sha256=hashlib.sha256(b).hexdigest()))
assert len(states)==21
base=[r for r in states if r['episode_id']=='baseline']
assert base[2]['frame']==16067 and base[2]['player_bbox'][2]+1==126 and base[2]['enemy0_bbox'][0]==128
assert base[4]['frame']==16069 and base[4]['player_bbox']==[115,194,125,206] and base[4]['enemy0_bbox']==[122,181,134,193]
# Actual current acquisition endpoint and its pinned output integrity.
run=ROOT/'local/experiments/E053/acquisition-001';manifest=json.loads((run/'run.json').read_text())
assert manifest['status']=='complete'
for name,digest in manifest['outputs_sha256'].items():assert sha(run/name)==digest,name
endpoint=next(r for r in rows(run/'episodes.csv')if r['episode_id']=='catch-11636')
b=bytes.fromhex(endpoint['terminal_ram_hex']);assert int(endpoint['end_frame'])==11730
assert b[14]==8 and b[87]==5 and b[0x754]==0 and b[0x756]==1
start256=(b[109]*256+b[134])*256+b[1024];assert start256==411856
# Both horizontal probe coordinates and the original-X nibble gate are required.
pole=3456
contact=[p for p in range(pole-32,pole+32) if 6<=p%16<10 and any(pole<=p+dx<pole+16 for dx in [2,13])]
assert contact==[3446,3447,3448,3449,3462,3463,3464,3465]
# Grant +2 raw speed each update, cap40 immediately, no geometry loss.
def displacement256(n):return sum(min(40,5+2*k)*16 for k in range(1,n+1))
n=next(n for n in range(1,2000)if start256+displacement256(n)>=min(contact)*256)
assert n==743
assert start256+displacement256(n-1)==int(3445.75*256)
assert start256+displacement256(n)==int(3448.25*256)
# Clock conditional: flag is processed before RunGameTimer. With59 frozen
# updates, use the original after-frame clock at F-60 to allow for that skip.
def clock(f):
 r=trace[f];return int(r['clock0'])*100+int(r['clock1'])*10+int(r['clock2'])
windows={c:[f for f in range(12420,12500)if clock(f-60)==c]for c in [342,341,340]}
assert max(windows[342])==12454 and min(windows[341])==12455 and max(windows[341])==12478 and min(windows[340])==12479
assert clock(12473-60)==341
bound={'start_frame':11730,'start_x_256':start256,'raw_speed':5,'flag_min_presnap_x':3446,'optimistic_steps':n,'earliest_contact':11730+n,'clock_if_59_freeze':341,'zero_firework_task4_lower_bound':11730+n+341+34,'shifted_ticks':[12825,12846,12867],'next_first_tick':12867,'first_tick_change_vs_baseline':17,'assumptions':['ordinary signed horizontal movement and no new position/speed writer','full immediate cap40 and raw acceleration+2 every update are deliberately generous','single completed59-update growth freeze; no other timer hold, death or altered clock service','loaded ordinary star and immediate Bill/no-walk countdown; grants away the1-firework cost','star startsY144 and ordinary raise/task sequencing remains']}
assert bound['zero_firework_task4_lower_bound']==12848
result={'kind':'source and retained-state audit; zero emulation/new input histories','pins':{p:sha(ROOT/p)for p in paths},'background_probes':{'x':x[:21],'y':y[:21]},'player_boxes':{'big':box[:4],'small':box[4:8],'big_crouched':box[8:12]},'loaded_castle_terrain':terrain,'retained_pre_stomp_states':states,'contact_bound':bound,'conditional_flag_clock_windows':{str(c):[min(fs),max(fs)]for c,fs in windows.items()}}
(HERE/'facts.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pins':len(paths),'retained_contact_states':len(states),'castle_columns':sum(r['columns']for r in terrain.values()),'min_flag':min(contact),'contact_bound':11730+n,'task4_bound':bound['zero_firework_task4_lower_bound'],'new_inputs':0,'emulator_updates':0}))
