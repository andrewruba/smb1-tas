#!/usr/bin/env python3
"""Define exact bounded spring-contact inputs without emulating."""
import hashlib, importlib.util, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'

def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==PARENT_SHA
    pads=[line.split('|')[2] for line in PARENT.read_text().splitlines() if line.startswith('|')]
    trials=[dict(id='inherited-noop',edits=[])]
    for jump,hold in [(None,0)]+[(j,h) for j in range(11247,11254) for h in range(1,7)]:
        edits=[]
        for f in range(11246,11266):
            mask=pads[f-1][:-1]+('A' if jump is not None and jump<=f<jump+hold else '.')
            if edits and edits[-1]['buttons']==mask:edits[-1]['length']+=1
            else:edits.append(dict(frame=f,length=1,buttons=mask))
        trials.append(dict(id='no-jump' if jump is None else f'jump-{jump}-h{hold}',edits=edits))
    return dict(branch_frame=11245,end_frame=13250,trials=trials,
                target={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x006d':0})

def main():
    s=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
    config=build();_,lines,indices,inputs=h.read_movie(PARENT);h.validate_config(config,inputs)
    hashes={t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in config['trials']}
    assert len(hashes)==44 and len(set(hashes.values()))==43
    assert hashes['jump-11250-h4']==hashes['inherited-noop']==PARENT_SHA
    data=(json.dumps(config,indent=2)+'\n').encode()
    plan=dict(parent=str(PARENT.relative_to(ROOT)),parent_sha256=PARENT_SHA,explicit_entries=44,
              distinct_movies=43,parent_input_entries=2,changed_movies=42,
              config_sha256=hashlib.sha256(data).hexdigest(),candidate_sha256=hashes)
    for name,blob in [('spring-contact.json',data),('plan.json',(json.dumps(plan,indent=2)+'\n').encode())]:
        p=HERE/name
        if p.exists():assert p.read_bytes()==blob,name
        else:p.write_bytes(blob)
    print('Defined44 entries/43 distinct movies/42 changed movies; no emulation.')

if __name__=='__main__':main()
