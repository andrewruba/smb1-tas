#!/usr/bin/env python3
"""Report the recorded middle-step landings and check selected FCEUX replays."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json

from scout import BRANCH, END, HERE, OUT, ROOM


CAP_FRAME = 15263
EARLY_PIPE_X16 = 92 * 16 + 8
FAMILIES = ("direct", "prepared")


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def position(ram):
    assert ram[0x400] % 16 == 0
    return (256 * ram[0x6D] + ram[0x86]) * 16 + ram[0x400] // 16


def raw_speed(ram):
    value = ram[0x57]
    return value if value < 128 else value - 256


def active(ram):
    return all(ram[int(address, 16)] == value for address, value in ROOM.items())


def point(family, trial, frame, ram):
    return dict(family=family, trial=trial, frame=frame, x=position(ram) / 16,
                y=ram[0xCE], raw_x=raw_speed(ram), state=ram[0x1D], facing=ram[0x33],
                moving=ram[0x45], collision=ram[0x490])


def acceleration_ceiling(frame, ram):
    extra = sum(min(40, max(0, raw_speed(ram)) + 2 * age)
                for age in range(1, CAP_FRAME - frame + 1))
    return (position(ram) + extra) / 16


def scan():
    batches, earliest, support_leader = {}, None, None
    baseline = {}
    for family in FAMILIES:
        directory = OUT / f"{family}-001"
        manifest = json.loads((directory / "run.json").read_text())
        assert manifest["status"] == "complete"
        assert manifest["counters"]["control_replays"] == 1
        for name in ("trace.csv", "milestones.csv"):
            assert digest(directory / name) == manifest["outputs_sha256"][name]
        supports, caps = Counter(), Counter()
        for row in rows(directory / "milestones.csv"):
            if row["episode_id"] == "baseline":
                continue
            table = supports if row["milestone_id"] == "middle_step" else caps
            table[int(row["frame"])] += 1
        cap_point, best_lead, best_end = None, None, None
        for row in rows(directory / "trace.csv"):
            name, frame = row["episode_id"], int(row["frame"])
            ram = bytes.fromhex(row["ram_hex"])
            if name == "baseline":
                if family == "direct":
                    baseline[frame] = ram
                else:
                    assert baseline[frame] == ram
                continue
            if not active(ram):
                continue
            state = point(family, name, frame, ram)
            state["lead_x"] = (position(ram) - position(baseline[frame])) / 16
            if best_lead is None or state["lead_x"] > best_lead["lead_x"]:
                best_lead = state
            if frame == CAP_FRAME and (cap_point is None or state["x"] > cap_point["x"]):
                cap_point = state
            if frame == END and (best_end is None or state["x"] > best_end["x"]):
                best_end = state
            if frame <= CAP_FRAME and state["y"] == 96 and state["state"] == 0 and 36 <= state["x"] < 61:
                state["ordinary_x_ceiling_on_15263"] = acceleration_ceiling(frame, ram)
                if earliest is None or (frame, -state["x"]) < (earliest["frame"], -earliest["x"]):
                    earliest = state
                if (support_leader is None
                        or state["ordinary_x_ceiling_on_15263"] > support_leader["ordinary_x_ceiling_on_15263"]):
                    support_leader = state
        batches[family] = dict(source=manifest["source"], counters=manifest["counters"],
                               middle_step_first=dict(sorted(supports.items())),
                               capped_speed_first=dict(sorted(caps.items())),
                               best_transient_lead=best_lead, best_on_15263=cap_point,
                               best_on_15275=best_end, trace_sha256=manifest["outputs_sha256"]["trace.csv"])

    assert (position(baseline[CAP_FRAME]), raw_speed(baseline[CAP_FRAME])) == (1441, 40)
    assert position(baseline[END]) - position(baseline[CAP_FRAME]) == 40 * (END - CAP_FRAME)
    return dict(
        batches=batches, target_x_on_15263=EARLY_PIPE_X16 / 16,
        earliest_support=earliest, best_supported_ordinary_ceiling=support_leader,
    )


def verify(label, witness):
    native = OUT / f"{witness['family']}-001"
    fceux = OUT / f"fceux-{label}-001"
    report = json.loads((fceux / "validation.json").read_text())
    manifest = json.loads((native / "run.json").read_text())
    assert report["status"] == "complete"
    assert digest(fceux / "trace.csv") == report["trace_sha256"]
    movie = f"{witness['trial']}.fm2"
    assert report["hashes"]["movie"] == manifest["candidate_sha256"][movie]
    assert digest(HERE / "candidates" / f"{label}.fm2") == report["hashes"]["movie"]
    independent = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                   for row in rows(fceux / "trace.csv")}
    assert list(independent) == list(range(BRANCH, END + 1))
    exact = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
             for row in rows(native / "trace.csv") if row["episode_id"] == witness["trial"]}
    assert list(exact) == list(range(BRANCH + 1, END + 1))
    assert all(len(ram) == 2048 and ram == independent[frame] for frame, ram in exact.items())
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                identical_internal_ram_frames=len(exact),
                checkpoints=[point(witness["family"], witness["trial"], frame, independent[frame])
                             for frame in sorted({BRANCH, witness["frame"], CAP_FRAME, END})])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true")
    args = parser.parse_args()
    result = scan()
    if not args.screen_only:
        result["verified"] = {"early-middle": verify("early-middle", result["earliest_support"]),
                              "fast-middle": verify("fast-middle", result["best_supported_ordinary_ceiling"])}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
