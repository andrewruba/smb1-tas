#!/usr/bin/env python3
"""Audit E017 startup configs, controls and compact physics evidence."""
import csv,hashlib,importlib.util,json
from collections import Counter
from pathlib import Path
from generate import ROOT,generate
HERE=Path(__file__).resolve().parent
LOCAL=ROOT/'local/experiments/E017'
EXPECTED={'driver':'75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d','worker':'0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
FIELDS={'state':0x1d,'y':0xce,'y_speed':0x9f,'facing':0x33,'moving':0x45,'force':0x705,'speed':0x57,'absolute_speed':0x700,'friction_high':0x701,'friction_low':0x702,'running_speed':0x703,'running_timer':0x783,'max_right':0x456,'effective_lr':0x0c,'saved_pad':0x6fc}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open()as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
    screens=[];runs=[];hashes=set();classes={};family_stats={};probes={};states=[]
    spec=importlib.util.spec_from_file_location('continued',HERE/'continue.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    batches=[(f'startup-{family}-{part:03d}',generate(part,family))for family in ['down','jump']for part in range(5)]+[('startup-continuation-001',module.generate())]
    for name,config in batches:
        p=LOCAL/name;m=json.loads((p/'run.json').read_text());assert m['status']=='complete' and m['config']==config
        results=read(p/'results.csv');obs={r['trial_id']:r for r in read(p/'observations.csv')};assert len(results)==len(config['trials'])+1
        assert results[0]['trial_id']=='baseline';noop=next(r for r in results if r['trial_id']=='noop');assert noop['ram_sha256']==results[0]['ram_sha256'] and noop['target_frame']==results[0]['target_frame']
        for k,h in EXPECTED.items():assert m['hashes_sha256'][k]==h
        assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
        hashes.update(m['candidate_sha256'].values())
        for r,t in zip(results[1:],config['trials']):
            assert r['trial_id']==t['id'];mem=bytes.fromhex(obs[r['trial_id']]['ram_hex']);assert hashlib.sha256(mem).hexdigest()==r['ram_sha256']
            x=int(r['x_page'])*256+int(r['x_pixel'])+int(r['x_subpixel'])/256
            record=dict(batch=name,trial_id=r['trial_id'],horizon=config['end_frame'],x=x,target_frame=r['target_frame'],ram_sha256=r['ram_sha256'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],**{k:mem[a]for k,a in FIELDS.items()});screens.append(record)
            if config['end_frame']==17626:
                assert x<=4202.5625
                if x==4202.5625:assert r['ram_sha256']==results[0]['ram_sha256']
                if r['trial_id']!='noop':classes.setdefault(r['ram_sha256'],record)
        runs.append(dict(name=name,entries=len(config['trials']),branch=config['branch_frame'],horizon=config['end_frame'],source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(p/'run.json'),results_sha256=sha(p/'results.csv'),observations_sha256=sha(p/'observations.csv'),config_reproduction='exact',controls='passed'))
    for family in ['down','jump']:
        rows=[r for r in screens if r['batch'].startswith('startup-'+family)]
        family_stats[family]=dict(entries=len(rows),noncontrol_ties=sum(r['trial_id']!='noop'and r['x']==4202.5625 for r in rows),distinct_ram=len({r['ram_sha256']for r in rows}),best_x=max(r['x']for r in rows))
    continuations=[r for r in screens if r['horizon']==17950]
    assert Counter(r['target_frame']for r in continuations)=={'17867':2,'':135}
    for name in ['baseline','landing-right','down-filter','fresh-jump']:
        p=LOCAL/('startup-probe-'+name+'-001');m=json.loads((p/'probe.json').read_text());assert m['status']=='complete'and sha(p/'trace.csv')==m['trace_sha256'];probes[name]=m
        for r in read(p/'trace.csv'):
            if int(r['frame'])in {17589,17590,17591,17610,17611,17612,17613,17614,17615,17620,17621,17622,17626,17630}:
                fields=['frame','state','x_page','x','x_sub','x_speed','x_force','x_absolute','friction_high','friction_low','running_speed','running_timer','y','y_speed','facing','moving','camera_page','camera_x','side_timer','scroll']
                states.append(dict(probe=name,**{k:r[k]for k in fields}))
    assert len(screens)==8339 and len(classes)==136
    assert sha(ROOT/'scripts/try_inputs.py')==EXPECTED['driver'] and sha(ROOT/'scripts/try_inputs.lua')==EXPECTED['worker']
    summary=dict(explicit_entries=len(screens),distinct_movie_hashes=len(hashes),harness_runs=len(runs),screen_entries=8202,continuation_entries=137,distinct_screen_ram=136,families=family_stats,continuation_targets=dict(Counter(r['target_frame']or'not_reached'for r in continuations)),runs=runs,probes=probes,candidates_sha256={p.name:sha(p)for p in sorted((HERE/'candidates').glob('*.fm2'))},scripts_sha256={p.name:sha(p)for p in HERE.glob('*.py')},note='No local X lead at17626. Every tied screen state has the exact R000 RAM hash. One representative of every136 observed RAM class is continued through17950; only R000-identical/no-op entries hit17867. RAM grouping is not a proof of full emulator equality. Original-start native diagnostics; shared harness unchanged; no record or new independently verified full-run movie claimed.')
    write(HERE/'screening.csv',screens);write(HERE/'end-states.csv',list(classes.values()));write(HERE/'selected-checkpoints.csv',states)
    (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k]for k in ['explicit_entries','distinct_movie_hashes','harness_runs','distinct_screen_ram']}))
if __name__=='__main__':main()
