#!/usr/bin/env python3
"""Conditional290-entry X/height family, enabled by the measured hold3 arc."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path
from common import ROOT, BASE, pads, compress, TARGET, sha
from airborne import generate as airborne
HERE=Path(__file__).parent

def prefixes():
    p=pads()
    first={f:p[f-1][:7]+'.' for f in range(16071,16135)}
    for f in range(16075,16107):first[f]=first[f][:7]+'A'
    residue={16133:'R'+p[16133-1][1:]}
    residue.update({f:'R'+p[f-1][1:] for f in range(16146,16150)})
    return {'r000':{},'restore16162':{16162:'R'+p[16162-1][1:]},
            'firsthop16075':first,'residue-o1-n15':residue}

def generate():
    air=airborne()
    tails={t['id']:t['edits'] for t in air['trials']}
    # Both controls are already-defined, measured movies from the first family.
    trials=[dict(id='noop',edits=[]),dict(id='hold3-near-control',edits=tails['air-h3-s16180-d16183-D'])]
    for name,prefix in prefixes().items():
        for hold,switch,down,entry in itertools.product([2,3],range(16178,16182),range(16182,16185),['D','RD','RBD']):
            m=dict(prefix)
            for e in tails[f'air-h{hold}-s{switch}-d{down}-{entry}']:
                for f in range(e['frame'],e['frame']+e['length']):m[f]=e['buttons']
            trials.append(dict(id=f'{name}-h{hold}-s{switch}-d{down}-{entry}',edits=compress(m)))
    assert len(trials)==290
    return dict(branch_frame=16070,end_frame=16420,target=TARGET,trials=trials)

def prepare(out):
    out.mkdir(exist_ok=False,parents=True)
    spec=importlib.util.spec_from_file_location('unchanged_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(BASE)
    config=generate();h.validate_config(config,inputs)
    path=out/'upstream-001.json';path.write_text(json.dumps(config,indent=2)+'\n')
    original=pads();prepared={}
    for name,m in prefixes().items():
        trial=dict(id=name,edits=compress(m))
        data=h.edited_movie(lines,indices,trial)
        seed=out/(name+'.fm2');seed.write_bytes(data)
        differences=[dict(frame=f,before=original[f-1],after=b) for f,b in sorted(m.items())if original[f-1]!=b]
        prepared[name]=dict(prefix_sha256=sha(seed),input_differences=differences)
    # Prefix states are exactly existing real-input histories before the edited tail.
    prior=json.loads((ROOT/'local/experiments/E017/wall-force-residues-001/run.json').read_text())
    old=next(t for t in prior['config']['trials']if t['id']=='residue-o1-n15')
    oldm={}
    for e in old['edits']:
        for f in range(e['frame'],e['frame']+e['length']):
            if f<16164:oldm[f]=e['buttons']
    assert oldm==prefixes()['residue-o1-n15']
    report=dict(status='prepared_not_executed',entries=290,branch=16070,horizon=16420,
                trigger='Hold3 from air-h3-s16180-d16183-D lands16178 and matches hold2 X2435.9375 afterDown16183 with a higher earlier arc.',
                holds=[2,3],prefixes=prepared,config_sha256=sha(path),generator_sha256=sha(Path(__file__)),
                control_ids=['noop','hold3-near-control'],shared_reserve_allocated=0,
                note='Four controller-derived prefixes; no RAM changes. Prefix FM2s retain baseline tails for provenance and are not new emulator trials. Root must commit and authorize before execution.')
    (HERE/'upstream-plan.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(entries=290,config_sha256=sha(path),retained_landing_tie_sha256=sha(HERE/'candidates/airborne-entry-tie.fm2')),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);prepare(p.parse_args().out)
