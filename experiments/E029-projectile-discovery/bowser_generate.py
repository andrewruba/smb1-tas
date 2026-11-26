#!/usr/bin/env python3
"""Define isolated fireball phase trials; no emulator runs."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def main():
    movie=ROOT/'local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2'
    parent_sha='a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423'
    assert hashlib.sha256(movie.read_bytes()).hexdigest()==parent_sha
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(movie)
    pads=[x.split('|')[2] for x in movie.read_text().splitlines() if x.startswith('|')]
    trials=[dict(id='inherited-noop',edits=[])]
    for shot in [None]+list(range(66961,67010))+list(range(67100,67117)):
        edits=[]
        for f in range(66950,67118):
            mask=pads[f-1][:6]+('B' if f==shot else '.')+pads[f-1][7:]
            if edits and edits[-1]['buttons']==mask:edits[-1]['length']+=1
            else:edits.append(dict(frame=f,length=1,buttons=mask))
        trials.append(dict(id='no-shot' if shot is None else 'shot-'+str(shot),edits=edits))
    assert len(trials)==68
    config=dict(branch_frame=66949,end_frame=67130,trials=trials);h.validate_config(config,inputs)
    data=(json.dumps(config,indent=2)+'\n').encode()
    plan={'bowser-single':dict(parent=str(movie.relative_to(ROOT)),parent_sha256=parent_sha,entries=len(trials),config_sha256=hashlib.sha256(data).hexdigest(),candidates={t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in trials})}
    assert len(set(plan['bowser-single']['candidates'].values()))==68
    for name,blob in [('bowser-single.json',data),('bowser-plan.json',(json.dumps(plan,indent=2)+'\n').encode())]:
        p=HERE/name
        if p.exists():assert p.read_bytes()==blob
        else:p.write_bytes(blob)
    print('Defined68 one-shot entries; alldistinct; no emulation.')
if __name__=='__main__':main()
