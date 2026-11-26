#!/usr/bin/env python3
"""Define E029's initial policies without running an emulator."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENTS = {
    "gap": ("experiments/E021-other-vines/five-two/candidates/gap-landing.fm2", "8dbdf11a1087c58f64644ea6983e4248659445b46a2fed8aea69cb6e33664770"),
    "reference": ("local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2", "a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423"),
}

def build(branch, end, masks):
    trials = [dict(id="inherited-noop", edits=[])]
    for label, mask in masks:
        trials.append(dict(id=label, edits=[
            dict(frame=branch+1, length=1, buttons="........"),
            dict(frame=branch+2, length=1, buttons=mask),
            dict(frame=branch+3, length=end-branch-2, buttons="........")]))
    return dict(branch_frame=branch, end_frame=end, trials=trials)

def main():
    spec = importlib.util.spec_from_file_location("h", ROOT/"scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    definitions = {
        "ground": ("gap", build(35672,35710,[("b","......B."),("rb","R.....B."),("lb",".L....B."),("lrb","RL....B."),("lrba","RL....BA"),("db","..D...B.")])),
        "air": ("gap", build(35635,35675,[("b","......B."),("rb","R.....B."),("lrb","RL....B."),("ba","......BA")])),
        "bowser-observe": ("reference", build(66900,67130,[])),
    }
    plan = {}
    for name, (key,config) in definitions.items():
        relative, expected = PARENTS[key]; movie=ROOT/relative
        assert hashlib.sha256(movie.read_bytes()).hexdigest()==expected
        _,lines,indices,inputs=h.read_movie(movie);h.validate_config(config,inputs)
        encoded=(json.dumps(config,indent=2)+"\n").encode();path=HERE/(name+".json")
        if path.exists():assert path.read_bytes()==encoded
        else:path.write_bytes(encoded)
        plan[name]=dict(parent=relative,parent_sha256=expected,entries=len(config['trials']),
                       config_sha256=hashlib.sha256(encoded).hexdigest(),
                       candidates={t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in config['trials']})
    encoded=(json.dumps(plan,indent=2)+"\n").encode();path=HERE/'plan.json'
    if path.exists():assert path.read_bytes()==encoded
    else:path.write_bytes(encoded)
    print('Defined12 firing entries +1 unchanged observation; no emulator runs.')

if __name__=='__main__':main()
