#!/usr/bin/env python3
"""Define four fixed tall-pipe contact/passage histories; no gameplay."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E042-top-clip-force-phase/direct-gap/candidates/upper-a6901.fm2'
PARENT_SHA='b064c054df99490da00db4b0c70efa9636bce9168c457aaa465e7a1cc3345a1e'
HARNESS_SHA='75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
TARGET={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(v):return (json.dumps(v,indent=2)+'\n').encode()
def compress(masks):
    result=[]
    for frame,buttons in sorted(masks.items()):
        if result and result[-1]['buttons']==buttons and result[-1]['frame']+result[-1]['length']==frame:result[-1]['length']+=1
        else:result.append(dict(frame=frame,length=1,buttons=buttons))
    return result
def build():
    assert sha((ROOT/PARENT).read_bytes())==PARENT_SHA and sha((ROOT/'scripts/try_inputs.py').read_bytes())==HARNESS_SHA
    spec=importlib.util.spec_from_file_location('e042_direct_pipe_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert len(inputs)==17868 and not any(r[0] for r in inputs[7043:8000])
    pads={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(7045,7111)}
    assert all(p[6]=='B' for p in pads.values())
    assert all(pads[f][7]=='A' for f in range(7045,7051)) and pads[7051][7]=='.'
    trials=[dict(id='noop',edits=[])];parameters=[dict(trial_id='noop',kind='inherited')]
    for name in ('ordinary','contact-a','contact-b'):
        changes={}
        for f,old in pads.items():
            new=list(old)
            if name=='ordinary':
                if f>=7046:new[7]='A' if 7047<=f<=7072 else '.'
            else:
                left=f in (7045,7046,7060,7061) or f==(7048 if name=='contact-a' else 7047)
                neutral=7062<=f<=7085
                new[0]='.' if left or neutral else 'R';new[1]='L' if left else '.'
                new[7]='A' if 7047<=f<=7051 or f==7086 else '.'
            new=''.join(new)
            if new!=old:changes[f]=new
        trials.append(dict(id=name,edits=compress(changes)))
        parameters.append(dict(trial_id=name,kind='ordinary' if name=='ordinary' else 'contact',
            launch=('A-release7046;freshA7047–7072;A-clear7073–7110;all other bits preserved' if name=='ordinary' else
                ('LB7045–46;RBA7047;LBA7048;RBA7049–51' if name=='contact-a' else 'LB7045–46;LBA7047;RBA7048–51')),
            contact_tail=None if name=='ordinary' else 'RB7052–59;LB7060–61;B-only7062–7085;RBA7086;RB7087–7110'))
    config=dict(branch_frame=7044,end_frame=8000,target=TARGET,trials=trials);h.validate_config(config,inputs)
    movies=[]
    for trial in trials:
        output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True);assert len(after)==len(lines)
        allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
        for i,(a,b) in enumerate(zip(lines,after)):
            if i not in allowed:assert a==b
            else:
                aa,bb=a.split(b'|'),b.split(b'|');assert aa[:2]==bb[:2] and aa[3:]==bb[3:]
                editable=(7,) if trial['id']=='ordinary' else (0,1,7)
                assert all(aa[2][j]==bb[2][j] for j in range(8) if j not in editable) and bb[2][6]==ord('B')
        if trial['id']=='noop':assert output==raw
        else:
            for f,old in pads.items():
                pad=after[indices[f-1]].split(b'|')[2].decode()
                if trial['id']=='ordinary':
                    assert pad[:7]==old[:7]
                    assert pad[7]==(old[7] if f==7045 else 'A' if 7047<=f<=7072 else '.')
                else:
                    if 7045<=f<=7046 or 7060<=f<=7061 or f==(7048 if trial['id']=='contact-a' else 7047):expected='.L'
                    elif 7062<=f<=7085:expected='..'
                    else:expected='R.'
                    assert pad[:2]==expected and pad[7]==('A' if 7047<=f<=7051 or f==7086 else '.')
        changed=[f for f in pads if lines[indices[f-1]]!=after[indices[f-1]]]
        movies.append(dict(trial_id=trial['id'],sha256=sha(output),changed_frames=changed))
    assert len(movies)==len({r['sha256'] for r in movies})==4
    policy='Four fixed histories. Noop; ordinary preserves7045, releasesA7046, holdsA7047–7072 and clearsA7073–7110, preserving every other bit. Two contacts use two groundLeft prepframes7045–46; launchA addsL7048, launchB addsL7047; both holdA7047–51, thenRB7052–59,LB7060–61,B-only7062–7085,RBA7086,RB7087–7110. Only L/R/A may change in contacts. Preserve B, all other bits, commands, controller2, full prefix through7044 and full suffix after7110. No adaptation if predicted contact fails.'
    return {'config.json':encode(config),'inputs.json':encode(dict(id='E042',arm='direct-pipe',status='defined_not_run',parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=7044,end_frame=8000,mutation_end=7110,primary_gate=7110,explicit_entries=4,unique_histories=4,contact_entries=2,ordinary_control=1,explicit_noop=1,automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,parameters=parameters,movies=movies,target=TARGET,generator_sha256=sha(Path(__file__).read_bytes()),harness_sha256=HARNESS_SHA,config_sha256=sha(encode(config)),policy=policy))}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args();files=build()
    if a.write:
        assert all(not (HERE/n).exists() for n in files)
        for n,raw in files.items():(HERE/n).write_bytes(raw)
    else:
        for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
    print('E042 direct pipe:4 unique full histories, fixed masks and complete prefix/suffix guards checked; no gameplay.')
