#!/usr/bin/env python3
"""Read retained evidence and calculate scoped ending/pause bounds; no emulator."""
import csv,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(p.open())]
paths=['external/smb1-disassembly/src/prg.asm','external/smb1-disassembly/src/ram.asm','external/smb1-disassembly/src/music-engine.asm','external/smb1-disassembly/src/music-data.asm','local/reference/smb1-disassembly/smb1.lst',
 'local/experiments/E025/fresh-r000-001/trace.csv','local/experiments/E019/fceux-pause-001/trace.csv','experiments/E019-code-inconsistencies/candidates/pause-52-earlier-game-shot.fm2',
 'experiments/E019-code-inconsistencies/pause/evidence/summary.json','experiments/E048-tied-entry-phase/flag-entry-phase-audit.md','experiments/E051-castle-star-slot-overwrite/README.md',
 'experiments/E053-powered-route-prerequisites/transition-followup/README.md','experiments/E053-powered-route-prerequisites/RESULTS.md','local/experiments/E043/fceux-donor-001/trace.csv']
pins={p:sha(ROOT/p) for p in paths}
e019=json.loads((ROOT/paths[8]).read_text())
for p in [paths[0],paths[5],paths[6]]:
 if p in e019['source_artifact_sha256']:assert pins[p]==e019['source_artifact_sha256'][p]
rs=rows(ROOT/paths[5]);by={r['frame']:r for r in rs};endings=[]
for world,level in [(0,0),(3,0),(7,0),(7,1),(7,2)]:
 subset=[r for r in rs if (r['world'],r['level'])==(world,level)]
 first=next(r['frame'] for r in subset if r['mode']==1 and r['task']==3 and r['engine'] in [4,5])
 st={n:next(r['frame'] for r in subset if r['frame']>=first and r['star_task']==n) for n in [2,3,4,5]}
 r=by[st[2]];D=100*r['clock0']+10*r['clock1']+r['clock2'];i=by[st[4]]['interval']
 assert st[3]==st[2]+D+1 and st[4]==st[2]+D+33
 assert st[5]==st[4]+i+1+5*21
 q=[f for f in range(first,st[5]+1) if by[f]['engine']==5 and by[f]['y']>=174 and by[f-1]['scroll_lock'] and not by[f]['scroll_lock']]
 assert len(q)==1
 endings.append(dict(level=f'{world+1}-{level+1}',flag=first,star2=st[2],clock=D,star3=st[3],star4=st[4],interval_at_star4=i,
  star5=st[5],earlier_star4_deadline=st[4]+i-21,missing_frames=21-i,
  music_queue_frame_inferred=q[0],music_complete_by_inferred=q[0]+325,music_slack_inferred=st[5]-q[0]-325))
with (HERE/'ending-gates.csv').open('w') as stream:
 w=csv.DictWriter(stream,fieldnames=list(endings[0]));w.writeheader();w.writerows(endings)
# Exact PauseRoutine state transition, supplied the already-read controller byte.
def pause_step(status,timer,saved):
 if timer:return status,timer-1,None
 if not saved&16:return status&127,timer,None
 if status&128:return status,timer,None
 return (status^1)|128,43,(status+1)&255
# Existing 52-frame FCEUX pause: compare actual pause fields and frozen clocks.
pr=rows(ROOT/paths[6]);pb={r['frame']:r for r in pr};a=pb[12189]
fields=['world','level','mode','task','engine','state','x_page','x','x_sub','x_speed','y','y_high','y_speed','camera_page','camera_x','interval','frame_counter','timer_divider']
for f in range(12190,12242):
 for key in fields:assert pb[f][key]==a[key]
 assert pb[f]['pause']&1
assert not pb[12242]['pause']&1
movie=[line.split(b'|')[2] for line in (ROOT/paths[7]).read_bytes().splitlines() if line.startswith(b'|')]
def raw(f):return sum(1<<i for i,b in enumerate(movie[f-1]) if b not in (46,32))
status,timer,mask=a['pause'],a['pause_timer'],raw(12189)
for f in range(12190,12243):
 inp=raw(f);saved=inp
 if inp&0x30&mask:saved &=0xcf
 else:mask=inp
 status,timer,_=pause_step(status,timer,saved)
 assert (status,timer)==(pb[f]['pause'],pb[f]['pause_timer'])
# Enumerate only the tiny pause handler state machine: arbitrary Start supplied
# on each frame, granting edge-filter freedom. It still cannot resume before45.
front={(0,0)}; earliest=None
for f in range(46):
 nxt=set()
 for status,timer in front:
  for start in ([16] if f==0 else [0,16]):
   s,t,_=pause_step(status,timer,start)
   if f>0 and s&1==0:
    earliest=f if earliest is None else min(earliest,f)
   else:nxt.add((s,t))
 front=nxt
assert earliest==45
# Separate source-only sound dispatch schedule with no queued music changes:
# pause on frame0, unpause atP; ordinary sound starts once more at0, then no
# MusicHandler until U+43. This does not claim an observed audio trace.
def sound_schedule(P):
 flag=buffer=length=queue=0;music=[]
 for f in range(P+44):
  if flag or queue==1:
   if buffer or queue:
    if not buffer:buffer=flag=queue;length=42
    length-=1
    if not length:
     if buffer==2:flag=0
     buffer=0
  else:music.append(f)
  queue=0
  if f==0:queue=1
  if f==P:queue=2
 return music
for P in [45,52,172]:assert sound_schedule(P)==[0,P+43]
facts={'scope':'Ordinary five R000 flag endings, fixed geometry/object history, TimerControl0, no new state writer; source-only pause/music follow-up.',
 'new_emulator_runs':0,'new_controller_histories':0,'pins':pins,'endings':endings,
 'retained_pause_validation':{'frozen_frames':52,'fields_per_frame':len(fields),'frozen_field_checks':52*len(fields),'pause_timer_pairs':53,'interval_before':a['interval'],'counter_before':a['frame_counter']},
 'source_pause_bound':{'earliest_unpause_after_pause':45,'pause_handler_domain':'Start absent/present at each of46 updates, forced pause at0; grants edge-filter freedom; deduplicates only these two source variables, not game state','music_schedule_checked_durations':[45,52,172],'first_music_update_after_unpause_offset':43,'relative_music_progress_deficit_after_resumption':42},
 'decision':'No new ending-clock pilot justified by pause, audio completion, or same-frame timer ordering in this scoped ordinary state.',
 'limits':['Music completion and pause audio offsets are source calculations, not new audio observations.','RNG keeps advancing during pause; this does not establish complete-state equivalence or reject a new enemy/RNG route that repays pause cost.','Injury/growth, duplicate/missing star and alternate transition writers remain distinct mechanisms already covered by E051/E053.']}
donor={}
for row in csv.DictReader((ROOT/paths[-1]).open()):
 f=int(row['frame'])
 if f not in [7647,7759,7760,7978,8084,8099]:continue
 b=bytes.fromhex(row['ram_hex'])
 donor[f]={'frame':f,'star_task':b[0x746],'music_queue':b[0xfc],'music_buffer':b[0x7b1],'y':b[0xce],'interval':b[0x77f],'slot2_timer':b[0x798],'ram_sha256':hashlib.sha256(b).hexdigest()}
assert donor[7759]['music_queue']==32 and donor[7759]['music_buffer']==0
assert donor[7760]['music_buffer']==32 and donor[8084]['music_buffer']==0
assert donor[7978]['slot2_timer']==6 and donor[8099]['star_task']==5
facts['retained_donor_late_music']={'selected_states':list(donor.values()),'queue_frame':7759,'actual_buffer_start':7760,'actual_buffer_clear':8084,'timer_expiry_star5':8099,'queue_to_expiry':340,'actual_music_slack':15}
(HERE/'facts.json').write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps({'endings':endings,'pause_validation':facts['retained_pause_validation'],'minimum_pause':earliest,'emulation':False},indent=2))
