#!/usr/bin/env python3
"""Define 73 1-1 bonus-room falling/landing transition probes."""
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
    trials = [dict(id="inherited-noop", edits=[])]
    for left in (0, 3, 8, 16, 24, 32):
        for jump in (689, 690, 691, 692):
            for hold in (6, 10, 14):
                edits = []
                for f in range(656, 707):
                    mask = ".L......" if f < 656 + left else "R.....B."
                    if jump <= f < jump + hold:
                        mask = mask[:-1] + "A"
                    if edits and edits[-1]["buttons"] == mask:
                        edits[-1]["length"] += 1
                    else:
                        edits.append(dict(frame=f, length=1, buttons=mask))
                trials.append(dict(id=f"fall-L{left:02}-j{jump}-h{hold:02}", edits=edits))
    assert len(trials) == 73
    return dict(branch_frame=655, end_frame=2600, trials=trials,
                target={"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
                        "0x000e": 8, "0x074e": 2, "0x006d": 0})


def main():
    spec = importlib.util.spec_from_file_location("h", ROOT / "scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(MOVIE)
    config = build()
    h.validate_config(config, inputs)
    hashes = [hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in config["trials"]]
    assert len(set(hashes)) == 73 and hashes[0] == PARENT_SHA
    output = (json.dumps(config, indent=2) + "\n").encode()
    path = HERE / "bonus-pilot.json"
    if path.exists():
        assert path.read_bytes() == output
    else:
        path.write_bytes(output)
    print("73 initial entries:72 changed+1 parent control,73 distinct movies")


if __name__ == "__main__":
    main()
