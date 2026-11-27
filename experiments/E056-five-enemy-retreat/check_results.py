#!/usr/bin/env python3
"""Reproduce compact E056 original-life results from immutable local artifacts."""
import argparse
import csv
import importlib.util
import io
import json
from pathlib import Path
from generate import HERE, ROOT, sha
from observe import validate
from check_definition import check

def artifacts():
    plan,pins=check()
    out=ROOT/'local/experiments/E056/retreat48-002'
    run=json.loads((out/'run.json').read_text())
    start=json.loads((out/'start.json').read_text())
    assert run['status']=='complete' and run['exit_code']==0
    assert run['actual_completed_frames_verified'] is True
    assert start['source']==dict(commit='192b72ec1fbeae8f455dc537a17e6029a45b281e',dirty=False)
    assert start['experiment']=='E056' and start['original_start'] is True
    assert run['start_sha256']==sha(out/'start.json')
    for name,digest in run['outputs_sha256'].items():
        assert sha(out/name)==digest,name
    checks=validate(out,512,plan)
    assert all(run[k]==v for k,v in checks.items())
    retry=json.loads((HERE/'display-retry.json').read_text())
    for name,digest in retry['files_sha256'].items():
        assert sha(ROOT/name)==digest,name
    first_out=ROOT/retry['prior_output']
    assert not any((first_out/f).exists() for f in ('trace.csv','sequence.csv','complete.json'))
    assert (first_out/'movie.fm2').read_bytes()==(out/'movie.fm2').read_bytes()
    decoder=ROOT/'experiments/E051-castle-star-slot-overwrite/donor-wait-pilot/evidence/check.py'
    spec=importlib.util.spec_from_file_location('old_decode',decoder)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    with (out/'trace.csv').open() as stream:
        raw={int(r['frame']):bytes.fromhex(r['ram_hex']) for r in csv.DictReader(stream)}
    rows={f:mod.decode(f,b) for f,b in raw.items()}
    selected={f:r for f,r in rows.items() if f>=7469}
    failure=next(f for f,r in selected.items() if r['engine']==11)
    assert failure==7859
    live={f:r for f,r in selected.items() if f<failure}
    assert all(mod.correct_four_one(r) and r['engine']==8 for r in live.values())
    assert all(r['camera']==3188 for f,r in live.items() if f>=7669)
    assert all(live[f]['normal_slots']==5 for f in (7697,7752,7770,7858))
    assert live[7740]['enemy2_flag']==1 and live[7741]['enemy2_flag']==0
    assert live[7751]['enemy2_flag']==0 and live[7752]['enemy2_flag']==1
    assert (live[7752]['enemy2_id'],live[7752]['enemy2_state'],live[7752]['enemy2_x'])==(18,5,3322.0)
    assert live[7845]['enemy2_state']==0 and live[7844]['enemy2_state']==5
    assert not any(r[f'enemy{s}_flag'] and r[f'enemy{s}_id'] in (48,49) for r in live.values() for s in range(6))
    assert all(r['enemy1_state']==0 for r in live.values())
    assert (live[7858]['player_x'],live[7858]['player_y'])==(3308.6875,176)
    # These boxes establish observed overlap; source parity identifies when it is processed.
    boxes={str(f):dict(counter=raw[f][9],engine=raw[f][14],
        player=list(raw[f][0x4ac:0x4b0]),spiny2=list(raw[f][0x4b8:0x4bc])) for f in (7857,7858,7859)}
    assert boxes['7858']['player']==[123,196,133,208]
    assert boxes['7858']['spiny2']==[130,189,140,195]
    assert boxes['7859']['spiny2']==[130,191,140,197]
    assert boxes['7859']['counter']==60
    chosen=[7469,7669,7670,7682,7696,7697,7701,7717,7740,7741,7751,7752,7770,7800,7844,7845,7857,7858,7859,7900]
    compact=[]
    for f in chosen:
        r=rows[f]
        compact.append(dict(scope='original_life' if f<failure else 'failure_or_later',**r))
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=list(compact[0]),lineterminator='\n');w.writeheader();w.writerows(compact)
    result=dict(id='E056',status='verified_fixed_retreat',definition_pins=pins,
        launched_attempts=2,completed_replays=1,changed_input_histories=1,
        completed_frames_verified=7900,full_ram_snapshots=633,historical_full_ram_pairs=402,
        survival_gain_against_wait512=162,first_death=failure,
        gates=dict(alive_and_five_7697=True,alive_and_five_7770=True,slot2_erased=7741,
            slot2_replacement=7752,slot2_replacement_lands=7845,pole_or_star_loaded=False,
            end_frenzy_observed=False,castle_slot_overwrite=False),
        death_contact=boxes,
        interpretation='Retreat avoids oldcollision; neutral falling preserves leftspeed, continues downstairs, stops3308.6875/Y176; newSpiny2laterkills. No ending or timegain measured.',
        controller_policy='One preserved canonical donor with fixed Left/neutral insertion; no gameplay state writes.',
        source_commit=start['source']['commit'],
        files_sha256={str(p.relative_to(ROOT)):sha(p) for p in [out/'run.json',out/'start.json',out/'trace.csv',out/'sequence.csv',out/'movie.fm2',out/'complete.json',decoder,HERE/'display-retry.json']})
    return {'evidence.json':json.dumps(result,indent=2)+'\n','checkpoints.csv':stream.getvalue()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
    for name,data in artifacts().items():
        if args.write:(HERE/name).write_text(data)
        else:assert (HERE/name).read_text()==data,name
    print('E056: one completed replay;7900frames;633snapshots;402controlpairs;original-life gates verified.')
