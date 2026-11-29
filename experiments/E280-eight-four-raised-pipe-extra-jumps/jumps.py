#!/usr/bin/env python3
"""Compare long first jumps and fresh second jumps at the stock 8-4 pipe."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E280"
DEADLINE, LAST = 16183, 16186
HOPS = {"long": (16163, "E129-eight-four-raised-side-clearance/three-update-arc", "E129/fceux-three-update-arc-001"),
        "second": (16173, "E119-eight-four-western-pipe-recovery/fast-early-support", "E119/fceux-fast-early-support-001")}
RB, LB, D, RBD = "R.....B.", ".L....B.", "..D.....", "R.D...B."
PROFILES = ((-5, 40, 144), (-4, 30, 96), (-4, 32, 112))
sys.path.insert(0, str(ROOT / "experiments/E155-eight-four-wall-contact-model"))
import screen as wall  # noqa: E402


def read_json(path):
    return json.loads(path.read_text())


def digest(path):
    return wall.horizontal.digest(path)


def movie(name):
    folder, candidate = HOPS[name][1].split("/")
    return ROOT / "experiments" / folder / "candidates" / (candidate + ".fm2")


def trace_samples(path, first, last):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in wall.rows(path)
            if first <= int(row["frame"]) <= last}


def references(name):
    first, _, path = HOPS[name]
    archive = LOCAL / path
    validation = read_json(archive / "validation.json")
    runtime = read_json(ROOT / "toolchain.json")
    trace = archive / "trace.csv"
    assert validation["status"] == "complete" and digest(trace) == validation["trace_sha256"]
    assert validation["hashes"]["movie"] == digest(movie(name))
    assert validation["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    exact = trace_samples(trace, first, LAST)
    assert list(exact) == list(range(first, LAST + 1))
    root = wall.observed(exact[first])
    assert (root.y, root.state, root.previous_a) == ((96 if name == "long" else 64), 0, False)
    assert root.motion[2] >= 25 if name == "long" else root.motion[0] == 13
    assert all(data[0] == 0x62 for data in wall.TILES.values())
    return exact, digest(trace)


def schedules(name, base):
    first = HOPS[name][0]
    stock = tuple(base[first:LAST])
    schedules = {}
    downs = {"d": D, "rbd": RBD}
    if name == "long":
        for hold, down in product(range(7, 21), downs):
            schedules[f"h{hold}-{down}"] = (first + 1, hold, False, downs[down])
    else:
        for launch, hold, brake, down in product(range(16174, 16178), (1, 3, 6), (False, True), downs):
            if brake and launch == first + 1:
                continue
            schedules[f"j{launch}-h{hold}-b{int(brake)}-{down}"] = (launch, hold, brake, downs[down])
    histories = {}
    for label, (launch, hold, brake, down) in schedules.items():
        masks = []
        for f in range(first + 1, LAST + 1):
            if f > DEADLINE:
                pad = D
            elif f == DEADLINE:
                pad = down
            elif name == "long":
                pad = stock[f - first - 1]
            else:
                pad = LB if brake and f == launch - 1 else RB
            masks.append(pad[:7] + ("A" if launch <= f < launch + hold else "."))
        histories[label] = tuple(masks)
    assert len(set(histories.values())) == len(histories) and stock not in histories.values()
    return histories, schedules


def config(name):
    first = HOPS[name][0]
    base = [line.split("|")[2] for line in movie(name).read_text().splitlines() if line.startswith("|")]
    histories, inputs = schedules(name, base)
    trials = []
    for label, masks in histories.items():
        edit, frame = [], first + 1
        for pad, group in groupby(masks):
            length = sum(1 for _ in group)
            edit.append(dict(frame=frame, length=length, buttons=pad))
            frame += length
        trials.append(dict(id=label, edits=edit))
    pipe = dict(id="raised-pipe-entry", kind="diagnostic", start_frame=first + 1, end_frame=LAST,
                when={"0x000e": 3, "0x001d": 0, "0x00ce": 64, "0x0751": 12})
    job = dict(schema_version=2, branch_frame=first, end_frame=LAST, trials=trials,
               milestones=[pipe], references={}, continuations=[],
               trace_windows=[dict(start_frame=first, end_frame=LAST)],
               limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=first + (len(trials) + 2) * (LAST - first)))
    return job, inputs


def observe(frame, ram):
    p = wall.observed(ram)
    return dict(frame=frame, x=p.x / 16, y=p.y, vy=p.vy, force=p.force, fraction=p.fraction,
                state=p.state, raw_speed=p.motion[0], cache=p.motion[2], effective_down=bool(ram[0x0B] & 4),
                engine=ram[0x0E], collision=ram[0x490])


def vertical_arc(y, launch, hold, profile):
    vy, gravity, fall = profile
    force = fraction = 0
    for f in range(launch, DEADLINE + 1):
        if f >= launch + hold or vy >= 0:
            gravity = fall
        carry, fraction = divmod(fraction + force, 256)
        y += vy + carry
        carry, force = divmod(force + gravity, 256)
        vy += carry
        if vy >= 4 and force >= 128:
            vy, force = 4, 0
        head = 16 <= y <= 29 and y % 16 >= 4 and vy < 0
        if head:
            vy = 1
        yield f, (y, vy, force, fraction), head


def screen(name):
    if name == "long":
        cases = ((96, 16164, held, PROFILES[0]) for held in range(7, 21))
    else:
        cases = ((64, launch, held, profile) for launch in range(16174, DEADLINE + 1)
                 for held in range(1, DEADLINE - launch + 2) for profile in PROFILES)
    all_arcs = [list(vertical_arc(*case)) for case in cases]
    possible = [(f, y, vy) for arc in all_arcs for f, (y, vy, _, _), _ in arc if 64 <= y <= 68 and vy >= 0]
    closest = max((y for arc in all_arcs for _, (y, vy, _, _), _ in arc if vy >= 0 and y < 64), default=None)
    return dict(arcs=len(all_arcs), descending_pipe_band=possible, greatest_descending_y_above_pipe_band=closest,
                earliest_head_contact=min((f for arc in all_arcs for f, _, head in arc if head), default=None))


def inspect(name, archive, archive_sha):
    first = HOPS[name][0]
    native = OUT / name
    receipt = read_json(native / "run.json")
    trace = native / "trace.csv"
    assert receipt["status"] == "complete" and receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["hashes_sha256"]["movie"] == digest(movie(name))
    assert receipt["hashes_sha256"]["config"] == digest(OUT / f"{name}.json")
    _, plans = config(name)
    counts = Counter(changed=0, ceiling_contacts=0, validated_vertical=0, early_latches=0)
    leaders = []
    for trial, group in groupby(wall.rows(trace), key=lambda row: row["episode_id"]):
        data = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in group}
        assert list(data) == list(range(first, LAST + 1)) and data[first] == archive[first]
        if trial == "baseline":
            assert data == archive
            continue
        counts["changed"] += 1
        launch, hold, _, _ = plans[trial]
        positions = {f: observe(f, ram) for f, ram in data.items()}
        prior = positions[launch - 1]
        assert prior["state"] == 0 and prior["y"] in (64, 96)
        cache = prior["cache"]
        profile = PROFILES[0 if cache >= 25 else 1 if cache >= 16 else 2]
        first_head = None
        for frame, expected, head in vertical_arc(prior["y"], launch, hold, profile):
            p = positions[frame]
            assert (p["y"], p["vy"], p["force"], p["fraction"]) == expected, (name, trial, frame, p, expected)
            counts["validated_vertical"] += 1
            if head and first_head is None:
                first_head = p
        counts["ceiling_contacts"] += first_head is not None
        entries = [p["frame"] for p in positions.values() if p["engine"] == 3]
        counts["early_latches"] += bool(entries and entries[0] <= DEADLINE)
        pose = positions[DEADLINE]
        leaders.append(dict(trial=trial, launch=prior, deadline=pose, first_latch=entries[0] if entries else None,
                            first_ceiling_contact=first_head))
    assert counts["changed"] == len(plans)
    leaders.sort(key=lambda item: (item["deadline"]["vy"] < 0, abs(64 - item["deadline"]["y"]),
                                   -item["deadline"]["x"], item["trial"]))
    selected = leaders[0]["trial"]
    ceiling = min((p for p in leaders if p["first_ceiling_contact"]),
                  key=lambda p: (p["first_ceiling_contact"]["frame"], p["trial"]), default=None)
    result = dict(counters=receipt["counters"], counts=dict(counts), native_trace_sha256=digest(trace),
                  archive_trace_sha256=archive_sha, leaders=leaders[:2], vertical_bound=screen(name),
                  earliest_ceiling_witness=ceiling,
                  selected_sha256=digest(native / "candidates" / f"{selected}.fm2"))
    return result


def report():
    results = {name: inspect(name, *references(name)) for name in HOPS}
    long = results["long"]
    native = OUT / "long"
    first = HOPS["long"][0]
    pinned = {}
    for label, trial in (("selected", long["leaders"][0]["trial"]),
                         ("ceiling", long["earliest_ceiling_witness"]["trial"])):
        saved = OUT / f"fceux-{label}-001"
        if not (saved / "validation.json").exists():
            continue
        validation = read_json(saved / "validation.json")
        trace = saved / "trace.csv"
        runtime = read_json(ROOT / "toolchain.json")
        assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
        assert validation["hashes"]["movie"] == digest(native / "candidates" / f"{trial}.fm2")
        assert validation["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert validation["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        compared = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in wall.rows(native / "trace.csv")
                    if row["episode_id"] == trial}
        assert compared == trace_samples(trace, first, LAST)
        pinned[label] = dict(trial=trial, matched_ram_frames=len(compared), trace_sha256=digest(trace),
                             movie_sha256=validation["hashes"]["movie"])
    long["pinned"] = pinned
    return dict(source_sha256=digest(ROOT / "external/smb1-disassembly/src/prg.asm"), arms=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("config", "run", "report"))
    parser.add_argument("arm", nargs="?", choices=HOPS)
    args = parser.parse_args()
    if args.action == "report":
        print(json.dumps(report(), indent=2))
        return
    references(args.arm)
    job, _ = config(args.arm)
    data = json.dumps(job, indent=2) + "\n"
    if args.action == "config":
        print(data, end="")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.arm}.json"
    with path.open("x") as stream:
        stream.write(data)
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie(args.arm)),
                    "--config", str(path), "--out", str(OUT / args.arm)], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
