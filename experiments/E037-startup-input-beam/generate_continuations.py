#!/usr/bin/env python3
"""Define/check four fixed longer-horizon E037 entries; no emulation."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RUN=ROOT/'local/experiments/E037/startups-001'
spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    plan=json.loads((HERE/'plan.json').read_text())
    run=json.loads((RUN/'search.json').read_text())
    assert run['status']=='complete' and run['adaptive_expansions']==473152
    parent=ROOT/plan['parent'];assert sha(parent)==plan['parent_sha256']
    _,lines,indices,inputs=h.read_movie(parent)
    (HERE/'candidates').mkdir(exist_ok=True)
    manifest=dict(source_run=str(RUN.relative_to(ROOT)),source_run_sha256=sha(RUN/'search.json'),
                  parent_sha256=sha(parent),entries=4,changed_movies=2,new_adaptive_expansions=0,
                  horizon=17950,selections=[],note='Two existing exported peak movies plus two inherited no-op entries; longer fixed continuations, no repair grid.')
    for window,peak in zip(plan['windows'],(15256,17614)):
        rows=list(csv.DictReader((RUN/window['id']/'paths.csv').open()))
        chosen=next(r for r in rows if r['kind']=='layer_x' and int(r['frame'])==peak)
        assert float(chosen['x_delta'])==0.125
        assert min(int(r['frame']) for r in rows if float(r['x_delta'])==0.125)==peak
        masks=bytes.fromhex(chosen['masks_hex']);assert len(masks)==peak-window['branch']
        edits=[]
        for frame,mask in enumerate(masks,window['branch']+1):
            buttons=''.join(c if mask&(1<<(7-i)) else '.' for i,c in enumerate(h.BUTTONS))
            if edits and edits[-1]['buttons']==buttons:
                edits[-1]['length']+=1
            else:
                edits.append(dict(frame=frame,length=1,buttons=buttons))
        trial=dict(id=window['id']+'-peak',edits=edits)
        config=dict(branch_frame=window['branch'],end_frame=17950,
                    target={'0x075f':7,'0x075c':3,'0x0770':2,'0x0772':0},
                    trials=[dict(id='inherited-noop',edits=[]),trial])
        h.validate_config(config,inputs)
        data=(json.dumps(config,indent=2)+'\n').encode()
        movie=h.edited_movie(lines,indices,trial)
        original=RUN/window['id']/'candidates'/f'layer_x-{peak}-1.fm2'
        assert original.read_bytes()==movie
        for path,blob in [(HERE/f"continue-{window['id']}.json",data),
                          (HERE/'candidates'/f"{window['id']}-peak.fm2",movie)]:
            if path.exists():assert path.read_bytes()==blob,path
            else:path.write_bytes(blob)
        manifest['selections'].append(dict(window=window['id'],branch_frame=window['branch'],
           peak_frame=peak,peak_x=float(chosen['x']),peak_delta=0.125,
           source_movie=str(original.relative_to(ROOT)),movie_sha256=sha(original),
           config_sha256=hashlib.sha256(data).hexdigest(),masks_hex=chosen['masks_hex']))
    dest=HERE/'continuation-plan.json';data=(json.dumps(manifest,indent=2)+'\n').encode()
    if dest.exists():assert dest.read_bytes()==data
    else:dest.write_bytes(data)
    print('E037: four fixed continuation entries defined; two selected movies already exported by the beam. No emulation.')


if __name__=='__main__':main()
