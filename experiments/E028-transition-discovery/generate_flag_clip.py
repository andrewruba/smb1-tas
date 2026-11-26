#!/usr/bin/env python3
"""Define 49 source-and-trace-guided 8-3 base-clip follow-up entries."""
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
    trials = [dict(id="inherited-noop", edits=[])]
    for jump in (14438, 14439, 14440, 14441):
        for hold in (1, 2):
            for brake, mask in (("N", "........"), ("L", ".L......"), ("LR", "RL......")):
                for contact in (14489, 14490):
                    masks = {f: pads[f-1][:-1] + "." for f in range(14438, 14505)}
                    masks[14440] = "R......."
                    for f in range(jump, jump + hold):
                        masks[f] = masks[f][:-1] + "A"
                    masks[14486] = mask
                    for f in range(contact, 14505):
                        masks[f] = "........"
                    masks[contact + 1] = "RL......"
                    masks[contact + 3] = "R......."
                    masks[contact + 4] = "RL.....A"
                    edits = []
                    for f, buttons in masks.items():
                        if edits and edits[-1]["buttons"] == buttons:
                            edits[-1]["length"] += 1
                        else:
                            edits.append(dict(frame=f, length=1, buttons=buttons))
                    trials.append(dict(id=f"j{jump}-h{hold}-b{brake}-c{contact}", edits=edits))
    assert len(trials) == 49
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
    assert len(set(hashes)) == 49 and hashes[0] == PARENT_SHA
    output = (json.dumps(config, indent=2) + "\n").encode()
    path = HERE / "flag-clip.json"
    if path.exists():
        assert path.read_bytes() == output
    else:
        path.write_bytes(output)
    print("49 follow-up entries:48 changed+1 parent control,49 distinct movies")


if __name__ == "__main__":
    main()
