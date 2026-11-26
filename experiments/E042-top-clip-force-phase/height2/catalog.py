#!/usr/bin/env python3
"""Check saved delayed-brake launch evidence; never execute gameplay."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(path):return list(csv.DictReader(path.open()))
def encode(v):return (json.dumps(v,indent=2)+'\n').encode()
def csv_bytes(rs):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256


def build():
    run=ROOT/'local/experiments/E042/height2-001';observed=ROOT/'local/experiments/E042/height2-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((observed/'observation.json').read_text())
    assert m['status']==o['status']=='complete'
    commit=m['source']['commit'];assert commit.startswith('0637cf4') and not m['source']['dirty']
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:
            raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert sha(raw)==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha((observed/name).read_bytes())==digest,name
    assert o['source_run_sha256']==sha((run/'run.json').read_bytes())
    config=json.loads((HERE/'config.json').read_text());manifest=json.loads((HERE/'inputs.json').read_text())
    assert config==m['config'] and sha((HERE/'config.json').read_bytes())==m['hashes_sha256']['config']
    spec=importlib.util.spec_from_file_location('e042_height2_catalog_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/manifest['parent']['path'])
    assert sha(raw)==manifest['parent']['sha256']==m['hashes_sha256']['movie']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    for trial,expected in zip(config['trials'],manifest['movies']):
        output=h.edited_movie(lines,indices,trial);name=trial['id']+'.fm2'
        assert sha(output)==expected['sha256']==m['candidate_sha256'][name]
        assert (run/'candidates'/name).read_bytes()==output
    trace=rows(observed/'checkpoints.csv');indexed={(r['trial_id'],r['frame']):r for r in trace}
    assert len(indexed)==len(trace)==9*85
    for r in rows(HERE/'evidence/controls.csv'):assert r==indexed[r['trial_id'],r['frame']]
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
    replay={r['trial_id']:r['ram_hex'] for r in rows(observed/'terminal.csv')}
    assert original==replay and len(original)==9
    screening=[]
    for trial in config['trials']:
        name=trial['id'];end=indexed[name,'6843'];cam=int(end['camera_page'])*256+int(end['camera_x'])
        changed='-d3-' in name
        early=indexed[name,'6780'];gate=indexed[name,'6786'];clear=indexed[name,'6787']
        if changed:
            assert x(early)==456 and early['y']=='140' and early['yspeed']=='252'
            assert x(gate)<467 and int(gate['y'])>=120 and int(clear['y'])<=119
            assert all(r['collision']=='255' for r in (early,gate,clear))
        contact=next((r for r in trace if r['trial_id']==name and int(r['frame'])>=6774 and r['side_timer']=='16'),None)
        ground=next(r for r in trace if r['trial_id']==name and int(r['frame'])>=6774 and r['state']=='0')
        if changed and not name.endswith('h11'):
            assert (int(ground['frame']),int(ground['y']))==(6790 if name.endswith('h12') else 6791,112)
            assert int(ground['speed'])>=32 and contact is None
        screening.append(dict(trial_id=name,changed_launch=changed,clearance_gates_passed=changed,
            x6780=x(early),y6780=int(early['y']),vertical_speed6780=int(early['yspeed'])-256 if int(early['yspeed'])>127 else int(early['yspeed']),
            x6786=x(gate),y6786=int(gate['y']),x6787=x(clear),y6787=int(clear['y']),
            first_side_reset=int(contact['frame']) if contact else '',first_side_y=int(contact['y']) if contact else '',
            first_ground=int(ground['frame']),first_ground_x=x(ground),first_ground_y=int(ground['y']),first_ground_speed=int(ground['speed']),
            x6843=x(end),camera6843=cam,separation6843=x(end)-cam,speed6843=int(end['speed']),y6843=int(end['y']),state6843=int(end['state']),
            delta_x_vs_e017=x(end)-558.9375,delta_separation_vs_e017=x(end)-cam-132.9375))
    selected=json.loads((HERE/'candidates/manifest.json').read_text())
    assert selected['parent']==manifest['parent'] and len(selected['movies'])==4
    for candidate in selected['movies']:
        name=candidate['trial_id'];raw=(ROOT/candidate['path']).read_bytes()
        assert sha(raw)==candidate['sha256']==next(r['sha256'] for r in manifest['movies'] if r['trial_id']==name)
        assert raw==(run/'candidates'/f'{name}.fm2').read_bytes() and sha(raw)!=manifest['parent']['sha256']
        assert '-d3-' in name and not name.endswith('h11')
    summary=dict(status='partial_gain',id='E042',arm='height2',source_commit=commit,source_dirty=False,
        explicit_entries=8,unique_histories=8,changed_launch_entries=6,harness_controls=2,observer_controls=2,
        branch_frame=6758,end_frame=6843,historical_control_samples=255,historical_control_fields=51,
        historical_control_values=13005,terminal_ram_pairs=9,terminal_ram_values=18432,
        outcomes=screening,selected_candidates=selected['movies'],
        interpretation='All six delayed-brake launches clear the overhead6780 and side6787 gates exactly as the conditional geometry prediction required. Holds12/13 make directY112 landings at6790/6791 with raw34 or32/33 and no side-reset through6843. The four positiveX6843 states have substantially less camera separation thanE017. Holds11 still reset6789 and lose. Native partial setup gains only; no next-section, full-route or FCEUX claim.',
        hypothesis_for_separate_arm='Direct top landings retain enough speed to replace inheritedLeft/neutral slowdown with running recovery. The smaller player-camera separation remains unresolved. Any running continuation or offset-contact repair must be separately defined and committed; no such trials are included.',
        source_files_sha256={str(q.relative_to(ROOT)):sha(q.read_bytes()) for q in [run/'run.json',observed/'observation.json',observed/'checkpoints.csv',observed/'terminal.csv',observed/'branch-ram.hex']})
    compact=[r for r in trace if '-control' not in r['trial_id'] and (6771<=int(r['frame'])<=6804 or int(r['frame']) in (6817,6818,6822,6823,6843))]
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 height2:8 histories,13005 historical values,9 full RAM pairs and4 selected changed movies checked; no gameplay.')
