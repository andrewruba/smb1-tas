#!/usr/bin/env python3
"""Verify the complete E056 live stair-pass fixture and bounded transfer gate."""
import argparse,csv,io,json,importlib.util
from generate import HERE,ROOT,sha
from check_definition import check
from observe import validate

def artifacts():
    plan,pins=check();out=ROOT/'local/experiments/E056/stair-pass-001'
    run=json.loads((out/'run.json').read_text());start=json.loads((out/'start.json').read_text())
    assert run['status']=='complete' and run['actual_completed_frames_verified'] and run['exit_code']==0
    assert start['source']['commit']=='5e7cbb2941a731b41e036f937726fd4ad755aaed' and start['source']['dirty'] is False
    assert run['start_sha256']==sha(out/'start.json')
    for name,digest in run['outputs_sha256'].items():assert sha(out/name)==digest,name
    assert all(run[k]==v for k,v in validate(out,512,plan).items())
    with (out/'trace.csv').open() as f:ram={int(r['frame']):bytes.fromhex(r['ram_hex']) for r in csv.DictReader(f)}
    decoder=ROOT/'experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/evidence/check.py'
    spec=importlib.util.spec_from_file_location('old_decode',decoder);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    rows={f:m.decode(f,b) for f,b in ram.items()}
    live={f:r for f,r in rows.items() if f>=7469}
    assert all(m.correct_four_one(r) and r['engine']==8 for r in live.values())
    assert all(r['camera']==3188 for f,r in live.items() if f>=7669)
    assert not any(r[f'enemy{s}_flag'] and r[f'enemy{s}_id'] in (48,49) for r in live.values() for s in range(6))
    assert all(r['enemy1_state']==0 for r in live.values())
    assert min(rows[f]['player_y'] for f in range(7776,7831))==46
    landing=next(f for f in range(7776,7901) if rows[f]['state']==0)
    assert landing==7828
    assert rows[7869]['enemy3_flag']==1 and rows[7870]['enemy3_flag']==0
    assert rows[7879]['enemy3_flag']==0 and rows[7880]['enemy3_flag']==1
    assert (rows[7880]['enemy3_id'],rows[7880]['enemy3_state'],rows[7880]['enemy3_x'])==(18,5,3382.5)
    last=rows[7900]
    assert (last['normal_slots'],last['player_x'],last['player_y'],last['state'],last['speed_raw'])==(5,3372.25,112,0,0)
    assert (last['enemy0_x'],last['enemy0_speed_signed'],last['enemy0_y'])==(3240,-8,184)
    # Source-only immediate bound; not a simulated departure or global impossibility.
    assert 3328-72==3256 and 3256-last['enemy0_x']==16
    chosen=[7775,7776,7786,7793,7806,7823,7828,7830,7845,7869,7870,7879,7880,7900]
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=list(rows[chosen[0]]),lineterminator='\n');w.writeheader();w.writerows(rows[f] for f in chosen)
    result=dict(id='E056',arm='stair-pass',completed_frames=7900,snapshots=633,control_pairs=508,
        first_failure=None,observed_horizon=7900,min_jump_y=46,landing=landing,
        slot3_retired=7870,slot3_replacement=dict(frame=7880,x=3382.5),
        terminal=dict(player_x=3372.25,player_y=112,raw_speed=0,normal_slots=5,camera=3188),
        castle_objects_observed=False,timing_gain=None,
        transfer_prerequisite=dict(kind='source_bound_not_departure_replay',earliest_star_camera=3328,
            spiny_min_x_at_that_camera=3256,actual_slot0_x=3240,shortfall_even_before_travel=16,
            actual_slot0_speed_pixels=-0.5,required='A new turn/replacement/retention mechanism; unchanged leftward travel cannot carry this slot to castle creation.'),
        files_sha256={str(p.relative_to(ROOT)):sha(p) for p in [out/'run.json',out/'start.json',out/'trace.csv',out/'sequence.csv',out/'movie.fm2',out/'complete.json',decoder,HERE/'definition.json',ROOT/'external/smb1-disassembly/src/prg.asm',ROOT/'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/README.md']})
    return {'evidence.json':json.dumps(result,indent=2)+'\n','checkpoints.csv':stream.getvalue()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,data in artifacts().items():
        if a.write:(HERE/name).write_text(data)
        else:assert (HERE/name).read_text()==data,name
    print('E056 stair pass:7900frames,633snapshots,508controlpairs;alive7900;replacement7880;no castle ending.')
