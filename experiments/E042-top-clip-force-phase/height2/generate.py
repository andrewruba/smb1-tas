#!/usr/bin/env python3
"""Define/check the eight fixed delayed-brake launch histories; no gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2'
PARENT_SHA='d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d'
HARNESS_SHA='75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
PRIOR='experiments/E042-top-clip-force-phase/height/inputs.json'
PRIOR_SHA='964fe6fe780e3a1bb010ead990a44dbef65649181bce9f1cf2bacc41e672aa97'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def compress(masks):
    result=[]
    for frame,buttons in sorted(masks.items()):
        if result and result[-1]['buttons']==buttons and result[-1]['frame']+result[-1]['length']==frame:
            result[-1]['length']+=1
        else:result.append(dict(frame=frame,length=1,buttons=buttons))
    return result


def build():
    for path,digest in [(PARENT,PARENT_SHA),('scripts/try_inputs.py',HARNESS_SHA),(PRIOR,PRIOR_SHA)]:
        assert sha((ROOT/path).read_bytes())==digest,path
    spec=importlib.util.spec_from_file_location('e042_height2_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    masks={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(6759,6844)}
    assert len(inputs)==17868 and not any(row[0] for row in inputs[6756:6843])
    source_movies={r['trial_id']:r['sha256'] for r in json.loads((ROOT/PRIOR).read_text())['movies']}
    trials=[];movie_hashes=[];parameters=[]
    for k in (5,6):
        phase={f:'.'+masks[f][1:] for f in range(6759,6759+k)}
        assert all(masks[f][0]=='R' for f in phase)
        for delay,hold in ((0,11),(3,11),(3,12),(3,13)):
            control=delay==0
            changes=dict(phase)
            name=f'k{k}-j6773-h11-control' if control else f'k{k}-j6773-d3-h{hold}'
            for f in range(6772,6786):
                mask=list(masks[f])
                lr='L' if f==6772 or 6775+delay<=f<=6782+delay else ('R' if f>=6783+delay else '')
                mask[0]='R' if lr=='R' else '.'
                mask[1]='L' if lr=='L' else '.'
                mask[7]='A' if 6773<=f<6773+hold else '.'
                changed=''.join(mask)
                if changed!=masks[f]:changes[f]=changed
            trial=dict(id=name,edits=compress(changes));trials.append(trial)
            output=h.edited_movie(lines,indices,trial);out=output.splitlines(keepends=True)
            allowed={indices[f-1] for f in changes}
            assert len(out)==len(lines)
            for i,(before,after) in enumerate(zip(lines,out)):
                if i not in allowed:assert before==after,(name,i)
                else:
                    a,b=before.split(b'|'),after.split(b'|')
                    assert a[:2]==b[:2] and a[3:]==b[3:]
            for f,new in changes.items():
                old=masks[f]
                assert out[indices[f-1]].split(b'|')[2].decode()==new
                if f<6772:assert old[0]=='R' and new=='.'+old[1:]
                else:assert all(old[i]==new[i] for i in range(8) if i not in (0,1,7))
            assert masks[6786][0]=='R' and masks[6786][7]=='.'
            if control:assert sha(output)==source_movies[f'k{k}-j6773-h11']
            else:assert sha(output)!=source_movies[f'k{k}-j6773-h11']
            parameters.append(dict(trial_id=name,k=k,jump_start=6773,a_hold=hold,
                brake_delay=delay,left_start=6775+delay,left_length=8,
                right_resumes=6783+delay,matched_height_control=control))
            movie_hashes.append(dict(trial_id=name,sha256=sha(output),changed_frames=sorted(changes)))
    config=dict(branch_frame=6758,end_frame=6843,trials=trials);h.validate_config(config,inputs)
    assert len(trials)==len({r['sha256'] for r in movie_hashes})==8
    manifest=dict(schema_version=1,id='E042',arm='height2',status='defined_not_run',
        parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=6758,end_frame=6843,
        explicit_entries=8,unique_histories=8,matched_controls=2,changed_launch_entries=6,
        automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,
        parameters=parameters,movies=movie_hashes,generator_sha256=sha(Path(__file__).read_bytes()),
        harness_sha256=HARNESS_SHA,prior_inputs_sha256=PRIOR_SHA,config_sha256=sha(encode(config)),
        policy='Remove only Right on the k5/k6 phase rows. All entries use prepL6772 and freshA6773. Six new launches coast with no horizontal direction through6777, use Left6778–6785, Right from6786 and A hold11/12/13. Two controls reproduce prior j6773-h11 exactly. Only L/R/A may differ on6772–6785; all other bits/rows, tap6791–92, exit6799, recovery, headers, commands, controller2 and suffix remain unchanged.')
    return {'config.json':encode(config),'inputs.json':encode(manifest)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    files=build()
    if args.write:
        assert all(not (HERE/name).exists() for name in files)
        for name,raw in files.items():
            with (HERE/name).open('xb') as out:out.write(raw)
    else:
        for name,raw in files.items():assert (HERE/name).read_bytes()==raw,name
    print('E042 height2: eight unique histories and two exact height controls checked; no emulator ran.')
