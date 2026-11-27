#!/usr/bin/env python3
"""Use full-speed airtime to change force before the stock NES source pipe."""

import argparse
import csv
import json
import subprocess
import sys

from pipe import BRANCH, END, MOVIE, camera, config, initial, model, position
from scout import OUT, ROOT, spans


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
    return pads, states


def phase_prep(pads, count):
    return spans({frame: "." + pads[frame - 1][1:] for frame in range(LAST_AIR - count + 1, LAST_AIR + 1)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--landing", action="store_true")
    args = parser.parse_args()
    name = "landing-phase" if args.landing else "phase"
    _, trace_sha = initial()
    pads, states = verify_air()
    branch = 7150 if args.landing else BRANCH
    ram = states[branch]
    if args.landing:
        assert (position(ram), camera(ram), ram[0x57], ram[0x705], ram[0x1D], ram[0xCE], ram[0x9F]) == (
            21278, 1197, 40, 136, 1, 128, 4)
    searches = []
    for count in COAST_COUNTS:
        changed = bytearray(ram)
        changed[0x705] = (ram[0x705] + 56 * count) % 256
        result = model(changed, trace_sha, branch=branch)
        searches.append(dict(coast_frames=count, force=changed[0x705], **result))
    with (OUT / f"{name}-model.json").open("x") as stream:
        json.dump(searches, stream, indent=2)
        stream.write("\n")

    choices = [(item["coast_frames"], item["witnesses"][0]) for item in searches if item["witnesses"]]
    print(sum(item["transitions"] for item in searches), "transitions; winning coast counts",
          [count for count, _ in choices], flush=True)
    job = config([witness for _, witness in choices], branch=branch)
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
                                       "0x001d": 0, "0x00ce": 128, "0x071a": 4, "0x071c": 178,
                                       "0x0750": 47, "0x0751": 0}))
    count = len(job["trials"])
    job["limits"] = dict(max_episodes=count + 1, max_emulated_frames=PHASE_BRANCH + (count + 2) * (END - PHASE_BRANCH))
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{name}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
