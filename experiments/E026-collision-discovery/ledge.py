#!/usr/bin/env python3
"""Define50 input-only tests of the newly observed Y160 foothold."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def products():
    h=module("h",ROOT/"scripts/try_inputs.py");g=module("g",HERE/"generate.py")
    phase=json.loads((HERE/"phase-plan.json").read_text())
    out={};plan=dict(status="defined_not_run",explicit_entries=50,total_initial_entries=183,
                    prior_conditional_entries=124,total_conditional_after=174,conditional_ceiling=512,families={})
    for name,branch in [("j6767-h3-rb6765",6785),("j6768-h3-rbnone",6786)]:
        parent=HERE/"candidates"/(name+".fm2")
        digest=hashlib.sha256(parent.read_bytes()).hexdigest();assert digest==phase["candidate_sha256"][name]
        _,lines,indices,inputs=h.read_movie(parent)
        jump=branch+1;trials=[dict(id="inherited-noop",edits=[])]
        for hold in (4,8,16):
            for departure in ("neutral","left"):
                for delay in (6,8,10,12):
                    masks={f:"R.....B." if f>=jump+delay else "........" for f in range(jump,6844)}
                    if departure=="left":masks[jump]=".L......"
                    for f in range(jump,jump+hold):masks[f]=masks[f][:-1]+"A"
                    trials.append(dict(id=f"h{hold}-{departure}-r{delay}",edits=g.compress(masks)))
        config=dict(branch_frame=branch,end_frame=6843,trials=trials)
        h.validate_config(config,inputs)
        data=(json.dumps(config,indent=2)+"\n").encode();filename=f"configs/ledge-{name}.json";out[filename]=data
        hashes={t["id"]:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in trials}
        assert len(hashes)==len(set(hashes.values()))==25 and hashes["inherited-noop"]==digest
        plan["families"][name]=dict(parent=str(parent.relative_to(ROOT)),parent_sha256=digest,branch_frame=branch,
            end_frame=6843,explicit_entries=25,config=filename,config_sha256=hashlib.sha256(data).hexdigest(),candidate_sha256=hashes)
    out["ledge-plan.json"]=(json.dumps(plan,indent=2)+"\n").encode();return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");a=p.parse_args()
    for name,data in products().items():
        path=HERE/name
        if a.write:
            with path.open("xb") as stream:stream.write(data)
        else:assert path.read_bytes()==data,name
    print("Verified50 higher-foothold entries; conditional total174/512 after execution.")


if __name__=="__main__":main()
