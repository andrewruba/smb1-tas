#!/usr/bin/env python3
"""Generate and compare the eight fixed 1-2 controller return hops."""

import argparse
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E273"
NATIVE = LOCAL / "native-001"
ARCHIVE = ROOT / "local/experiments/E191/best-return-fceux-001"
PARENT = ROOT / "experiments/E191-one-two-close-camera/candidates/closest-grounded-return.fm2"
PARENT_SHA = "8561126263a4c15f83bf58270f8acac214217e77dcec305cf3471a74d1e3c41d"
TRACE_SHA = "f22f9978bc491e82ea47e200d0f60dea78008aae8dfbbe9d69f82caf70edf58a"
ROOT_SHA = "750cb40f0707de1518438f760e2c370be0ef1e3fef3856b53383c19a7b17371f"
FIRST, LAST = 3722, 3758
MOUTH_RIGHT = 2860.9375
LEFT_B, LEFT_B_A = ".L....B.", ".L....BA"
PREP = {"right": "R.....B.", "both": "RL....B."}
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import edited_movie, read_movie  # noqa: E402


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def samples(rows):
    result = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows
              if FIRST <= int(row["frame"]) <= LAST}
    assert list(result) == list(range(FIRST, LAST + 1))
    assert all(len(ram) == 2048 for ram in result.values())
    return result


def archive_trace(folder, movie_hash):
    validation = json.loads((folder / "validation.json").read_text())
    path = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(path)
    assert validation["hashes"]["movie"] == movie_hash
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    return samples(read_rows(path)), validation["trace_sha256"]


def setup():
    assert digest(PARENT) == PARENT_SHA
    anchor, pin = archive_trace(ARCHIVE, PARENT_SHA)
    assert pin == TRACE_SHA and sha256(anchor[FIRST]).hexdigest() == ROOT_SHA
    first, last = pose(FIRST, anchor[FIRST]), pose(LAST, anchor[LAST])
    assert (first["x"], first["y"], first["speed"], first["camera"], first["warp"]) == (2939.9375, 128, -2, 2816, 4)
    assert (last["x"], last["y"], last["speed"], last["effective_down"]) == (2903.3125, 103, -24, True)
    raw, lines, indexes, _ = read_movie(PARENT)
    cases, movie_hashes = [], {}
    row_lo, row_hi = indexes[FIRST], indexes[LAST - 1] + 1
    for launch, hold, direction in product((3734, 3735), (1, 2), PREP):
        name = f"launch{launch}-hold{hold}-{direction}"
        edits = [dict(frame=FIRST + 1, length=launch - FIRST - 2, buttons=LEFT_B),
                 dict(frame=launch - 1, length=1, buttons=PREP[direction]),
                 dict(frame=launch, length=hold, buttons=LEFT_B_A),
                 dict(frame=launch + hold, length=LAST - launch - hold, buttons=LEFT_B),
                 dict(frame=LAST, length=1, buttons="..D.....")]
        case = dict(id=name, edits=edits)
        data = edited_movie(lines, indexes, case)
        changed = data.splitlines(keepends=True)
        assert changed[:row_lo] == lines[:row_lo] and changed[row_hi:] == lines[row_hi:]
        for a, b in zip(lines[row_lo:row_hi], changed[row_lo:row_hi], strict=True):
            a, b = a.split(b"|"), b.split(b"|")
            assert a[:2] == b[:2] and a[3:] == b[3:]
        cases.append(case)
        movie_hashes[name] = sha256(data).hexdigest()
    assert len(set(movie_hashes.values()) | {sha256(raw).hexdigest()}) == 9
    cfg = dict(schema_version=2, branch_frame=FIRST, end_frame=LAST, trials=cases,
               milestones=[dict(id="grounded-down", kind="diagnostic", start_frame=LAST, end_frame=LAST,
                                when={"0x001d": 0, "0x00ce": 128, "0x000b": 4})],
               references={}, continuations=[], trace_windows=[dict(start_frame=FIRST, end_frame=LAST)],
               limits=dict(max_episodes=9, max_emulated_frames=4082))
    return cfg, anchor, movie_hashes


def pose(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    return dict(frame=frame, x=x, y=ram[0xCE], speed=(ram[0x57] + 128) % 256 - 128,
                cache=ram[0x700], force=ram[0x705], facing=ram[0x33], moving=ram[0x45],
                camera=256 * ram[0x71A] + ram[0x71C], warp=ram[0x6D6],
                engine=ram[0x0E], state=ram[0x1D], effective_down=bool(ram[0x0B] & 4))


def report(cfg, anchor, movie_hashes):
    run = json.loads((NATIVE / "run.json").read_text())
    path = NATIVE / "trace.csv"
    assert run["status"] == "complete" and run["config"] == cfg
    assert run["hashes_sha256"]["movie"] == PARENT_SHA
    assert run["hashes_sha256"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert run["outputs_sha256"]["trace.csv"] == digest(path)
    traces = {}
    for row in read_rows(path):
        traces.setdefault(row["episode_id"], []).append(row)
    baseline = samples(traces.pop("baseline"))
    assert baseline == anchor and list(traces) == list(movie_hashes)
    outcomes = []
    for name, rows in traces.items():
        ram = samples(rows)
        assert ram[FIRST] == anchor[FIRST]
        movie = NATIVE / "candidates" / f"{name}.fm2"
        assert digest(movie) == movie_hashes[name] == run["candidate_sha256"][movie.name]
        trial = next(trial for trial in cfg["trials"] if trial["id"] == name)
        launch = next(edit["frame"] for edit in trial["edits"] if edit["buttons"] == LEFT_B_A)
        assert ram[launch - 1][0x1D] == 0 and ram[launch][0x1D] == 1
        landing = next((f for f in range(launch + 1, LAST + 1) if ram[f][0x1D] == 0), None)
        endpoint = pose(LAST, ram[LAST])
        latch = next((f for f, state in ram.items()
                      if (state[0xE], state[0x75F], state[0x750], state[0x751]) == (3, 3, 34, 0)), None)
        assert endpoint["effective_down"] and (endpoint["warp"], endpoint["camera"]) == (4, 2816)
        outcomes.append(dict(trial=name, movie_sha256=movie_hashes[name], prep=pose(launch - 1, ram[launch - 1]),
                             launch=pose(launch, ram[launch]), landing=pose(landing, ram[landing]) if landing else None,
                             deadline=endpoint, correct_latch=latch,
                             mouth_miss=endpoint["x"] - MOUTH_RIGHT))
    chosen = min(outcomes, key=lambda t: (t["correct_latch"] is None, t["correct_latch"] or LAST,
                                         t["deadline"]["y"] != 128 or t["deadline"]["state"] != 0,
                                         t["deadline"]["x"]))
    result = dict(parent_sha256=PARENT_SHA, archive_trace_sha256=TRACE_SHA, root_ram_sha256=ROOT_SHA,
                  native_trace_sha256=digest(path), native_hashes=run["hashes_sha256"], native_counters=run["counters"],
                  baseline=pose(LAST, baseline[LAST]), baseline_matching_frames=len(baseline),
                  selected=chosen["trial"], trials=outcomes)
    cold = LOCAL / "fceux-selected-001"
    if (cold / "validation.json").exists():
        independent, cold_hash = archive_trace(cold, chosen["movie_sha256"])
        assert independent == samples(traces[chosen["trial"]])
        result["pinned"] = dict(trace_sha256=cold_hash, complete_ram_matches=len(independent),
                                endpoint=pose(LAST, independent[LAST]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("config", "report"))
    args = parser.parse_args()
    cfg, anchor, movie_hashes = setup()
    data = cfg if args.stage == "config" else report(cfg, anchor, movie_hashes)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
