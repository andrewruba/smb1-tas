#!/usr/bin/env python3
"""Define 38 retained-base clock-phase follow-up entries."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def build():
    assert hashlib.sha256(MOVIE.read_bytes()).hexdigest() == PARENT_SHA
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    source_spec = importlib.util.spec_from_file_location("force", HERE / "generate_flag_force.py")
    source = importlib.util.module_from_spec(source_spec)
    source_spec.loader.exec_module(source)
    parent = next(t for t in source.build()["trials"] if t["id"] == "cap-right-01")
    trials = [dict(id="inherited-noop", edits=[]), dict(id="base-clip-243-control", edits=parent["edits"])]
    for delay in range(18, 27):
        for policy in ("neutral", "right", "lr", "alternate"):
            masks = {f: pads[f-1] for f in range(14438, 14541)}
            for e in parent["edits"]:
                for f in range(e["frame"], e["frame"] + e["length"]):
                    masks[f] = e["buttons"]
            for f in range(14493, 14541):
                masks[f] = "........"
            for i in range(delay):
                masks[14493 + i] = {"neutral": "........", "right": "R.......", "lr": "RL......",
                                    "alternate": "RL......" if i % 2 == 0 else "R......."}[policy]
            masks[14493 + delay] = "RL.....A"
            edits = []
            for f, buttons in masks.items():
                if edits and edits[-1]["buttons"] == buttons:
                    edits[-1]["length"] += 1
                else:
                    edits.append(dict(frame=f, length=1, buttons=buttons))
            trials.append(dict(id=f"wait-{policy}-{delay:02d}", edits=edits))
    assert len(trials) == 38
    return dict(branch_frame=14437, end_frame=15500, trials=trials,
                target={"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
                        "0x000e": 8, "0x074e": 3, "0x006d": 0})


def main():
    spec = importlib.util.spec_from_file_location("h", ROOT / "scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(MOVIE)
    config = build()
    h.validate_config(config, inputs)
    hashes = [hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in config["trials"]]
    assert len(set(hashes)) == 38 and hashes[0] == PARENT_SHA
    output = (json.dumps(config, indent=2) + "\n").encode()
    path = HERE / "flag-clock.json"
    if path.exists():
        assert path.read_bytes() == output
    else:
        path.write_bytes(output)
    print("38 follow-up entries:36 wait variants,2 controls,38 distinct movies")


if __name__ == "__main__":
    main()
