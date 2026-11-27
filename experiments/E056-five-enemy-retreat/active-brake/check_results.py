#!/usr/bin/env python3
"""Reproduce observed active-braking results and test the scoped source prediction."""
import argparse,csv,io,json
from generate import HERE,ROOT,sha
from check_definition import check
from observe import validate
import source_model

def artifacts():
    plan,pins=check();out=ROOT/'local/experiments/E056/active-brake-001'
    run=json.loads((out/'run.json').read_text());start=json.loads((out/'start.json').read_text())
    assert run['status']=='complete' and run['actual_completed_frames_verified'] and run['exit_code']==0
    assert start['source']==dict(commit='0a1f32ffd2f07944d0d8eaeb5234b5fd0abc253d',dirty=False)
    assert run['start_sha256']==sha(out/'start.json')
    for name,digest in run['outputs_sha256'].items():assert sha(out/name)==digest,name
    assert all(run[k]==v for k,v in validate(out,512,plan).items())
    with (out/'trace.csv').open() as f:ram={int(r['frame']):bytes.fromhex(r['ram_hex']) for r in csv.DictReader(f)}
    failure=next(f for f,b in ram.items() if f>=7469 and b[14]==11);assert failure==7793
    model=source_model.run();assert model['historical_field_checks']==372
    for p in model['prediction']:
        frame=p['frame'];assert source_model.decode(ram[frame])=={k:v for k,v in p.items() if k!='frame'},frame
    assert len(model['prediction'])==30
    b=ram[7740];assert (source_model.decode(b)['x'],b[0xce],b[0x57],b[0x1d],b[14])==(3372.25,112,0,0,8)
    b=ram[7752];assert (b[0x11],b[0x18],b[0x20],b[0x70]*256+b[0x89]+b[0x403]/256)==(1,18,5,3329)
    live={f:b for f,b in ram.items() if 7469<=f<failure}
    assert all((b[0x75f],b[0x75c],b[0x770],b[0x772],b[14])==(3,0,1,3,8) for b in live.values())
    assert not any(b[15+s] and b[22+s] in (48,49) for b in live.values() for s in range(6))
    assert all(b[0x71a]*256+b[0x71c]==3188 for f,b in live.items() if f>=7669)
    b=ram[failure];boxes=dict(counter=b[9],player=list(b[0x4ac:0x4b0]),spiny4=list(b[0x4c0:0x4c4]))
    a,c=boxes['player'],boxes['spiny4'];assert max(a[0],c[0])<=min(a[2],c[2]) and max(a[1],c[1])<=min(a[3],c[3])
    samples=[]
    for f in [7710,7711,7719,7731,7740,7752,7770,7780,7791,7792,7793,7900]:
        b=ram[f];samples.append(dict(frame=f,scope='original_life' if f<failure else 'failure_or_later',**source_model.decode(b),engine=b[14],camera=b[0x71a]*256+b[0x71c],occupied=sum(bool(b[15+s]) for s in range(5)),spiny4_x=b[0x72]*256+b[0x8b]+b[0x405]/256,spiny4_y=b[0xd3]))
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=list(samples[0]),lineterminator='\n');w.writeheader();w.writerows(samples)
    result=dict(id='E056',arm='active-brake',completed_frames=7900,snapshots=633,control_pairs=443,
        original_prediction_fields_matched=372,new_emulator_prediction_fields_matched=360,
        first_death=failure,death_contact=boxes,stop=dict(frame=7740,x=3372.25,y=112,raw_speed=0),
        slot2_replacement=dict(frame=7752,x=3329),castle_objects_observed=False,timing_gain=None,
        files_sha256={str(p.relative_to(ROOT)):sha(p) for p in [out/'run.json',out/'start.json',out/'trace.csv',out/'sequence.csv',out/'movie.fm2',out/'complete.json',HERE/'source_model.py',HERE/'definition.json']})
    return {'evidence.json':json.dumps(result,indent=2)+'\n','checkpoints.csv':stream.getvalue()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,data in artifacts().items():
        if a.write:(HERE/name).write_text(data)
        else:assert (HERE/name).read_text()==data,name
    print('E056 braking:7900frames,633snapshots,443controlpairs,360changed-path model fields match;death7793.')
