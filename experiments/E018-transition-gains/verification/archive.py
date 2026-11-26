#!/usr/bin/env python3
"""Archive completed E018 FCEUX section checks; never starts an emulator."""
import csv
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ROM_SHA='f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
CORE_SHA='7f8c4de60471037d7122dc9ca8801987fcdf186736c7d081d576260ddd8b9a05'
WORKER=ROOT/'experiments/E017-acceleration-physics/physics/trace.lua'
DRIVER=WORKER.with_suffix('.py')
WORKER_SHA='5ae9759abb3e9514dc92d15852bdd051a3cee4ff7530536218f73a404d2dd0b5'
DRIVER_SHA='154da662a951b8a51364fcb1d032f2e7f3158b46852963e1dffb73c43b4788ac'
SPECS={
 'airborne':('E018','fceux-airborne-001',16160,16360,'a547ff76b3a051863ca132382ab7f59cbf4c835b48ef14662dc293610aa1bb30'),
 'force_pilot':('E018','fceux-force-pilot-001',7066,7109,'d206a2b1eee94810a4b411d2c5ab34cd3137e73159a83aaab5ed2293b87c4eb7'),
 'turn_hop':('E018','fceux-turn-hop-001',16512,16540,'34663b3808b4286a84c9b8aeb7bcedbfd0355a1adb1e095f1734a99022573029'),
 'turn_water':('E018','fceux-turn-water-001',16512,16745,'08ebd67d75c2272e6887b8f4cbfbf916bd35e45118368b8a516578be8fcc3d22'),
 'camera_control':('E017','physics-camera-nine-001',6700,8000,'6550aed18e37b3edd61326edebd36cd5212c7ce662443a80a0624e4690020695'),
 'r000_control':('E017','physics-baseline-001',1,17868,'66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path,hook=False):
    with path.open(newline='') as file:
        return [{k:(v if k=='site' else int(v)) for k,v in row.items()} for row in csv.DictReader(file)]


def write_csv(path,rows):
    with path.open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def position(row):
    return row['x_page']*256+row['x']+row['x_sub']/256


def friction(row):
    return row['friction_high']*256+row['friction_low']


def first(rows,predicate,start=0):
    return next((f for f,row in rows.items() if f>=start and predicate(row)),None)


def room(row):
    return all(row[k]==v for k,v in dict(world=7,level=3,mode=1,task=3,engine=8,area_type=3,area_pointer=101,entrance_page=12,x_page=12).items())


def water(row):
    return all(row[k]==v for k,v in dict(world=7,level=3,mode=1,task=3,engine=8,area_type=0,area_pointer=2,entrance_page=0).items())


def load(name,toolchain):
    episode,directory,start,end,movie_hash=SPECS[name]
    local=ROOT/'local/experiments'/episode/directory
    meta=json.loads((local/'validation.json').read_text())
    assert meta['status']=='complete' and (local/'complete.txt').read_text()=='ok\n'
    assert (meta['start_frame'],meta['end_frame'])==(start,end)
    assert meta['settings']==dict(PAL=0,NewPPU=0)
    command=meta['command']
    movie=Path(meta['movie']);rom=ROOT/toolchain['baseline']['local_rom_path'];binary=Path(toolchain['fceux']['binary_path'])
    assert command==[str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1','--playmov',str(movie),'--loadlua',str(WORKER),str(rom)]
    expected=dict(movie=movie_hash,rom=ROM_SHA,emulator=CORE_SHA,worker=WORKER_SHA,driver=DRIVER_SHA)
    actual_paths=dict(movie=movie,rom=rom,emulator=binary,worker=WORKER,driver=DRIVER)
    assert meta['hashes']==expected
    for field,path in actual_paths.items():
        assert sha(path)==expected[field],(name,field,'current file hash mismatch')
    for field,file in [('trace_sha256','trace.csv'),('hooks_sha256','hooks.csv')]:
        assert sha(local/file)==meta[field],(name,file,'raw evidence hash mismatch')
    for file,identity in meta['screenshots_sha256'].items():
        assert sha(local/file)==identity
    trace=read_csv(local/'trace.csv');hooks=read_csv(local/'hooks.csv')
    assert [r['frame'] for r in trace]==list(range(start,end+1))
    assert all(start<=r['frame']<=end for r in hooks)
    inputs=[line.split('|') for line in movie.read_text().splitlines() if line.startswith('|')]
    assert len(inputs)==17868 and all(len(row)==6 for row in inputs)
    assert not any(line.startswith('savestate ') for line in movie.read_text().splitlines())
    evidence=dict(local_run=str(local.relative_to(ROOT)),validation=meta,
                  validation_sha256=sha(local/'validation.json'),complete_sha256=sha(local/'complete.txt'),
                  current_files_verified={field:str(path) for field,path in actual_paths.items()},
                  trace_rows=len(trace),instruction_rows=len(hooks),input_rows=len(inputs))
    return dict(meta=meta,trace={r['frame']:r for r in trace},hooks=hooks,inputs=inputs,evidence=evidence)


def main():
    toolchain=json.loads((ROOT/'toolchain.json').read_text())
    assert toolchain['fceux']['binary_sha256']==CORE_SHA
    assert sha(ROOT/'external/smb1-disassembly/src/prg.asm')=='01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137'
    worker=WORKER.read_text()
    assert 'emu.setreadonly(true)' in worker
    assert 'memory.write' not in worker and 'savestate.load' not in worker
    data={name:load(name,toolchain) for name in SPECS}
    base=data['r000_control']['trace'];camera=data['camera_control']['trace']
    selected=[];instructions=[]
    def select(name,frames):
        trace=data[name]['trace']
        for frame in sorted(frames):
            selected.append(dict(run=name,**trace[frame]))

    airborne=data['airborne']['trace']
    air_physics=[r for r in data['airborne']['hooks'] if r['frame']==16184 and r['site']=='physics']
    assert len(air_physics)==1
    hook=air_physics[0]
    assert all(hook[k]==v for k,v in dict(state=1,lr=1,ud=4,saved_pad=5,engine=8).items())
    assert airborne[16183]['state']==1 and airborne[16183]['y']==62
    assert all(airborne[16184][k]==v for k,v in dict(state=0,engine=3,y=64,y_high=1).items())
    assert first(airborne,lambda r:r['engine']==3)==16184
    assert first(airborne,room)==first(base,room,16160)==16354
    assert first(base,lambda r:r['engine']==3,16160)==16184
    control_hook=[r for r in data['r000_control']['hooks'] if r['frame']==16184 and r['site']=='physics']
    assert len(control_hook)==1 and all(control_hook[0][k]==v for k,v in dict(state=0,lr=0,ud=4,saved_pad=4).items())
    air_frames={16160,16163,16164,16168,16174,16179,16180,16181,16182,16183,16184,16185,16353,16354,16360}
    select('airborne',air_frames);select('r000_control',air_frames)
    for name in ['airborne','r000_control']:
        for row in data[name]['hooks']:
            if row['frame'] in [16183,16184]:
                instructions.append(dict(run=name,**row))
    airborne_result=dict(physics_frame=16184,pre_collision_state=1,retained_lr=1,retained_ud=4,
                         after_state=0,after_engine=3,after_y=64,pipe_entry=16184,
                         baseline_pipe_entry=16184,next_room_ready=16354,baseline_next_room_ready=16354,
                         next_room_gain=0,full_run_gain=None,
                         interpretation='Airborne Down+Right survives input filtering and enters on the landing frame; this selected route ties the room.')

    pilot=data['force_pilot']['trace']
    assert pilot[7066]==camera[7066]
    for frame in range(7067,7110):
        a,b=pilot[frame],camera[frame]
        assert (a['x_force']-b['x_force'])%256==28
        ignored={'x_force'}
        if frame==7067:
            assert (b['saved_pad'],a['saved_pad'])==(193,192)
            ignored.add('saved_pad')
        assert all(a[key]==b[key] for key in a if key not in ignored),(frame,'unexpected pilot trace difference')
    original_inputs=data['camera_control']['inputs'];changed=data['force_pilot']['inputs']
    diff=[i+1 for i,(a,b) in enumerate(zip(original_inputs,changed)) if a!=b]
    assert diff==[7067]
    assert original_inputs[7066][2][0]=='R'
    expected=original_inputs[7066].copy();expected[2]='.'+expected[2][1:]
    assert changed[7066]==expected
    pilot_frames={7066,7067,7068,7075,7090,7103,7104,7105,7109}
    select('force_pilot',pilot_frames);select('camera_control',pilot_frames)
    pilot_result=dict(equal_reference_frame=7066,verified_force_frames=[7067,7109],verified_frame_count=43,
                       force_delta_mod256=28,force_only_difference_except=dict(frame=7067,field='saved_pad',baseline=193,candidate=192),
                       equal_fields=[k for k in pilot[7066] if k not in ['x_force','saved_pad']],
                       deliberate_input_change=dict(frame=7067,operation='omit only Right; preserve A+B'),
                       parent='camera_control',full_run_gain=None,
                       interpretation='Reachable hidden acceleration remainder changes without changing the other recorded movement, camera, destination or timer fields. The comparison is not complete emulator-state equality.')

    hop=data['turn_hop']['trace']
    assert all(hop[16512][k]==v for k,v in dict(state=0,x_speed=254,x_force=96,running_speed=40,facing=2,moving=2).items())
    assert all(hop[16513][k]==v for k,v in dict(state=0,x_speed=0,x_force=208,running_speed=40,facing=1,moving=2).items())
    for frame in range(16514,16534):
        r=hop[frame]
        assert r['state']==1 and r['running_speed']==40 and r['cap_right']==24 and friction(r)==416
    assert first(hop,lambda r:r['state']==0 and r['engine']==8,start=16514)==16534
    assert all(hop[16534][k]==v for k,v in dict(state=0,engine=8,y=128,y_high=1,x_speed=232,x_force=176,collision=255,side_timer=0,area_pointer=2,entrance_page=0).items())
    assert position(hop[16534])==3436.9375 and hop[16534]['camera_page']*256+hop[16534]['camera_x']==3345
    select('turn_hop',{16512,16513,16514,16515,16522,16529,16533,16534,16535,16540})
    hop_result=dict(preparation_frame=16513,prepared_speed=0,prepared_force=208,retained_running_speed=40,
                     airborne_friction=416,airborne_speed_cap=24,verified_air_frames=[16514,16533],
                     first_landing=16534,landing_x=3436.9375,landing_y=128,landing_speed=-24,
                     landing_force=176,landing_camera=3345,full_run_gain=None,
                     interpretation='The preserved fast-walking state and facing mismatch are independently reproduced; geometry and later timing still determine usefulness.')

    late=data['turn_water']['trace']
    assert all(late[16540][k]==v for k,v in dict(state=0,engine=8,x_absolute=28,facing=1,moving=2).items())
    assert late[16541]['state']==1 and late[16541]['cap_right']==40 and friction(late[16541])==456
    assert all(late[16545][k]==v for k,v in dict(x_speed=0,x_absolute=37,side_timer=16,y=104).items())
    assert first(late,lambda r:r['engine']==3)==16570
    assert late[16570]['state']==0 and late[16570]['y']==80
    assert first(late,water)==16740 and first(base,water,16512)==16719
    select('turn_water',{16512,16535,16536,16539,16540,16541,16544,16545,16546,16547,16555,16569,16570,16739,16740,16745})
    select('r000_control',{16549,16718,16719})
    late_result=dict(qualified_running_jump=16541,airborne_friction=456,airborne_speed_cap=40,
                      first_side_collision=16545,collision_y=104,actual_speed_after_collision=0,cached_absolute_after_collision=37,
                      pipe_entry=16570,water_ready=16740,baseline_water_ready=16719,water_frames_later=21,
                      water_gain=-21,full_run_gain=None,
                      interpretation='The tested return recovers and enters the correct water area 21 frames late. This section trace does not measure a full-run finish or establish full-run failure.')
    write_csv(HERE/'checkpoints.csv',selected)
    write_csv(HERE/'instruction-checkpoints.csv',instructions)
    report=dict(status='complete',scope='independent original-start section and mechanism verification; not full-run candidate timing',
                new_emulator_runs_by_archive=0,archived_e018_runs=4,reused_e017_controls=2,
                emulator=dict(version=toolchain['fceux']['version'],sha256=CORE_SHA,PAL=0,NewPPU=0),
                evidence={name:run['evidence'] for name,run in data.items()},
                measured=dict(airborne_entry=airborne_result,force_class_pilot=pilot_result,turn_hop=hop_result,late_water=late_result),
                instruction_scope='Only airborne entry and its R000 control fall inside the unchanged observer hook windows. Pilot and turn traces have header-only hooks.csv; their claims use after-frame observations, not invented instruction samples.',
                limitations=['Four selected movies are checked; this is not an exhaustive input-space result.',
                             'No earlier room or level transition is demonstrated by these four checks.',
                             'No E018 candidate full finish is measured or certified here; no record promotion is supported.',
                             'Equal listed trace fields do not prove full RAM, PPU, APU or complete emulator-state equality.'],
                provenance=dict(archive_script_sha256=sha(Path(__file__)),toolchain_sha256=sha(ROOT/'toolchain.json'),
                                source='external/smb1-disassembly/src/prg.asm',source_sha256=sha(ROOT/'external/smb1-disassembly/src/prg.asm')),
                compact_outputs_sha256={name:sha(HERE/name) for name in ['checkpoints.csv','instruction-checkpoints.csv']})
    (HERE/'effects-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(checkpoint_rows=len(selected),instruction_rows=len(instructions),
                         airborne_room=16354,pilot_force_delta=28,hop_landing=16534,late_water=16740,late_water_loss=21),indent=2))


if __name__=='__main__':
    main()
