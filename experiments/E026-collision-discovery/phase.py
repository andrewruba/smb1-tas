#!/usr/bin/env python3
"""Define the remaining coin-alignment discovery pilot."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, file):
    s = importlib.util.spec_from_file_location(name, file)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def products():
    h = module("h", ROOT / "scripts/try_inputs.py")
    g = module("g", HERE / "generate.py")
    _, lines, indices, inputs = h.read_movie(g.PARENT)
    pads = [line.split("|")[2] for line in g.PARENT.read_text().splitlines() if line.startswith("|")]
    trials = [dict(id="inherited-noop", edits=[])]
    for jump in (6767, 6768, 6769):
        for hold in (2, 3):
            for prep in (None, 6765, 6766):
                masks = {f: pads[f-1][:-1]+"." for f in range(6765, 6775)}
                if prep:
                    masks[prep] = "R.....B."
                for f in range(jump, jump+hold):
                    masks[f] = masks[f][:-1] + "A"
                trials.append(dict(id=f"j{jump}-h{hold}-rb{prep or 'none'}", edits=g.compress(masks)))
    config = dict(branch_frame=6764, end_frame=6843, trials=trials)
    h.validate_config(config, inputs)
    hashes = {t["id"]: hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in trials}
    assert len(hashes) == len(set(hashes.values())) == 19
    prior = json.loads((HERE / "plan.json").read_text())["pilots"]["coin"]["candidate_sha256"]
    repeated = {n: digest for n, digest in hashes.items() if digest in prior.values()}
    assert len(repeated) == 4  # no-op and three inherited-prep hold2 cases
    data = (json.dumps(config, indent=2)+"\n").encode()
    plan = dict(status="defined_not_run", initial_supplement_entries=19, total_initial_entries=183,
        conditional_entries_already_run=124, conditional_ceiling=512,
        repeated_initial_movies=repeated, candidate_sha256=hashes,
        config_sha256=hashlib.sha256(data).hexdigest(),
        parent=str(g.PARENT.relative_to(ROOT)),parent_sha256=g.PARENT_SHA)
    return {"configs/coin-phase.json":data,
            "phase-plan.json":(json.dumps(plan,indent=2)+"\n").encode()}



def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    for name,data in products().items():
        f=HERE/name
        if a.write:
            with f.open("xb") as stream:stream.write(data)
        else:assert f.read_bytes()==data,name
    print("Verified19 initial alignment entries; total initial183, conditional124 unchanged.")


if __name__ == "__main__":main()
