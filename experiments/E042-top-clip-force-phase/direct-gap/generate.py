#!/usr/bin/env python3
"""Define eight finite first-gap contact/recovery histories; no gameplay."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E042-top-clip-force-phase/direct-hop/candidates/j6853-h3.fm2'
PARENT_SHA='3cf43869edff19f9d1d6a99162b3c8cd38eab1808cfb71e669feede520a07e8c'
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
    spec=importlib.util.spec_from_file_location('e042_direct_gap_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert len(inputs)==17868 and not any(r[0] for r in inputs[6887:8000])
    pads={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(6890,6941)}
    assert all(p[6]=='B' for p in pads.values())
    assert [f for f,p in pads.items() if p[-1]=='A']==[6923]
    trials=[dict(id='noop',edits=[]),dict(id='upper-a6901',edits=[dict(frame=6901,length=1,buttons=pads[6901][:-1]+'A')])]
    parameters=[dict(trial_id='noop',kind='inherited'),dict(trial_id='upper-a6901',kind='upper_control',jump=6901,hold=1,preserve_a6923=True)]
    for phase,prep,start,hold in [('h2',6892,6893,2),('h1',6894,6895,1)]:
        for recovery in ('rb','flip','flip-hop'):
            changes={}
            for f,old in pads.items():
                new=list(old);left=f==prep or (recovery!='rb' and f in (6917,6918))
                new[0]='.' if left else 'R';new[1]='L' if left else '.'
                new[7]='A' if start<=f<start+hold or (recovery=='flip-hop' and f==6932) else '.'
                new=''.join(new)
                if new!=old:changes[f]=new
            name=phase+'-'+recovery;trials.append(dict(id=name,edits=compress(changes)))
            parameters.append(dict(trial_id=name,kind='contact',left_prep=prep,jump=start,hold=hold,recovery=recovery,
                flip_frames=[6917,6918] if recovery!='rb' else [],recovery_a=6932 if recovery=='flip-hop' else None))
    config=dict(branch_frame=6889,end_frame=8000,target=TARGET,trials=trials);h.validate_config(config,inputs)
    movies=[]
    for trial,param in zip(trials,parameters):
        output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True);assert len(after)==len(lines)
        allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
        for i,(a,b) in enumerate(zip(lines,after)):
            if i not in allowed:assert a==b
            else:
                aa,bb=a.split(b'|'),b.split(b'|');assert aa[:2]==bb[:2] and aa[3:]==bb[3:]
                assert all(aa[2][j]==bb[2][j] for j in range(8) if j not in (0,1,7)) and bb[2][6]==ord('B')
        if trial['id']=='noop':assert output==raw
        elif trial['id']=='upper-a6901':
            assert after[indices[6923-1]]==lines[indices[6923-1]]
            assert all(after[indices[f-1]]==lines[indices[f-1]] for f in pads if f!=6901)
        else:
            for f,old in pads.items():
                pad=after[indices[f-1]].split(b'|')[2].decode();left=f==param['left_prep'] or f in param['flip_frames']
                assert pad[:2]==('.L' if left else 'R.')
                assert pad[-1]==('A' if param['jump']<=f<param['jump']+param['hold'] or f==param['recovery_a'] else '.')
                assert all(pad[j]==old[j] for j in range(8) if j not in (0,1,7))
        changed=[f for f in pads if lines[indices[f-1]]!=after[indices[f-1]]]
        movies.append(dict(trial_id=trial['id'],sha256=sha(output),changed_frames=changed))
    assert len(movies)==len({r['sha256'] for r in movies})==8
    return {'config.json':encode(config),'inputs.json':encode(dict(id='E042',arm='direct-gap',status='defined_not_run',
        parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=6889,end_frame=8000,mutation_end=6940,primary_gate=6940,
        explicit_entries=8,unique_histories=8,contact_entries=6,upper_control=1,explicit_noop=1,automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,
        parameters=parameters,movies=movies,target=TARGET,generator_sha256=sha(Path(__file__).read_bytes()),harness_sha256=HARNESS_SHA,config_sha256=sha(encode(config)),
        policy='Noop; upper control adds onlyA6901 and retainsA6923. Six contacts clearA6890–6940, defaultRight, preserveB/otherbits: H2L6892,A6893–94 orH1L6894,A6895; RB orL6917–18→RB, optionallyA6932. All other rows, full suffix after6940, commands, controller2 and headers remain identical to the full parent.'))}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args();files=build()
    if a.write:
        assert all(not (HERE/n).exists() for n in files)
        for n,raw in files.items():(HERE/n).write_bytes(raw)
    else:
        for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
    print('E042 direct gap:8 exact unique full histories,scope/upper-control guards checked; no gameplay.')
