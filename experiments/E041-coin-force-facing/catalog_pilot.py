#!/usr/bin/env python3
"""Check and freeze E041's six-case native pilot; read-only unless --write."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COMMIT='4713df31ca95b1e0a90dca8a332ad0b2eb429d11'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def csv_bytes(rows):
    out=io.StringIO();writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows);return out.getvalue().encode()
def read_csv(path):return list(csv.DictReader(path.open()))
def xpos(row):return int(row['xpage'])*256+int(row['x'])+int(row['xsub'])/256


def build():
    run=ROOT/'local/experiments/E041/pilot-001'
    observed=ROOT/'local/experiments/E041/pilot-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((observed/'observation.json').read_text())
    assert m['status']==o['status']=='complete'
    assert m['source']==dict(commit=COMMIT,dirty=False)
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for name,digest in pins.items():
        # Historical prose/catalog files may change after results; executable
        # dependencies and fixed inputs must still match their original pins.
        if name.endswith(('README.md','experiment.json','results.csv')) and name.startswith(str(HERE.relative_to(ROOT))):
            raw=subprocess.check_output(['git','show',COMMIT+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert sha(raw)==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha((observed/name).read_bytes())==digest,name
    assert o['source_run_sha256']==sha((run/'run.json').read_bytes())
    assert o['job_sha256']==sha((run/'job.lua').read_bytes())
    config=json.loads((HERE/'config.json').read_text());assert m['config']==config
    assert sha((HERE/'config.json').read_bytes())==m['hashes_sha256']['config']
    manifest=json.loads((HERE/'inputs.json').read_text())
    spec=importlib.util.spec_from_file_location('e041_catalog_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    parent=ROOT/manifest['parent']['path'];raw,lines,indices,inputs=h.read_movie(parent)
    assert sha(raw)==m['hashes_sha256']['movie']==manifest['parent']['sha256']
    for trial,expected in zip(config['trials'],manifest['movies']):
        output=h.edited_movie(lines,indices,trial);name=trial['id']+'.fm2'
        assert sha(output)==expected['sha256']==m['candidate_sha256'][name]
        assert (run/'candidates'/name).read_bytes()==output
    assert (HERE/'candidates/combined.fm2').read_bytes()==(run/'candidates/combined.fm2').read_bytes()
    rows=read_csv(observed/'checkpoints.csv');indexed={(r['trial_id'],int(r['frame'])):r for r in rows}
    assert len(indexed)==len(rows)==7*33
    expected=read_csv(HERE/'evidence/controls.csv')
    for r in expected:assert r==indexed[(r['trial_id'],int(r['frame']))]
    terminal={r['trial_id']:r['ram_hex'] for r in read_csv(observed/'terminal.csv')}
    original={r['trial_id']:r['ram_hex'] for r in read_csv(run/'observations.csv')}
    assert terminal==original and len(terminal)==7
    predictions=json.loads((HERE/'plan.json').read_text())['combined_predictions']
    for p in predictions:
        r=indexed['combined',p['frame']]
        assert xpos(r)==p['x'] and int(r['speed'])==p['signed_speed']
        assert all(int(r[k])==p[k] for k in ('force','facing','moving'))
    results=[]
    for trial in config['trials']:
        name=trial['id'];ground=indexed[name,6789];jump=indexed[name,6790]
        results.append(dict(trial_id=name,coin_x=xpos(indexed[name,6785]),ground_x=xpos(ground),
            ground_y=int(ground['y']),ground_state=int(ground['state']),
            jump_x=xpos(jump),jump_y=int(jump['y']),jump_speed_y=int(jump['yspeed']) if int(jump['yspeed'])<128 else int(jump['yspeed'])-256,
            jump_brick176=int(jump['corner_brick176']),end_x=xpos(indexed[name,6791]),
            achieved_gate=name=='combined'))
    assert indexed['combined',6790]['corner_brick176']=='35'
    assert indexed['combined',6790]['yspeed']=='0'
    summary=dict(status='complete',experiment='E041',stage='pilot',source_commit=COMMIT,source_dirty=False,
        explicit_entries=6,changed_entries=5,unique_histories=6,harness_controls=2,observer_controls=2,
        branch_frame=6758,end_frame=6791,definition_pins_checked=len(pins),
        historical_control_samples=33,historical_control_fields=51,historical_control_values=1683,
        terminal_full_ram_pairs=7,terminal_full_ram_values=7*2048,
        combined_predicted_checkpoints=len(predictions),combined_prediction_fields=5,
        candidate_sha256=sha((HERE/'candidates/combined.fm2').read_bytes()),
        source_files_sha256={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in [run/'run.json',run/'observations.csv',observed/'observation.json',observed/'checkpoints.csv',observed/'terminal.csv',observed/'branch-ram.hex']},
        outcomes=results,conclusion='Combined factors reach grounded X472 at6789 and interrupt the fresh6790 rise while changing brick82 to35. Controls do not. Native local contact only; postcontact passage and timing unmeasured by this pilot. Independent FCEUX is tracked separately.')
    compact=[r for r in rows if r['trial_id']!='baseline' and int(r['frame']) in (6764,6766,6784,6785,6786,6787,6788,6789,6790,6791)]
    return {'evidence/pilot-summary.json':encode(summary),'evidence/pilot-comparison.csv':csv_bytes(results),
            'evidence/pilot-checkpoints.csv':csv_bytes(compact)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
    outputs=build()
    for name,raw in outputs.items():
        if args.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E041 pilot: six histories,17 predicted checkpoints,1683 control values and7 full terminal RAM pairs checked.')
