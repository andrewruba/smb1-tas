#!/usr/bin/env python3
"""Observe the lower foot and body support at the second 4-2 pipe."""

import argparse
import csv
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry

carry.OUT = LOCAL / "E328"
E326 = ROOT / "experiments/E326-four-two-early-near-pipe-rebound"
MOVIE = E326 / "candidates/earlier-ledge.fm2"
MOVIE_SHA = "e091d95f3a1f901aa9aedf1c96b8346ee1977656f43cca385c4797822516ac0e"
START, SCOUT, RECOVER, PACE = 7079, 7094, 7109, 7152
B, LB, RB, LRB = carry.NEUTRAL, carry.BRAKE, carry.RIGHT, carry.BOTH
PREDICTED = "predicted-deep"
SHALLOW = "e327-shallow-control"


def approach(jump, held, launch, brake, duration, restart, last):
    changes = [(jump, jump, launch), (brake, brake + duration - 1, LB),
               (brake + duration, restart - 1, B), (7092, 7092, last)]
    return carry.route(START, SCOUT, [(jump, held)], changes)


def approaches():
    yield PREDICTED, approach(7080, 1, B, 7081, 1, 7091, B)
    shallow = [(7081, 7082, LB), (7083, 7086, B), (7088, 7093, B)]
    yield SHALLOW, carry.route(START, SCOUT, [(7082, 5)], shallow)
    for jump, held, launch, brake, duration, restart, last in product(
            (7080, 7081, 7082), (1, 2, 3), (B, RB), (7081, 7082, 7083, 7084),
            (1, 2), (7087, 7089, 7091), (B, RB)):
        name = f"deep-{jump}-{held}-{int(launch == RB)}-{brake}-{duration}-{restart}-{int(last == RB)}"
        yield name, approach(jump, held, launch, brake, duration, restart, last)


def controls():
    assert carry.digest(MOVIE) == MOVIE_SHA
    pinned, sha = carry.pin_samples(MOVIE, LOCAL / "E326/fceux-earlier-ledge-001")
    anchor = carry.pose(START, pinned[START])
    assert (anchor["x"], anchor["y"], anchor["speed"], anchor["force"], anchor["camera"]) == (
        1205.5625, 112, 40, 0, 1093)
    assert pinned[START][0x700] == 40
    shallow_dir = LOCAL / "E327/body-001"
    receipt = carry.load(shallow_dir / "run.json")
    assert receipt["status"] == "complete" and receipt["hashes_sha256"]["movie"] == MOVIE_SHA
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(shallow_dir / "trace.csv")
    shallow = {frame: ram for episode, frame, ram in carry.observed(shallow_dir)
               if episode == "coast-6-turn-7095" and START <= frame <= SCOUT}
    assert list(shallow) == list(range(START, SCOUT + 1))
    return pinned, shallow, dict(anchor=anchor, parent_sha256=MOVIE_SHA, pinned_trace_sha256=sha,
                                 shallow_trace_sha256=receipt["outputs_sha256"]["trace.csv"])


def pose(frame, ram):
    return dict(carry.pose(frame, ram), cached=ram[0x700], vertical_fraction=ram[0x433],
                vertical_position_fraction=ram[0x416], plant_y=ram[0xD0], plant_timer=ram[0x78B])


def west_foot(previous, current):
    return (carry.live(current) and 85 <= current[0xCE] <= 95
            and 1236 * 16 <= carry.x16(current) < 1237 * 16
            and carry.x16(previous) < 1235 * 16 and current[0x45] == 1
            and current[0x57] == 0 and current[0x785] == 16 and current[0x490] & 3 == 2)


def scout(pinned, shallow, play):
    job = carry.job_for(MOVIE, START, SCOUT, approaches(), ((START, SCOUT),))
    data, receipt = carry.batch("deep-scout-001", MOVIE, job, play)
    assert receipt["trials"] <= 865 and receipt["advances"] <= 24_000
    shared = pinned.keys() & data["baseline"].keys()
    assert all(data["baseline"][frame] == pinned[frame] for frame in shared)
    assert data[SHALLOW] == shallow
    distinct = {}
    histories = 0
    for name, rows in data.items():
        if name in ("baseline", SHALLOW):
            continue
        for frame in range(START + 1, SCOUT + 1):
            if west_foot(rows[frame - 1], rows[frame]):
                p = pose(frame, rows[frame])
                key = tuple(p[k] for k in ("frame", "x", "y", "camera", "force", "cached", "facing",
                                            "y_speed", "vertical_fraction", "vertical_position_fraction"))
                distinct.setdefault(key, (name, p))
                histories += 1
                break
    ranked = sorted(distinct.values(), key=lambda entry: (
        entry[0] != PREDICTED, entry[1]["y"], entry[1]["y_speed"], -entry[1]["x"],
        entry[1]["force"], entry[0]))
    selected = [carry.keep_movie(receipt, name, p) for name, p in ranked[:4]]
    return dict(histories=receipt["trials"], advances=receipt["advances"], matched=len(shared),
                shallow_matched=len(shallow), deep_histories=histories, distinct_contacts=len(distinct),
                selected=selected, trace_sha256=receipt["trace_sha256"],
                predicted=[pose(f, data[PREDICTED][f]) for f in range(7090, SCOUT + 1)])


def recoveries(contacts):
    for index, contact in enumerate(contacts, 1):
        movie = ROOT / contact["path"]
        assert carry.digest(movie) == contact["sha256"]
        _, lines, indices, _ = carry.fm2.read_movie(movie)
        end = contact["frame"]
        prefix = tuple(lines[i].split(b"|")[2].decode("ascii").replace(" ", ".")
                       for i in indices[START:end])
        for first, second in product(range(4), repeat=2):
            masks = B, LB, RB, LRB
            yield f"root-{index}-{first}-{second}", prefix + (masks[first], masks[second]) + (B,) * (RECOVER - end - 2)


def relax(p):
    return p["x"] + sum(max(0, min(40, p["speed"] + 2 * step))
                        for step in range(1, PACE - p["frame"] + 1)) / 16


def recover(scouted, play):
    contacts = scouted["selected"]
    if not contacts:
        return dict(histories=0, low_supports=0, east_supports=0, qualified=0, selected=None)
    job = carry.job_for(MOVIE, START, RECOVER, recoveries(contacts), ((START, RECOVER),))
    data, receipt = carry.batch("deep-recover-001", MOVIE, job, play)
    assert receipt["trials"] <= 64 and receipt["advances"] <= 12_000
    leaders = []
    low_supports, east_supports, qualified = 0, 0, 0
    for name, rows in data.items():
        if name == "baseline":
            continue
        root = contacts[int(name.split("-")[1]) - 1]
        begin = root["frame"]
        assert all(root[k] == v for k, v in pose(begin, rows[begin]).items())
        live = [pose(f, rows[f]) for f in range(begin + 1, RECOVER + 1) if carry.live(rows[f])]
        corrections = [p for p in live if p["timer"] == 16 and p["speed"] == 0 and p["moving"] == 2
                       and 0 < carry.x16(rows[p["frame"]]) - carry.x16(rows[p["frame"] - 1]) <= 16]
        supports = [p for p in live if p["y"] == 96 and p["state"] == 0]
        east = [p for p in supports if 1246 <= p["x"] < 1280 and p["destination"] == [47, 0]]
        possible = [p for p in east if relax(p) >= 1336.625]
        low_supports += bool(supports)
        east_supports += bool(east)
        qualified += bool(possible)
        best = max(possible or east or supports or live, key=lambda p: (p["x"], -p["frame"]))
        key = (bool(possible), bool(east), bool(supports), len(corrections), best["x"], -best["frame"])
        leaders.append((key, name, dict(root=root, east_corrections=corrections, best=best,
                                         first_low_support=next(iter(supports), None), relaxed_7152=relax(best))))
    _, name, notes = max(leaders, key=lambda entry: entry[0])
    return dict(histories=receipt["trials"], advances=receipt["advances"], low_supports=low_supports,
                east_supports=east_supports, qualified=qualified,
                selected=carry.keep_movie(receipt, name, notes), trace_sha256=receipt["trace_sha256"])


def pin(recovered, play):
    witness = recovered["selected"]
    if witness is None:
        return None
    source = ROOT / witness["path"]
    assert carry.digest(source) == witness["sha256"]
    native = {f: b for name, f, b in carry.observed(source.parents[1]) if name == source.stem}
    assert list(native) == list(range(START, RECOVER + 1))
    movie = HERE / "candidates/deep-foot.fm2"
    folder = carry.OUT / "fceux-deep-foot-001"
    if play:
        movie.parent.mkdir(exist_ok=True)
        if not movie.exists():
            movie.write_bytes(source.read_bytes())
        if not folder.exists():
            worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
            env = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(worker), "--movie", str(movie), "--out", str(folder),
                            "--start", str(START), "--end", str(RECOVER)], cwd=ROOT, env=env, check=True,
                           stdout=sys.stderr)
    assert carry.digest(movie) == witness["sha256"]
    pinned, trace_hash = carry.pin_samples(movie, folder)
    assert pinned == native
    hooks = folder / "hooks.csv"
    with hooks.open(newline="") as stream:
        sample = [row for row in csv.DictReader(stream) if row["site"] == "foot_check"
                  and 7092 <= int(row["frame"]) <= 7096]
    feet = [(int(row["frame"]), int(row["cpu_a"]), int(row["s0"]), int(row["s1"]), int(row["s4"]))
            for row in sample]
    return dict(movie=movie.name, sha256=witness["sha256"], matched=len(native), trace_sha256=trace_hash,
                foot_checks=feet, hooks_sha256=carry.digest(hooks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "pin", "report"))
    stage = parser.parse_args().stage
    pinned, shallow, result = controls()
    if stage != "check":
        result["scout"] = scout(pinned, shallow, stage == "run")
        result["recovery"] = recover(result["scout"], stage == "run")
    if stage in ("pin", "report"):
        result["verification"] = pin(result["recovery"], stage == "pin")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
