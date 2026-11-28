#!/usr/bin/env python3
"""Keep stock NES motion positive until scrolling resumes in World 1-2."""

from hashlib import sha256
import json

from approach import (BRANCH, END, OUT, PARENT, PARENT_HASH, ROOT, RUN,
                      definitions, encode, make_config, read_seed)


CONTROL = ROOT / "experiments/E098-one-two-grounded-warp/candidates/grounded-warp.fm2"
CONTROL_HASH = "0d8c0756a764db1ae662aa108b95c98ad4e9ee94af702c8564df7c877aa25bcc"


def control_inputs():
    old=CONTROL.read_bytes()
    assert sha256(old).hexdigest()==CONTROL_HASH
    masks=[row.split("|")[2].replace(" ",".") for row in old.decode().splitlines() if row.startswith("|")]
    for advance in (0,1):
        sequence=tuple(masks[f+advance-1] if f<=3666-advance else RUN
                       for f in range(BRANCH+1,END+1))
        yield dict(id=f"transfer-e098-{advance}",edits=list(encode(sequence)))


def main():
    movie=PARENT.read_bytes()
    assert sha256(movie).hexdigest()==PARENT_HASH
    trials,report=definitions(read_seed(movie),minimum_speed=1,nearest_separation=126)
    trials.extend(control_inputs())
    assert len(trials)<=99
    (OUT/"clearance.json").write_text(json.dumps(make_config(trials),indent=2)+"\n")
    (OUT/"clearance-ranking.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__ == "__main__":
    main()
