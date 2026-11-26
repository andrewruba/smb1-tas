#!/usr/bin/env python3
"""Build compact evidence from the completed four-entry pilot; never run inputs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import generate
import predict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'local/experiments/E044/pilot-001'
OBS = ROOT/'local/experiments/E044/observed-001'


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2)+'\n').encode()
def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def build():
    # The outcome README replaces its pretrial presentation. Validate the exact
    # archived README against the unchanged definition; all runtime files remain
    # at their original paths and hashes.
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name, digest in pins.items():
        path = ROOT/name
        if path == HERE/'README.md':
            path = HERE/'evidence/initial/README.md'
        assert sha(path.read_bytes()) == digest, name
    for name, data in generate.build().items():
        assert (HERE/name).read_bytes() == data, name
    assert predict.check() == json.loads((HERE/'source-evidence.json').read_text())['vertical_arithmetic']
    run = json.loads((RUN/'run.json').read_text())
    observation = json.loads((OBS/'observation.json').read_text())
    assert run['status'] == observation['status'] == 'complete'
    assert run['source']['commit'].startswith('4095620') and run['source']['dirty'] is False
    assert observation['source_run_sha256'] == sha((RUN/'run.json').read_bytes())
    assert observation['job_sha256'] == sha((RUN/'job.lua').read_bytes())
    for name,digest in observation['outputs_sha256'].items():
        assert sha((OBS/name).read_bytes()) == digest, name
    assert observation['full_snapshots'] == 1920 and observation['full_noop_ram_pairs'] == 384
    assert sum(observation['historical_field_pairs'].values()) == 55440
    expected = json.loads((HERE/'inputs.json').read_text())
    for item in expected['movies']:
        name = item['trial_id']+'.fm2'
        assert sha((RUN/'candidates'/name).read_bytes()) == run['candidate_sha256'][name] == item['sha256']
    observed = rows(OBS/'checkpoints.csv')
    by = {}
    for r in observed:
        by.setdefault(r['trial_id'],{})[int(r['frame'])] = {k:int(v) for k,v in r.items() if k!='trial_id'}
    snapshots = {(r['trial_id'],int(r['frame'])): bytes.fromhex(r['ram_hex']) for r in rows(OBS/'geometry-ram.csv')}
    result_rows = rows(RUN/'results.csv')
    targets = {r['trial_id']: int(r['target_frame']) if r['target_frame'] else None for r in result_rows}
    assert targets == dict(baseline=16354,noop=16354,**{'hold-5':None,'hold-6':None,'hold-7':None})
    names = ['baseline','hold-5','hold-6','hold-7']
    events, summaries = [],[]
    def compact(name,r):
        return dict(trial_id=name,frame=r['frame'],x=r['xpage']*256+r['x']+r['xsub']/256,
                    y=r['y'],state=r['state'],speed=r['speed'],cache=r['abs_speed'],force=r['force'],
                    facing=r['facing'],moving=r['moving'],camera=r['camera_page']*256+r['camera_x'],
                    y_speed=r['yspeed'],y_fraction=r['player_y_fraction'],y_dummy=r['player_y_dummy'],
                    gravity=r['vertical_force'],gravity_down=r['vertical_force_down'],
                    jump_origin_y=r['jump_origin_y'],previous_ab=r['previous_ab'],
                    collision=r['collision'],side_timer=r['side_timer'],engine=r['engine'],
                    ram_sha256=sha(snapshots[name,r['frame']]))
    for name in names:
        states=by[name]; demotions=[]; lands=[]; first_collision=None; death=None
        for frame in range(16038,16421):
            a,b=states[frame-1],states[frame]
            for slot in (0,1):
                s=str(slot)
                if a['enemy_flag'+s]==b['enemy_flag'+s]==1 and a['enemy_id'+s]==14 and b['enemy_id'+s]==0:
                    assert b['enemy_collision'+s]&1 and b['yspeed']==252
                    event=compact(name,b)
                    event.update(event='live_paratroopa_demotion',slot=slot,
                                 enemy_x=b['enemy_page'+s]*256+b['enemy_x'+s],enemy_y=b['enemy_y'+s],
                                 enemy_collision_before=a['enemy_collision'+s],enemy_collision_after=b['enemy_collision'+s])
                    demotions.append([slot,frame]);events.append(event)
            if a['state']!=0 and b['state']==0 and b['engine']==8:
                lands.append(frame)
                if frame<=16174:events.append(dict(event='ground',**compact(name,b)))
            if first_collision is None and b['side_timer'] and a['side_timer']==0:
                first_collision=frame;events.append(dict(event='first_side_timer',**compact(name,b)))
            if death is None and b['engine']==11 and a['engine']!=11:
                death=frame;events.append(dict(event='death_engine',**compact(name,b)))
        first_x_difference=next((f for f in range(16037,16421) if any(states[f][k]!=by['baseline'][f][k] for k in ('xpage','x','xsub'))),None)
        summaries.append(dict(trial_id=name,target_frame=targets[name],demotions=demotions,grounds=lands,
                              first_x_difference=first_x_difference,first_side_timer=first_collision,death_frame=death))
    assert [s['demotions'] for s in summaries] == [[[1,16083]],[[0,16069]],[[0,16069],[1,16083]],[[0,16069],[1,16083]]]
    seed=compact('hold-5',by['hold-5'][16086])
    assert (seed['x'],seed['y'],seed['speed'],seed['cache'],seed['force'],seed['camera']) == (2228.5625,176,40,40,88,2116)
    assert summaries[1]['first_x_difference']==16087
    source_files=[RUN/'run.json',RUN/'results.csv',RUN/'observations.csv',RUN/'job.lua',OBS/'observation.json',
                  OBS/'geometry-ram.csv',OBS/'checkpoints.csv',OBS/'summary.csv',OBS/'terminal.csv',HERE/'definition.json']
    report=dict(id='E044',phase='pilot',status='complete_native_observation_no_timing_gain',
                provenance={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source_files},
                catalog_sha256=sha((HERE/'evidence/initial/catalog.py').read_bytes()),definition_commit=run['source']['commit'],clean_at_launch=True,
                explicit_entries=4,changed_histories=3,new_observer_histories=0,
                exported_snapshots=1920,watch_fields=175,watched_field_pairs=336000,historical_field_pairs=55440,
                controls='Exact full-state restore/frame counter, full noop and baseline repeat, terminal and target agreement.',
                summaries=summaries,events=events,retained_seed=seed,
                conclusion='All three changed holds create an earlier slot0 stomp. Hold5 retains full-speed ground with no X/camera loss at16086. Holds6/7 chain the baseline slot1 stomp but hit the next pipe with falling gravity. None reaches the correct room by16420 under the inherited suffix.',
                limit='Four histories only. The retained state is native observed, not independently FCEUX verified; no repair or faster finish has been tested.',
                next_gate='Any repair must first release held A and preserve the actual approach/ground state; a separate finite definition is required.')
    selected_frames=sorted({16037,16041,16043,16067,16068,16069,16070,16077,16082,16083,16085,16086,16087,
                            16098,16099,16100,16102,16114,16115,16131,16133,16163,16168,16171,16174,16183,16184,16354,16420})
    fields=['trial_id','frame','xpage','x','xsub','y','yhigh','state','engine','speed','force','abs_speed','facing','moving',
            'camera_page','camera_x','collision','side_timer','yspeed','player_y_fraction','player_y_dummy',
            'vertical_force','vertical_force_down','jump_origin_y','jump_origin_page','diff_to_halt_jump',
            'previous_ab','saved_pad','interval','stomp_timer','stomp_chain']
    fields += [f'enemy_{label}{slot}' for slot in (0,1) for label in ('flag','id','state','page','x','xsub','y','y_high','yspeed','speed','dir','collision')]
    fields += ['ram_sha256']
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writeheader()
    for name in names:
        for f in selected_frames:
            row={k:by[name][f][k] for k in fields if k not in ('trial_id','ram_sha256')}
            row.update(trial_id=name,ram_sha256=sha(snapshots[name,f]));writer.writerow(row)
    result_stream=io.StringIO(newline='');writer=csv.writer(result_stream,lineterminator='\n')
    writer.writerow(['trial_id','added_A_frames','new_slot0_stomp','slot1_stomp','first_ground_after_new_stomp','target_frame','timing_gain_verified'])
    writer.writerow(['noop',0,'',16083,'',16354,False])
    for summary,extension in zip(summaries[1:],(1,2,3)):
        writer.writerow([summary['trial_id'],extension,16069,16083 if extension>1 else '',summary['grounds'][0],'',False])
    selected_movie=(RUN/'candidates/hold-5.fm2').read_bytes()
    selection=dict(parent=generate.PARENT,trial_id='hold-5',path='candidates/hold-5.fm2',sha256=sha(selected_movie),
                   retained_frame=16086,status='unverified_full_movie_with_useful_native_setup',
                   reason='Full original-start movie, unchanged after its one extra A frame. Retains an actual full-speed ground state; inherited suffix does not reach the target by16420.')
    return {'evidence/pilot.json':encode(report),'evidence/selected-states.csv':stream.getvalue().encode(),
            'evidence/selected-movie.json':encode(selection),'results.csv':result_stream.getvalue().encode(),
            'candidates/hold-5.fm2':selected_movie}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
    for name,data in build().items():
        path=HERE/name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            if path.exists():assert path.read_bytes()==data,name
            else:path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    print('E044 pilot evidence matches the exact four histories; no new gameplay.')
