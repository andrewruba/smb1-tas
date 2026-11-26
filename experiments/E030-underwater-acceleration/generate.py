#!/usr/bin/env python3
"""Define/check101 finite underwater startup policies without running inputs."""
import hashlib
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'

def compress(masks):
    edits=[]
    for f,mask in sorted(masks.items()):
        if edits and edits[-1]['buttons']==mask and edits[-1]['frame']+edits[-1]['length']==f:
            edits[-1]['length']+=1
        else:edits.append(dict(frame=f,length=1,buttons=mask))
    return edits

def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==PARENT_SHA
    trials=[dict(id='inherited-noop',edits=[])]
    for first in ('R.......','RL......'):
        for switch in (16735,16736,16737,16738):
            for stroke in (16720,16730,16736,16737,16738,16739,16740,16741,16742,16743,16744,16746):
                masks={f:('R.......' if f<switch else 'RL......') if f<=16748 else '........'
                       for f in range(16720,16802)}
                masks[16720]=first
                for f in range(stroke,stroke+8):masks[f]=masks[f][:-1]+'A'
                trials.append(dict(id=f"first-{'lr' if first[1]=='L' else 'r'}-lr{switch}-a{stroke}",edits=compress(masks)))
    for label,mask in [('rd','R.D.....'),('rda','R.D....A'),('neutral','........'),('a','.......A')]:
        trials.append(dict(id='filter-'+label,edits=[dict(frame=16721,length=1,buttons=mask)]))
    return dict(branch_frame=16719,end_frame=17950,
                target={'0x075f':7,'0x075c':3,'0x0770':2,'0x0772':0},trials=trials)

def main():
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(PARENT);config=build();h.validate_config(config,inputs)
    hashes={t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in config['trials']}
    assert len(hashes)==101 and len(set(hashes.values()))==100
    assert hashes['first-lr-lr16737-a16742']==hashes['inherited-noop']==PARENT_SHA
    data=(json.dumps(config,indent=2)+'\n').encode()
    plan=dict(parent=str(PARENT.relative_to(ROOT)),parent_sha256=PARENT_SHA,entries=101,
              unique_movies=100,initial_ceiling=192,conditional_ceiling=512,
              branch_frame=config['branch_frame'],end_frame=config['end_frame'],
              config_sha256=hashlib.sha256(data).hexdigest(),candidate_sha256=hashes,
              existing_trace='local/experiments/E025/fresh-r000-001/trace.csv',
              existing_trace_sha256=hashlib.sha256((ROOT/'local/experiments/E025/fresh-r000-001/trace.csv').read_bytes()).hexdigest())
    for name,blob in [('startup.json',data),('plan.json',(json.dumps(plan,indent=2)+'\n').encode())]:
        path=HERE/name
        if path.exists():assert path.read_bytes()==blob,name
        else:path.write_bytes(blob)
    print('101 entries,100 distinct full movies,99 changed histories; baseline anchor included.')

if __name__=='__main__':main()
