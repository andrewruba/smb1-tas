#!/usr/bin/env python3
"""Rebuild/check compact E029 evidence from immutable local trial outputs."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT/'local/experiments/E029'
FAMILIES = [('ground','plan.json',7), ('air','plan.json',5),
            ('bowser-observe','plan.json',1), ('bowser-single','bowser-plan.json',68),
            ('bowser-hold','bowser-hold-plan.json',42), ('bowser-height','bowser-height-plan.json',57)]
REPLAYS = [('fceux-facing0-001','ground','b'), ('fceux-facing1-001','ground','rb'),
           ('fceux-facing3-001','ground','lrb'), ('fceux-bowser-001','bowser-hold','hold-66977')]
SELECTED = [('ground','b','facing0-left'), ('ground','rb','ordinary-right'),
            ('ground','lrb','facing3-left'), ('bowser-hold','hold-66977','bowser-single-hit')]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def traces(path):
    out = collections.defaultdict(dict)
    for row in csv.DictReader(path.open()):
        out[row.get('id','replay')][int(row['frame'])] = bytes.fromhex(row['ram_hex'])
    return dict(out)

def signed(n):
    return n if n < 128 else n-256

def player(b):
    return dict(x=b[0x6d]*256+b[0x86]+b[0x400]/256, y=(b[0xb5]-1)*256+b[0xce],
                camera=b[0x71a]*256+b[0x71c], speed_raw=b[0x57], state=b[0x1d],
                facing=b[0x33], status=b[0x756], engine=b[0xe], hp=b[0x483])

def projectile(b,k):
    return dict(slot=k, state=b[0x24+k], x=b[0x74+k]*256+b[0x8d+k]+b[0x407+k]/256,
                y=(b[0xbc+k]-1)*256+b[0xd5+k], speed_raw=b[0x5e+k],
                speed_pixels=signed(b[0x5e+k])/16)

def summarize(rows, branch):
    previous = branch
    births, transitions, damage = [], [], []
    active_steps = collections.defaultdict(set)
    for f,b in rows.items():
        for k in (0,1):
            if previous[0x24+k] == b[0x24+k] == 1:
                active_steps[k].add(projectile(b,k)['x']-projectile(previous,k)['x'])
            if previous[0x24+k] == 0 and b[0x24+k] == 1:
                births.append(dict(frame=f, facing=b[0x33], **projectile(b,k)))
            if previous[0x24+k] != b[0x24+k]:
                transitions.append(dict(frame=f, slot=k, before=previous[0x24+k], after=b[0x24+k]))
        if 0 < previous[0x483] <= 5 and b[0x483] < previous[0x483]:
            damage.append(dict(frame=f, before=previous[0x483], after=b[0x483],
                               amount=previous[0x483]-b[0x483]))
        previous=b
    return dict(births=births, transitions=transitions, damage=damage,
                active_x_steps={str(k):sorted(v) for k,v in active_steps.items()},
                final=player(previous))

def build():
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    cache, screens, provenance, seen = {}, [], [], set()
    for family,plan_name,count in FAMILIES:
        plan=json.loads((HERE/plan_name).read_text())[family]
        config_path=HERE/(family+'.json'); config=json.loads(config_path.read_text())
        run_dir=LOCAL/(family+'-001'); manifest=json.loads((run_dir/'run.json').read_text())
        assert manifest['status']=='complete' and manifest['explicit_entries']==count
        assert (run_dir/'complete.txt').read_text()=='ok\n'
        assert sha(config_path)==plan['config_sha256']==manifest['hashes']['config']
        assert sha(ROOT/plan['parent'])==plan['parent_sha256']==manifest['hashes']['movie']
        assert sha(HERE/'run.lua')==manifest['hashes']['worker']
        assert sha(run_dir/'trace.csv')==manifest['outputs']['trace.csv']
        _,lines,indices,inputs=h.read_movie(ROOT/plan['parent']);h.validate_config(config,inputs)
        data=traces(run_dir/'trace.csv'); cache[family]=data
        branch=next(iter(data['branch'].values()))
        assert set(data)=={'branch','baseline'}|{t['id'] for t in config['trials']}
        expected=set(range(config['branch_frame']+1,config['end_frame']+1))
        assert all(set(rows)==expected for n,rows in data.items() if n!='branch')
        assert data['inherited-noop']==data['baseline']
        assert len(config['trials'])==count
        for t in config['trials']:
            digest=hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest()
            assert digest==plan['candidates'][t['id']]==sha(run_dir/'candidates'/(t['id']+'.fm2'))
            screens.append(dict(family=family,id=t['id'],sha256=digest,
                                unchanged=not t['edits'],previously_counted_movie=digest in seen,
                                **summarize(data[t['id']],branch)))
            seen.add(digest)
        provenance.append(dict(family=family,entries=count,automatic_controls=2,
                               manifest_sha256=sha(run_dir/'run.json'),manifest=manifest))
    checks=[]
    for folder,family,name in REPLAYS:
        directory=LOCAL/folder
        v=json.loads((directory/'validation.json').read_text());assert v['status']=='complete'
        assert v['original_start'] and v['new_input_trials']==0
        assert v['hashes']['movie']==sha(LOCAL/(family+'-001')/'candidates'/(name+'.fm2'))
        actual=traces(directory/'trace.csv')['replay']
        expected={**cache[family]['branch'],**cache[family][name]}
        assert list(actual)==list(range(v['first'],v['last']+1))
        assert all(b==expected[f] for f,b in actual.items())
        assert all(sha(directory/k)==digest for k,digest in v['outputs'].items())
        hooks=[]
        for r in csv.DictReader((directory/'hooks.csv').open()):
            if r['site'] not in ('speed_table','speed_stored','enemy_hit','bowser_hp_before','bowser_hp_after'):continue
            b=bytes.fromhex(r['ram_hex'])
            hooks.append(dict(frame=int(r['frame']),site=r['site'],
                              registers={key:int(r['cpu_'+key]) for key in ('a','x','y','p')},
                              facing=b[0x33],fireball_speed_raw=list(b[0x5e:0x60]),
                              fireball_state=list(b[0x24:0x26]),hp=b[0x483]))
        checks.append(dict(directory=str(directory.relative_to(ROOT)),family=family,id=name,
                           matched_frames=len(actual),matched_bytes_per_frame=2048,
                           validation=v,decisive_hooks=hooks))
    assert len(screens)==180
    products={}
    for family,name,label in SELECTED:
        products['candidates/'+label+'.fm2']=(LOCAL/(family+'-001')/'candidates'/(name+'.fm2')).read_bytes()
    evidence=dict(explicit_entries=180,initial_entries=123,conditional_entries=57,
                  unique_full_movies=len(seen),automatic_controls=12,
                  original_start_replays=len(checks),matched_full_ram_frames=sum(c['matched_frames'] for c in checks),
                  claims='Mechanism evidence only. No measured R000 run-time gain or record promotion.',
                  screening=screens,provenance=provenance,replays=checks)
    products['evidence/catalog.json']=(json.dumps(evidence,indent=2)+'\n').encode()
    return products,evidence

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    products,evidence=build()
    for name,data in products.items():
        path=HERE/name
        if a.write:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    print(json.dumps({k:evidence[k] for k in ('explicit_entries','unique_full_movies','original_start_replays','matched_full_ram_frames')}))

if __name__=='__main__':main()
