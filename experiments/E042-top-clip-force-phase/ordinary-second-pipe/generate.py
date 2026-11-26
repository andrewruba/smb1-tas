#!/usr/bin/env python3
"""Define the exact two-entry second-pipe continuation; no gameplay."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E042-top-clip-force-phase/direct-pipe/candidates/ordinary.fm2'
PARENT_SHA='fd06a942ee42395cb609cf66f48dda032b913c6b01c006c2196ae5d5d1a112b7'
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
    spec=importlib.util.spec_from_file_location('e042_second_pipe_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert len(inputs)==17868 and not any(r[0] for r in inputs[7081:8000])
    pads={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(7083,7142)}
    assert all(p[6]=='B' for p in pads.values()) and lines[indices[7082-1]].split(b'|')[2][7]==ord('.')
    changes={}
    for f,old in pads.items():
        new=list(old);new[0]='.' if f==7083 else 'R';new[1]='L' if f==7083 else '.';new[7]='A' if 7084<=f<=7097 else '.';new=''.join(new)
        if new!=old:changes[f]=new
    trials=[dict(id='noop',edits=[]),dict(id='prep-j7084-h14',edits=compress(changes))]
    config=dict(branch_frame=7082,end_frame=8000,target=TARGET,trials=trials);h.validate_config(config,inputs)
    movies=[]
    for trial in trials:
        output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True);assert len(after)==len(lines)
        allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
        for i,(a,b) in enumerate(zip(lines,after)):
            if i not in allowed:assert a==b
            else:
                aa,bb=a.split(b'|'),b.split(b'|');assert aa[:2]==bb[:2] and aa[3:]==bb[3:]
                assert all(aa[2][j]==bb[2][j] for j in range(8) if j not in (0,1,7)) and bb[2][6]==ord('B')
        if trial['id']=='noop':assert output==raw
        else:
            for f,old in pads.items():
                pad=after[indices[f-1]].split(b'|')[2].decode()
                assert pad[:2]==('.L' if f==7083 else 'R.') and pad[7]==('A' if 7084<=f<=7097 else '.')
        movies.append(dict(trial_id=trial['id'],sha256=sha(output),changed_frames=[f for f in pads if lines[indices[f-1]]!=after[indices[f-1]]]))
    assert len({r['sha256'] for r in movies})==2
    return {'config.json':encode(config),'inputs.json':encode(dict(id='E042',arm='ordinary-second-pipe',status='defined_not_run',parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=7082,end_frame=8000,mutation_end=7141,primary_gate=7141,explicit_entries=2,unique_histories=2,changed_entries=1,explicit_noop=1,automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,movies=movies,target=TARGET,generator_sha256=sha(Path(__file__).read_bytes()),harness_sha256=HARNESS_SHA,config_sha256=sha(encode(config)),policy='Noop plus exactLB7083,RBA7084–7097,RB7098–7141. Replace only L/R/A, retain B/all other bits and commands/controller2/headers. Preserve full original-start prefix through7082 and inherited suffix after7141. No adaptive changes or alternate jump/contact family.'))}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args();files=build()
    if a.write:
        assert all(not (HERE/n).exists() for n in files)
        for n,raw in files.items():(HERE/n).write_bytes(raw)
    else:
        for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
    print('E042 second pipe:2 unique full histories and exact59-frame input scope checked; no gameplay.')
