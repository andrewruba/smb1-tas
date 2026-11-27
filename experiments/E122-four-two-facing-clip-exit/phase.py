#!/usr/bin/env python3
"""Use full-speed airtime to change force before the stock NES source pipe."""

import csv
import json
import subprocess
import sys

from pipe import BRANCH, END, MOVIE, camera, config, initial, model, position
from scout import HERE, OUT, ROOT, spans


PHASE_BRANCH, LAST_AIR = 7112, 7143
COAST_COUNTS = range(32)


def verify_air():
    with (OUT / "fceux-leading-approach-001/trace.csv").open(newline="") as stream:
        states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    with MOVIE.open() as stream:
        pads = [row.split("|")[2] for row in stream if row.startswith("|")]
    for frame in range(PHASE_BRANCH + 1, LAST_AIR + 1):
        previous, current = states[frame - 1], states[frame]
        for state in (previous, current):
            assert (state[0x1D], state[0x57], state[0x33], state[0x45]) == (1, 40, 2, 1), frame
        assert (previous[0x705] - current[0x705]) % 256 == 56
        assert position(current) - position(previous) == 40 and pads[frame - 1][0] == "R"
    return pads


def phase_prep(pads, count):
    return spans({frame: "." + pads[frame - 1][1:] for frame in range(LAST_AIR - count + 1, LAST_AIR + 1)})


def main():
    ram, trace_sha = initial()
    pads = verify_air()
    searches = []
    for count in COAST_COUNTS:
        changed = bytearray(ram)
        changed[0x705] = (ram[0x705] + 56 * count) % 256
        result = model(changed, trace_sha)
        searches.append(dict(coast_frames=count, force=changed[0x705], **result))
    with (OUT / "phase-model.json").open("x") as stream:
        json.dump(searches, stream, indent=2)
        stream.write("\n")

    choices = [(item["coast_frames"], item["witnesses"][0]) for item in searches if item["witnesses"]]
    print(sum(item["transitions"] for item in searches), "transitions; winning coast counts",
          [count for count, _ in choices], flush=True)
    job = config([witness for _, witness in choices])
    for trial, (count, _) in zip(job["trials"], choices, strict=True):
        trial["id"] = f"coast{count:02d}-{trial['id']}"
        trial["edits"] = phase_prep(pads, count) + trial["edits"]
    tested = {count for count, _ in choices}
    for count in (1, 16, 31):
        if count not in tested:
            job["trials"].append(dict(id=f"coast{count:02d}-setup", edits=phase_prep(pads, count)))
    job["branch_frame"] = PHASE_BRANCH
    job["milestones"].append(dict(id="same-approach", kind="diagnostic", start_frame=BRANCH, end_frame=BRANCH,
                                 when={"0x0057": 40, "0x006d": 5, "0x0086": 54, "0x0400": 224,
                                       "0x001d": 0, "0x00ce": 128, "0x071a": 4, "0x071c": camera(ram) % 256,
                                       "0x0750": 47, "0x0751": 0}))
    count = len(job["trials"])
    job["limits"] = dict(max_episodes=count + 1, max_emulated_frames=PHASE_BRANCH + (count + 2) * (END - PHASE_BRANCH))
    path = OUT / "phase.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "phase-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
