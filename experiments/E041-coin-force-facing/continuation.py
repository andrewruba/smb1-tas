#!/usr/bin/env python3
"""Define/check the exact 195-entry E041 continuation; no emulator execution."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT='experiments/E041-coin-force-facing/candidates/combined.fm2'
PARENT_SHA='65d4a9e259318b8ccb53454e5b4f0403e4675a89e1c0b7b1e156c26c2b5c0d49'
HARNESS_SHA='75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj,indent=2)+'\n').encode()


def compress(masks):
    result=[]
    for frame,buttons in sorted(masks.items()):
        if result and result[-1]['buttons']==buttons and result[-1]['frame']+result[-1]['length']==frame:
            result[-1]['length']+=1
        else:
            result.append(dict(frame=frame,length=1,buttons=buttons))
    return result


def build():
    assert sha((ROOT/PARENT).read_bytes())==PARENT_SHA
    assert sha((ROOT/'scripts/try_inputs.py').read_bytes())==HARNESS_SHA
    spec=importlib.util.spec_from_file_location('e041_continuation_harness',ROOT/'scripts/try_inputs.py')
    harness=importlib.util.module_from_spec(spec);spec.loader.exec_module(harness)
    raw,lines,indices,inputs=harness.read_movie(ROOT/PARENT)
    trials=[dict(id='inherited-control',edits=[])]
    for left in (6791,6792):
        trials.append(dict(id=f'only-l{left}',edits=[dict(frame=left,length=1,buttons='.L......')]))
    parameters=[]
    for left,start,hold,period,release,style,jump in itertools.product(
            (6791,6792),(6796,6797),(1,2),(4,5),(6803,6804,6807),('rb','lr-rb'),('a','la')):
        masks={frame:'........' for frame in range(6791,6844)}
        masks[left]='.L......'
        for pulse in range(start,release,period):
            for frame in range(pulse,min(pulse+hold,release)):
                masks[frame]='.......A'
        if jump=='la':
            masks[start]='.L.....A'
        for frame in range(release,6844):
            masks[frame]='R.....B.'
        if style=='lr-rb':
            masks[release]='RL......'
        name=f'l{left}-j{start}-h{hold}-p{period}-r{release}-{style}-{jump}'
        trials.append(dict(id=name,edits=compress(masks)))
        parameters.append(dict(trial_id=name,left=left,first_a=start,a_hold=hold,a_period=period,
                               release=release,release_style=style,first_jump=jump))
    config=dict(branch_frame=6790,end_frame=6843,trials=trials)
    harness.validate_config(config,inputs)
    assert len(trials)==195
    movies=[]
    for trial in trials:
        output=harness.edited_movie(lines,indices,trial)
        out=output.splitlines(keepends=True)
        changed={}
        for edit in trial['edits']:
            for frame in range(edit['frame'],edit['frame']+edit['length']):
                assert frame not in changed and 6790<frame<=6843
                changed[frame]=edit['buttons']
        allowed={indices[f-1] for f in changed}
        assert len(lines)==len(out)
        for i,(before,after) in enumerate(zip(lines,out)):
            if i not in allowed:
                assert before==after,(trial['id'],i)
            else:
                a,b=before.split(b'|'),after.split(b'|')
                assert a[:2]==b[:2] and a[3:]==b[3:]
        for frame,mask in changed.items():
            assert out[indices[frame-1]].split(b'|')[2]==mask.encode()
        movies.append(dict(trial_id=trial['id'],sha256=sha(output)))
    assert movies[0]['sha256']==PARENT_SHA
    groups={}
    for movie in movies:
        groups.setdefault(movie['sha256'],[]).append(movie['trial_id'])
    manifest=dict(schema_version=1,id='E041',stage='continuation',status='defined_not_run',
        parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=6790,end_frame=6843,
        explicit_entries=195,changed_entries=194,unique_explicit_histories=len(groups),
        duplicate_groups=[dict(sha256=k,trial_ids=v) for k,v in groups.items() if len(v)>1],
        automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,
        generator_sha256=sha(Path(__file__).read_bytes()),harness_sha256=HARNESS_SHA,
        config_sha256=sha(encode(config)),parameters=parameters,movies=movies,
        policy='Exact controller-one replacements only. Three controls preserve inherited suffix; grid neutralizes6791–6843 then adds declared Left/pulses/release. All original-start inputs through6790 and all bytes after6843, commands, controller2 and headers remain unchanged. Opposite directions stay intact.')
    return {'continuation-config.json':encode(config),'continuation-inputs.json':encode(manifest)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    files=build()
    if args.write:
        assert all(not (HERE/name).exists() for name in files)
        for name,raw in files.items():
            with (HERE/name).open('xb') as out:out.write(raw)
    else:
        for name,raw in files.items():assert (HERE/name).read_bytes()==raw,name
    manifest=json.loads(files['continuation-inputs.json'])
    print(f"E041 continuation:195 entries,{manifest['unique_explicit_histories']} unique histories checked; no emulator ran.")


if __name__=='__main__':main()
