#!/usr/bin/env python3
"""Define E026 observed-state repairs; no emulator execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COINS = ["priornone-j6767-h2-inherit", "priornone-j6768-h4-inherit", "priornone-j6769-h1-inherit"]
CLIP = "j3560-h4-p4-phase0"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def products():
    h = module("h", ROOT / "scripts/try_inputs.py")
    g = module("g", HERE / "generate.py")
    original_plan = json.loads((HERE / "plan.json").read_text())
    out = {}
    plan = dict(status="defined_not_run", explicit_entries=124, coin_entries=99, clip_entries=25,
                allocation="Conditional followups:124 of512. Initial pilot remains164 of192.", families={})
    for name in COINS + [CLIP]:
        arm = "coin" if name in COINS else "clip"
        parent = HERE / "candidates" / (name + ".fm2")
        digest = hashlib.sha256(parent.read_bytes()).hexdigest()
        assert digest == original_plan["pilots"][arm]["candidate_sha256"][name]
        _, lines, indices, inputs = h.read_movie(parent)
        trials = [dict(id="inherited-noop", edits=[])]
        if arm == "coin":
            for reverse in (6787, 6788):
                for jump in (6790, 6791):
                    for hold in (1, 2):
                        for stride in (4, 5):
                            for release in (6801, 6803):
                                masks = {f: "........" for f in range(6786, 6811)}
                                masks[reverse] = ".L......"
                                for f in range(release + 1, 6811):
                                    masks[f] = "R.....B."
                                masks[release] = "RL......"
                                for start in (jump, jump + stride, jump + 2 * stride):
                                    for f in range(start, start + hold):
                                        masks[f] = masks[f][:-1] + "A"
                                trials.append(dict(id=f"l{reverse}-j{jump}-h{hold}-s{stride}-r{release}", edits=g.compress(masks)))
            assert len(trials) == 33
            branch, end = 6785, 6843
        else:
            for hold in (1, 2):
                for release in range(3588, 3594):
                    for lrhold in (1, 2):
                        masks = {f: "........" for f in range(3586, 3606)}
                        for f in range(3586, 3586 + hold):
                            masks[f] = ".......A"
                        for f in range(release, release + lrhold):
                            masks[f] = "RL......"
                        for f in range(release + lrhold, 3606):
                            masks[f] = "R.....B."
                        trials.append(dict(id=f"a{hold}-lr{release}-n{lrhold}", edits=g.compress(masks)))
            assert len(trials) == 25
            branch, end = 3585, 3635
        config = dict(branch_frame=branch, end_frame=end, trials=trials)
        h.validate_config(config, inputs)
        data = (json.dumps(config, indent=2) + "\n").encode()
        filename = f"configs/followup-{name}.json"
        out[filename] = data
        hashes = {t["id"]: hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in trials}
        assert hashes["inherited-noop"] == digest and len(set(hashes.values())) == len(hashes)
        plan["families"][name] = dict(parent=str(parent.relative_to(ROOT)), parent_sha256=digest,
            branch_frame=branch, end_frame=end, explicit_entries=len(trials), config=filename,
            config_sha256=hashlib.sha256(data).hexdigest(), candidate_sha256=hashes)
    assert sum(x["explicit_entries"] for x in plan["families"].values()) == 124
    out["followup-plan.json"] = (json.dumps(plan, indent=2) + "\n").encode()
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for name, data in products().items():
        path = HERE / name
        if a.write:
            with path.open("xb") as stream:
                stream.write(data)
        else:
            assert path.read_bytes() == data, name
    print("E026 followup definitions verified:99 coin +25 clip =124 entries.")


if __name__ == "__main__":
    main()
