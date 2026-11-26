#!/usr/bin/env python3
"""Define seven first-hop timing histories from the direct-recovery parent."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E042-top-clip-force-phase/direct-recovery/candidates/k6-h12-rba1.fm2'
PARENT_SHA='467da3bbf985845e711662be40d46ccec58e4cb2766db24e12a610e433130277'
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
    spec=importlib.util.spec_from_file_location('e042_direct_hop_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert len(inputs)==17868 and not any(r[0] for r in inputs[6841:8000])
    pads={f:lines[indices[f-1]].split(b'|')[2].decode() for f in range(6848,6885)}
    assert [f for f in pads if pads[f][-1]=='A']==[6848,6849,6850,6875]
    trials=[dict(id='noop',edits=[])]
    for start in (6853,6854,6855):
        assert not inputs[start-2][1]&h.button_mask('.......A')
        for hold in (1,3):
            masks={f:old[:-1]+('A' if start<=f<start+hold else '.') for f,old in pads.items()}
            trials.append(dict(id=f'j{start}-h{hold}',edits=compress(masks)))
    config=dict(branch_frame=6843,end_frame=8000,target=TARGET,trials=trials);h.validate_config(config,inputs)
    movies=[]
    for trial in trials:
        output=h.edited_movie(lines,indices,trial);after=output.splitlines(keepends=True);assert len(after)==len(lines)
        allowed={indices[f-1] for e in trial['edits'] for f in range(e['frame'],e['frame']+e['length'])}
        for i,(a,b) in enumerate(zip(lines,after)):
            if i not in allowed:assert a==b
            else:
                aa,bb=a.split(b'|'),b.split(b'|');assert aa[:2]==bb[:2] and aa[3:]==bb[3:] and aa[2][:-1]==bb[2][:-1]
        if trial['id']=='noop':assert output==raw
        else:assert output!=raw
        changed=[f for f in pads if lines[indices[f-1]]!=after[indices[f-1]]]
        movies.append(dict(trial_id=trial['id'],sha256=sha(output),changed_frames=changed))
    assert len(movies)==len({r['sha256'] for r in movies})==7
    return {'config.json':encode(config),'inputs.json':encode(dict(id='E042',arm='direct-hop',status='defined_not_run',
        parent=dict(path=PARENT,sha256=PARENT_SHA),branch_frame=6843,end_frame=8000,explicit_entries=7,unique_histories=7,
        changed_entries=6,explicit_controls=1,automatic_harness_controls=2,automatic_observer_controls=2,conditional_entries=0,
        start_frames=[6853,6854,6855],holds=[1,3],target=TARGET,movies=movies,
        generator_sha256=sha(Path(__file__).read_bytes()),harness_sha256=HARNESS_SHA,config_sha256=sha(encode(config)),
        policy='Inherited noop plus six first-hop retimings. Clear only A6848–6884 and set a fresh A6853/54/55 for1/3frames. Every other controller1 bit, row, command, controller2 byte, header, original-start prefix and full suffix remains identical to the separate full parent.'))}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    files=build()
    if a.write:
        assert all(not (HERE/n).exists() for n in files)
        for n,raw in files.items():(HERE/n).write_bytes(raw)
    else:
        for n,raw in files.items():assert (HERE/n).read_bytes()==raw,n
    print('E042 direct hop:7 unique full histories,exact A-only edits and parent control checked; no gameplay.')
