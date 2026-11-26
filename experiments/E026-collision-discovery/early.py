#!/usr/bin/env python3
"""Define 50 earlier-Right and shorter-jump tests from the observed Y160 footholds."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def products():
    h = module("h", ROOT / "scripts/try_inputs.py")
    g = module("g", HERE / "generate.py")
    ledge = json.loads((HERE / "ledge-plan.json").read_text())
    out = {}
    plan = dict(status="defined_not_run", explicit_entries=50, total_initial_entries=183,
                prior_conditional_entries=174, total_conditional_after=224, conditional_ceiling=512, families={})
    for name, seed in ledge["families"].items():
        parent = ROOT / seed["parent"]
        digest = hashlib.sha256(parent.read_bytes()).hexdigest()
        assert digest == seed["parent_sha256"]
        _, lines, indices, inputs = h.read_movie(parent)
        jump = seed["branch_frame"] + 1
        trials = [dict(id="inherited-noop", edits=[])]
        for hold in (6, 7, 8):
            for delay in range(8):
                masks = {f: "R.....B." if f >= jump + delay else "........" for f in range(jump, 6844)}
                for f in range(jump, jump + hold):
                    masks[f] = masks[f][:-1] + "A"
                trials.append(dict(id=f"h{hold}-r{delay}", edits=g.compress(masks)))
        config = dict(branch_frame=seed["branch_frame"], end_frame=6843, trials=trials)
        h.validate_config(config, inputs)
        data = (json.dumps(config, indent=2) + "\n").encode()
        filename = f"configs/early-{name}.json"
        out[filename] = data
        hashes = {t["id"]: hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in trials}
        assert len(hashes) == len(set(hashes.values())) == 25 and hashes["inherited-noop"] == digest
        repeated = sum(v in set(seed["candidate_sha256"].values()) for v in hashes.values())
        assert repeated == 2  # inherited control and h8 with Right after six frames
        plan["families"][name] = dict(parent=seed["parent"], parent_sha256=digest,
            branch_frame=seed["branch_frame"], end_frame=6843, explicit_entries=25, repeated_ledge_movies=repeated,
            config=filename, config_sha256=hashlib.sha256(data).hexdigest(), candidate_sha256=hashes)
    out["early-plan.json"] = (json.dumps(plan, indent=2) + "\n").encode()
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, data in products().items():
        path = HERE / name
        if args.write:
            with path.open("xb") as stream:
                stream.write(data)
        else:
            assert path.read_bytes() == data, name
    print("Verified 50 earlier-Right entries; conditional total 224/512 after execution.")


if __name__ == "__main__":
    main()
