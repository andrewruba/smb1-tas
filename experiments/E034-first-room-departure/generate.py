#!/usr/bin/env python3
"""Define/check99 first-room grounded departure entries without emulation."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'

def compress(masks):
    edits=[]
    for frame,buttons in sorted(masks.items()):
        if edits and edits[-1]['buttons']==buttons and edits[-1]['frame']+edits[-1]['length']==frame:
            edits[-1]['length']+=1
        else: edits.append(dict(frame=frame,length=1,buttons=buttons))
    return edits

def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==PARENT_SHA
    pads=[line.split('|')[2] for line in PARENT.read_text().splitlines() if line.startswith('|')]
    pipe={f:pads[f-1][:2]+'D'+pads[f-1][3:] for f in range(15740,15749)}
    assert all(m[:2]=='..' for m in pipe.values())
    trials=[dict(id='inherited-noop',edits=[]),dict(id='pipe-window-control',edits=compress(pipe))]
    masks={f:'RL......' if f==15224 else 'R.....B.' for f in range(15224,15306)}
    masks.update(pipe)
    trials.append(dict(id='ground-rb-no-hop',edits=compress(masks)))
    for start in (15230,15232,15234,15236):
        for jump in range(15240,15252):
            for hold in (1,4):
                masks={15224:'RL......'}
                for f in range(15225,15306):
                    if f<start or f>=jump+hold: mask='R.....B.'
                    elif f<jump: mask='RL....B.' if (f-start)%2==0 else 'R.....B.'
                    else: mask='R.....BA'
                    masks[f]=mask
                masks.update(pipe)
                trials.append(dict(id=f'alt{start}-jump{jump}-h{hold}',edits=compress(masks)))
    assert len(trials)==99
    return dict(branch_frame=15223,end_frame=15980,
        target={'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,
                '0x074e':3,'0x0750':229,'0x0751':7,'0x006d':7},trials=trials)

def main():
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(PARENT);config=build();h.validate_config(config,inputs)
    hashes={t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in config['trials']}
    assert len(hashes)==len(set(hashes.values()))==99
    data=(json.dumps(config,indent=2)+'\n').encode()
    trace=ROOT/'local/experiments/E025/fresh-r000-001/trace.csv'
    plan=dict(parent=str(PARENT.relative_to(ROOT)),parent_sha256=PARENT_SHA,entries=99,
        unique_movies=99,initial_ceiling=99,conditional_ceiling=128,
        branch_frame=config['branch_frame'],end_frame=config['end_frame'],
        config_sha256=hashlib.sha256(data).hexdigest(),candidate_sha256=hashes,
        existing_trace=str(trace.relative_to(ROOT)),existing_trace_sha256=hashlib.sha256(trace.read_bytes()).hexdigest(),
        source_sha256=hashlib.sha256((ROOT/'external/smb1-disassembly/src/prg.asm').read_bytes()).hexdigest())
    for name,blob in [('departure.json',data),('plan.json',(json.dumps(plan,indent=2)+'\n').encode())]:
        path=HERE/name
        if path.exists(): assert path.read_bytes()==blob,name
        else: path.write_bytes(blob)
    print('E034:99 entries,99 distinct full movies; no emulation.')

if __name__=='__main__':main()
