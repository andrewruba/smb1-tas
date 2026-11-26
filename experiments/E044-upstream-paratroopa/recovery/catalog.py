#!/usr/bin/env python3
"""Rebuild compact recovery results from the completed local evidence; no gameplay."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import check_definition
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT/'local/experiments/E044/recovery-001'
OBS = ROOT/'local/experiments/E044/recovery-observed-001'
OLD = ROOT/'local/experiments/E044/observed-001'
SELECTED = [f'jump-16090-h{n}' for n in (6,8,10,12,16)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(raw): return hashlib.sha256(raw).hexdigest()
def rows(path):
    with path.open() as f: return list(csv.DictReader(f))
def encode(value): return (json.dumps(value,indent=2)+'\n').encode()


def csv_bytes(items,fields):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(items)
    return f.getvalue().encode()


def state(row):
    result={k:row[k] for k in ['frame','y','yhigh','yspeed','state','speed','abs_speed','force','facing','moving',
            'vertical_force','vertical_force_down','player_y_fraction','player_y_dummy','jump_origin_y',
            'saved_pad','previous_ab','side_timer','collision','engine','pointer','entrance','enemy_id0','enemy_id1']}
    result['x']=row['xpage']*256+row['x']+row['xsub']/256
    result['camera']=row['camera_page']*256+row['camera_x']
    return result


def build():
    pins=check_definition.check()
    run=json.loads((RUN/'run.json').read_text());obs=json.loads((OBS/'observation.json').read_text())
    assert run['status']==obs['status']=='complete'
    assert (RUN/'complete.txt').read_text()==(OBS/'complete.txt').read_text()=='ok\n'
    assert run['source']=={'commit':'f3e23408fa403e6a13ad3f98de6af4a80319056e','dirty':False}
    assert obs['source_run_sha256']==sha(RUN/'run.json')
    for name,expected in obs['outputs_sha256'].items(): assert sha(OBS/name)==expected,name
    assert obs['driver_sha256']==sha(HERE/'observe.py') and obs['worker_sha256']==sha(HERE/'observe.lua')
    expected_config=json.loads((HERE/'config.json').read_text())
    assert run['config']==expected_config
    for key,path in [('movie',ROOT/generate.PARENT),('config',HERE/'config.json'),
                     ('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua'),
                     ('runner',ROOT/'external/nesl/build/nesl')]:
        assert sha(path)==run['hashes_sha256'][key],key
    h=generate.harness();_,lines,indices,inputs=h.read_movie(ROOT/generate.PARENT)
    job=h.validate_config(expected_config,inputs);job.update(rom=run['rom'],out=str(RUN),inputs=inputs)
    assert (RUN/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(run['rom']))==run['hashes_sha256']['rom']==h.ROM_SHA256
    manifests={m['trial_id']:m for m in json.loads((HERE/'inputs.json').read_text())['movies']}
    for trial in expected_config['trials']:
        name=trial['id'];raw=h.edited_movie(lines,indices,trial)
        assert digest(raw)==manifests[name]['sha256']==run['candidate_sha256'][name+'.fm2']
        assert (RUN/'candidates'/f'{name}.fm2').read_bytes()==raw
        if name in SELECTED: assert (HERE/'candidates'/f'{name}.fm2').read_bytes()==raw
    ids=['baseline']+[t['id'] for t in expected_config['trials']]
    keys=[(name,f) for name in ids for f in range(16086,16421)]
    watched=rows(OBS/'checkpoints.csv');ramrows=rows(OBS/'geometry-ram.csv')
    assert [(r['trial_id'],int(r['frame'])) for r in watched]==keys
    assert [(r['trial_id'],int(r['frame'])) for r in ramrows]==keys
    ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in ramrows}
    assert all(len(b)==2048 for b in ram.values())
    watches=rows(OBS/'watches.csv');assert len(watches)==175
    data={}
    for row in watched:
        name=row.pop('trial_id');row={k:int(v) for k,v in row.items()}
        data.setdefault(name,{})[row['frame']]=row
        for w in watches: assert row[w['name']]==ram[name,row['frame']][int(w['address'])]
    for f in range(16086,16421): assert ram['baseline',f]==ram['noop',f]
    old_ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in rows(OLD/'geometry-ram.csv')}
    branch=bytes.fromhex((OBS/'branch-ram.hex').read_text().strip())
    assert branch==old_ram['hold-5',16085]
    for f in range(16086,16421): assert ram['baseline',f]==old_ram['hold-5',f]
    old_trace={}
    for row in rows(OLD/'checkpoints.csv'):
        name=row.pop('trial_id');row={k:int(v) for k,v in row.items()}
        if name in ['baseline','hold-5']: old_trace.setdefault(name,{})[row['frame']]=row
    for f in range(16085,16421):
        raw=branch if f==16085 else ram['baseline',f]
        for w in watches: assert raw[int(w['address'])]==old_trace['hold-5'][f][w['name']]
    original={r['trial_id']:r for r in rows(RUN/'observations.csv')}
    terminal={r['trial_id']:r for r in rows(OBS/'terminal.csv')}
    observed_summary={r['trial_id']:r for r in rows(OBS/'summary.csv')}
    assert list(original)==list(terminal)==list(observed_summary)==ids
    targets={}
    for name in ids:
        assert original[name]['ram_hex']==terminal[name]['ram_hex']==ram[name,16420].hex()
        found=next((f for f in range(16086,16421)
            if all(ram[name,f][int(a,16)]==v for a,v in generate.TARGET.items())),None)
        targets[name]=found
        assert original[name]['target_frame']==observed_summary[name]['target_frame']==('' if found is None else str(found))
    entries=[]
    for name in ids[1:]:
        rs=list(data[name].values())
        active=lambda r:r['engine']==8 and r['yhigh']==1
        ground=lambda r:active(r) and r['state']==0
        pipe=next((r for r in rs if ground(r) and r['y']==128 and 2260<=state(r)['x']<2301),None)
        gap=next((r for r in rs if ground(r) and r['y']==176 and state(r)['x']>=2340),None)
        entry=next((r for r in rs if r['engine']==3),None)
        death=next((r for r in rs if r['engine']==11),None)
        difference=next((r for r in rs if active(r) and state(r)['x']!=state(old_trace['baseline'][r['frame']])['x']),None)
        entries.append(dict(trial_id=name,movie_sha256=manifests[name]['sha256'],
            first_pipe_ground=None if pipe is None else state(pipe),
            first_postgap_ground=None if gap is None else state(gap),
            first_engine3=None if entry is None else state(entry),
            first_death_frame=None if death is None else death['frame'],
            first_active_x_difference_vs_r000=None if difference is None else dict(frame=difference['frame'],
                delta=state(difference)['x']-state(old_trace['baseline'][difference['frame']])['x']),
            correct_room_frame=targets[name],room_frames_saved=None if targets[name] is None else 16354-targets[name],
            terminal_ram_sha256=digest(ram[name,16420]),
            terminal_ram_equals_r000=ram[name,16420]==old_ram['baseline',16420],selected=name in SELECTED))
    assert sum(e['correct_room_frame']==16354 for e in entries)==5
    assert all(e['correct_room_frame'] is None or e['correct_room_frame']==16354 for e in entries)
    assert sum(e['first_pipe_ground'] is not None and e['first_pipe_ground']['speed']==40 for e in entries)==4
    assert sum(e['first_postgap_ground'] is not None and e['first_postgap_ground']['frame']==16131 for e in entries)==4
    event_frames=[16086,16089,16090,16099,16103,16107,16111,16114,16115,16131,16132,16133,16163,16168,16183,16184]
    paired=[]
    for name in ['R000']+SELECTED:
        for f in event_frames:
            row=old_trace['baseline'][f] if name=='R000' else data[name][f]
            s=state(row);s.update(trial_id=name,x_delta_vs_r000=s['x']-state(old_trace['baseline'][f])['x'])
            paired.append(s)
    source_paths=[RUN/'run.json',RUN/'job.lua',RUN/'results.csv',RUN/'observations.csv',RUN/'runner.log',
                  OBS/'observation.json',OBS/'checkpoints.csv',OBS/'geometry-ram.csv',OBS/'terminal.csv',
                  OBS/'summary.csv',OBS/'watches.csv',OBS/'runner.log',OLD/'checkpoints.csv',OLD/'geometry-ram.csv']
    report=dict(status='partial_gain',scope='New full-speed pipe landing and earlier post-gap support; correct-room tie only. No full-run gain or new FCEUX verification is claimed here.',
        explicit_entries=31,changed_histories=30,source_provenance=run['source'],definition_pins=len(pins),
        parent=generate.PARENT,parent_sha256=generate.PARENT_SHA,branch_frame=16085,end_frame=16420,
        reference_room_ready=16354,best_room_ready=16354,room_frames_saved=0,
        correct_room_ties=5,no_correct_room_by_horizon=26,full_speed_pipe_ground_histories=4,
        postgap_ground_16131_histories=4,postgap_ground_16132_histories=1,
        controls={k:obs[k] for k in ['historical_field_pairs','historical_full_ram_pairs','watched_field_pairs',
            'full_noop_ram_pairs','full_terminal_ram_pairs','full_snapshots','repeated_full_baseline','target_pairs']},
        selected_movies=[dict(path=str((HERE/'candidates'/f'{name}.fm2').relative_to(ROOT)),sha256=manifests[name]['sha256']) for name in SELECTED],
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in source_paths},entries=entries)
    return {'evidence/results.json':encode(report),'evidence/paired-states.csv':csv_bytes(paired,list(paired[0]))}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
    outputs=build()
    for name,raw in outputs.items():
        path=HERE/name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        else: assert path.read_bytes()==raw,name
    print('E044 recovery catalog: 31 histories, all observation controls and five retained movies verified; no gameplay.')
