#!/usr/bin/env python3
"""Define twelve direct-landing recovery histories; never run gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENTS={
    'k5-h12':(6790,'k5-j6773-d3-h12','256726b3b7d5abdb8348fc3a794d6e061b2c2f096514d78210649c603f647bd0'),
    'k5-h13':(6791,'k5-j6773-d3-h13','c9daec52616e4aa28b65ce5d99cb04bccea276c3f73173afcc983725128afd85'),
    'k6-h12':(6790,'k6-j6773-d3-h12','ead9b1a03e103543d3534cda1fa529630d53476b50cfa8d267f196feb79b1c1f'),
    'k6-h13':(6791,'k6-j6773-d3-h13','5cd1cbfc574957479e851dbbefa451cea4d0ddfca0ae83db6d2e4eee3116e344'),
}
HARNESS_SHA='75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
TARGET={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def compress(masks):
    result=[]
    for frame,buttons in sorted(masks.items()):
        if result and result[-1]['buttons']==buttons and result[-1]['frame']+result[-1]['length']==frame:result[-1]['length']+=1
        else:result.append(dict(frame=frame,length=1,buttons=buttons))
    return result


def build():
    assert sha((ROOT/'scripts/try_inputs.py').read_bytes())==HARNESS_SHA
    spec=importlib.util.spec_from_file_location('e042_direct_recovery_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    files={};parents=[];configs=[];movies=[]
    for family,(branch,prior_id,digest) in PARENTS.items():
        path=f'experiments/E042-top-clip-force-phase/height2/candidates/{prior_id}.fm2'
        assert sha((ROOT/path).read_bytes())==digest
        raw,lines,indices,inputs=h.read_movie(ROOT/path)
        assert len(inputs)==17868 and not any(r[0] for r in inputs[branch-2:8000])
        masks={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(branch+1,6844)}
        assert all(mask[6]=='B' for mask in masks.values())
        assert not inputs[branch-1][1]&h.button_mask('.......A')
        trials=[dict(id='noop',edits=[])]
        for name in ('rb','rba1'):
            changes={}
            for f,old in masks.items():
                new=list(old);new[0]='R';new[1]='.';new[7]='A' if name=='rba1' and f==branch+1 else '.'
                new=''.join(new)
                if new!=old:changes[f]=new
            trials.append(dict(id=name,edits=compress(changes)))
        config=dict(branch_frame=branch,end_frame=8000,target=TARGET,trials=trials)
        h.validate_config(config,inputs);cp=f'configs/{family}.json';files[cp]=encode(config)
        parents.append(dict(id=family,path=path,sha256=digest,branch_frame=branch,first_ground=branch,source_trial=prior_id))
        configs.append(dict(family=family,path=cp,sha256=sha(files[cp]),parent=path,explicit_entries=3))
        for trial in trials:
            output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True)
            allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
            assert len(after)==len(lines)
            for i,(old,new) in enumerate(zip(lines,after)):
                if i not in allowed:assert old==new
                else:
                    a,b=old.split(b'|'),new.split(b'|');assert a[:2]==b[:2] and a[3:]==b[3:]
                    assert all(a[2][j]==b[2][j] for j in range(8) if j not in (0,1,7))
            if trial['id']=='noop':assert output==raw
            else:
                for f in masks:
                    pad=after[indices[f-1]].split(b'|')[2].decode()
                    assert pad[:2]=='R.' and pad[6]=='B'
                    assert pad[7]==('A' if trial['id']=='rba1' and f==branch+1 else '.')
                assert output!=raw
            changed=[f for f in masks if lines[indices[f-1]]!=after[indices[f-1]]]
            movies.append(dict(family=family,trial_id=trial['id'],sha256=sha(output),changed_frames=changed))
    assert len(movies)==len({r['sha256'] for r in movies})==12
    files['inputs.json']=encode(dict(schema_version=1,id='E042',arm='direct-recovery',status='defined_not_run',
        parents=parents,configs=configs,movies=movies,explicit_entries=12,unique_histories=12,
        changed_entries=8,explicit_controls=4,automatic_harness_controls=8,automatic_observer_controls=8,
        branches=[6790,6791],end_frame=8000,mutation_end=6843,target=TARGET,
        harness_sha256=HARNESS_SHA,generator_sha256=sha(Path(__file__).read_bytes()),
        policy='Each full parent branches after its first direct grounded state. Inherited noop; immediate RB; immediate RB plus freshA on first recovery frame. Only L/R/A on branch+1 through6843 may change. B remains present and U/all other bits, every other row, full suffix, commands, headers and controller2 remain identical to that separate parent.'))
    return files


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    files=build()
    if a.write:
        assert all(not (HERE/n).exists() for n in files)
        for n,raw in files.items():
            q=HERE/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
    else:
        for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
    print('E042 direct recovery:12 unique histories,4 original parents and exact L/R/A-only edits checked; no gameplay.')
