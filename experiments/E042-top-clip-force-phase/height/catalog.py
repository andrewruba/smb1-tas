#!/usr/bin/env python3
"""Check saved height-arm evidence; never execute gameplay."""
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
    run=ROOT/'local/experiments/E042/height-001';observed=ROOT/'local/experiments/E042/height-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((observed/'observation.json').read_text())
    assert m['status']==o['status']=='complete'
    commit=m['source']['commit'];assert commit.startswith('2dd3b9d') and not m['source']['dirty']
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
    spec=importlib.util.spec_from_file_location('e042_height_catalog_harness',ROOT/'scripts/try_inputs.py')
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
        changed='-j6773-' in name
        early=indexed[name,'6780']
        if changed:assert early['y']=='140' and early['yspeed']=='0'
        contact=next(r for r in trace if r['trial_id']==name and int(r['frame'])>=6774 and r['side_timer']=='16')
        ground=next(r for r in trace if r['trial_id']==name and int(r['frame'])>=6774 and r['state']=='0')
        screening.append(dict(trial_id=name,changed_launch=changed,upward_interruption_frame=6780 if changed else '',
            interruption_x=x(early) if changed else '',first_side_reset=int(contact['frame']),first_side_y=int(contact['y']),
            first_ground=int(ground['frame']),first_ground_y=int(ground['y']),x6843=x(end),camera6843=cam,
            separation6843=x(end)-cam,speed6843=int(end['speed']),y6843=int(end['y']),state6843=int(end['state'])))
    for k in (5,6):
        assert len({replay[f'k{k}-j6773-h{hold}'] for hold in (11,12,13)})==1
    summary=dict(status='no_gain',id='E042',arm='height',source_commit=commit,source_dirty=False,
        explicit_entries=8,unique_histories=8,changed_launch_entries=6,harness_controls=2,observer_controls=2,
        branch_frame=6758,end_frame=6843,historical_control_samples=255,historical_control_fields=51,
        historical_control_values=13005,terminal_ram_pairs=9,terminal_ram_values=18432,
        outcomes=screening,interpretation='All six earlier launches have an upward interruption at6780/Y140 before the free-flight side-clearance prediction. They then collide at6787/Y153 and ground6793/Y176. Within each force phase all three holds end in identical full RAM. Native-only bounded negative; exact head-handler execution was not newly verified here.',
        hypothesis_for_separate_arm='The earlier head sample is nearX462 while the inherited launch reachesY140 with headX464. A separately defined delayed-braking arm may address that initial overhead alignment; it is not part of these eight trials.',
        source_files_sha256={str(q.relative_to(ROOT)):sha(q.read_bytes()) for q in [run/'run.json',observed/'observation.json',observed/'checkpoints.csv',observed/'terminal.csv',observed/'branch-ram.hex']})
    compact=[r for r in trace if r['trial_id'] in ('baseline','k5-j6773-h11','k6-j6773-h11') and (6771<=int(r['frame'])<=6799 or r['frame']=='6843')]
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 height:8 histories,13005 historical values and9 full RAM pairs checked; no gameplay.')
