#!/usr/bin/env python3
"""Check short controller turns from two archived SMB1 8-4 floor poses."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E247-eight-four-earlier-opposed-jump"))
import prepare


water = prepare.water
scout = water.scout
OUT = ROOT / "local/experiments/E250"
E066 = ROOT / "experiments/E066-pipe-top-turn/candidates"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
BRANCH, END = 16506, 16725
SHORT = tuple((launch, 1, 20, range(16)) for launch in (16508, 16509, 16510))
ARCS = (*SHORT, (16508, 2, 22, range(16)), (16507, 1, 23, range(16, 25)))
MOVIE_HASH = {
    "e066": "5d596dd644e9506420842b08714b60bcae4b85a8bbddf4b629f2fac8e3ee3a19",
    "e185": "893d684e0232fbe0f33b122ed1e5794a2d69f3a4d5468fe7717ae4822a41c006",
}
RAM_HASH = {
    "e066": "93a72b3dad67afc4c5372ff5bb4640789f17e75923bf7a585498cb9085b80e0f",
    "e185": "56b739da4940a1dc325741b4e7ab54e66fca64ba74418a8edbe4c06c1740a795",
}


def save(path, payload):
    with path.open("x") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")


def movie(seed):
    if seed == "e066":
        path = E066 / "late-water-repair.fm2"
    else:
        path = OUT / "e185-reconstructed.fm2"
        if not path.exists():
            parent = E066 / "early-floor-turn.fm2"
            assert scout.digest(parent) == "393d5a2a82f14efc33b834c4f7dec700986460cacde1f95423bbc12bff7782a2"
            rows = parent.read_bytes().splitlines(keepends=True)
            first = next(i for i, row in enumerate(rows) if row.startswith(b"|"))
            coast = dict.fromkeys((*range(16481, 16486), 16495), b"......B.")
            left = dict.fromkeys(range(16492, 16495), b".L....B.")
            for frame, pad in (coast | left).items():
                i = first + frame - 1
                fields = rows[i].split(b"|")
                fields[2] = pad
                rows[i] = b"|".join(fields)
            path.write_bytes(b"".join(rows))
    assert scout.digest(path) == MOVIE_HASH[seed], path
    return path


def capture(path, out, start, end):
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(path), "--out", str(out),
                    "--start", str(start), "--end", str(end)], cwd=ROOT, check=True)


def captured(folder, movie_path):
    report = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == scout.digest(trace)
    assert report["hashes"]["movie"] == scout.digest(movie_path)
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in scout.read_rows(trace)}


def anchor(seed):
    rows = captured(OUT / f"{seed}-anchor-001", movie(seed))
    ram = rows[BRANCH]
    assert sha256(ram).hexdigest() == RAM_HASH[seed]
    floor, camera = water.wall.observed(ram), scout.camera_x(ram)
    x, force = (3454.3125, 128) if seed == "e066" else (3454.25, 208)
    assert floor.x == x * 16 and floor.y == 128 and floor.state == 0
    assert floor.motion[:5] == (16, force, 16, 2, 1)
    assert camera == 3342 and ram[0x490] == 255 and floor.sides == 3 and not floor.previous_a
    assert rows[BRANCH - 1][0x1D] != 0 and scout.x_ticks(rows[16508]) == 3456 * 16
    return floor, camera


def modeled_floor(row):
    state = tuple(row[key] for key in ("raw", "force", "cache", "facing", "moving", "running", "timer"))
    return water.wall.Pose(int(row["x"] * 16), 128, state, 0, 0, 0, 0, 112, 112, False, 3)


def screen(seed, shifted):
    ground, camera = anchor(seed)
    initial = [prepare.group(ground, camera, launch, shifted, first=BRANCH) for launch, *_ in SHORT]
    groups = [dict(id=f"j{launch}-h{hold}", hold=hold, cache=[cache.start, cache.stop - 1],
                   **prepare.group(ground, camera, launch, shifted, first=BRANCH, hold=hold,
                                   flight=flight, cache_range=cache, cut=3460 * 16))
              for launch, hold, flight, cache in ARCS]
    starts = {modeled_floor(row): f"{group['id']}-r{i}"
              for group in groups for i, row in enumerate(group["leaders"], 1)}
    returns = water.screen((seed, prepare.READY, starts))
    for group in (*initial, *groups, returns):
        print(seed, {key: value for key, value in group.items() if key != "leaders"}, flush=True)
    return dict(initial=initial, groups=groups, independent_return=returns)


def policies(result, shifted):
    paths, expected = {}, {}
    for group in result["groups"]:
        for i, row in enumerate(group["leaders"], 1):
            name = f"{group['id']}-r{i}"
            path = dict(enumerate(row["pads"], BRANCH + 1))
            paths[name] = path | shifted
            expected[name] = row, row["projected"]
    for i, row in enumerate(result["independent_return"]["leaders"], 1):
        name = f"return-{i}"
        prefix = {frame: raw for frame, raw in paths[row["seed"]].items() if frame <= prepare.READY}
        paths[name] = prefix | dict(enumerate(row["pads"], prepare.READY + 1))
        expected[name] = expected[row["seed"]][0], row
    for path in paths.values():
        path.update(dict.fromkeys(range(max(path) + 1, 16551), 4))
    return paths, expected


def replay(seed, result, shifted):
    folder = OUT / seed
    folder.mkdir(exist_ok=True)
    paths, _ = policies(result, shifted)
    if not paths:
        return
    job = scout.config(list(paths.items()), False)
    job["branch_frame"] = BRANCH
    job["limits"]["max_emulated_frames"] = BRANCH + (len(paths) + 2) * (END - BRANCH)
    job["trace_windows"] = [dict(start_frame=16527, end_frame=16550)]
    job["milestones"].insert(0, scout.marker("selected-water", BRANCH + 1, 16531,
                                             {**scout.CASTLE, "0x000e": 8}))
    config = folder / "replay.json"
    save(config, job)
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie(seed)),
                    "--config", str(config), "--out", str(folder / "native-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def findings(seed, result, shifted):
    _, expected = policies(result, shifted)
    if not expected:
        return []
    points = {}
    for row in water.replay_rows(OUT / seed, "trace.csv"):
        name, frame = row["episode_id"], int(row["frame"])
        if name in expected and frame in (prepare.READY, expected[name][1]["frame"]):
            points[name, frame] = scout.point(row)
    milestones = {}
    for row in water.replay_rows(OUT / seed, "milestones.csv"):
        milestones.setdefault(row["episode_id"], {})[row["milestone_id"]] = int(row["frame"])
    actual = []
    for name, (floor, end) in expected.items():
        start, finish = points[name, prepare.READY], points[name, end["frame"]]
        assert (start["state"], start["y"], start["destination"]) == (0, 128, [2, 0]), start
        assert (start["x"], start["speed"], start["force"], start["facing"]) == (
            floor["x"], floor["raw"], floor["force"], floor["facing"]), start
        assert (finish["x"], finish["y"]) == (end["x"], end["y"]), (finish, end)
        timing = milestones.get(name, {})
        assert (timing.get("entry") == end["frame"]) == (end.get("latch") or end.get("pipe", False))
        actual.append(dict(id=name, floor=start, return_point=finish, milestones=timing))
    return actual


def best_witness(actual):
    return min(actual, key=lambda row: (row["milestones"].get("water", END),
                                       row["milestones"].get("entry", END),
                                       row["return_point"]["y"] != 80, row["return_point"]["x"],
                                       row["floor"]["x"]))


def pin(seed, actual, *, run):
    witness = best_witness(actual)
    trial = witness["id"]
    movie_path = OUT / seed / "native-001" / "candidates" / f"{trial}.fm2"
    folder = OUT / f"{seed}-witness-001"
    if run and not folder.exists():
        capture(movie_path, folder, 16527, 16550)
    pinned = captured(folder, movie_path)
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
              for row in water.replay_rows(OUT / seed, "trace.csv") if row["episode_id"] == trial}
    assert pinned == native and len(pinned) == 24
    digest = scout.digest(movie_path)
    retained = Path(__file__).with_name("candidates") / f"{seed}-closest.fm2"
    if retained.exists():
        assert scout.digest(retained) == digest
    return dict(**witness, movie_sha256=digest,
                trace_sha256=scout.digest(folder / "trace.csv"), matched_ram_frames=len(pinned))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("anchors", "screen", "replay", "pin", "report"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == "anchors":
        for seed in MOVIE_HASH:
            folder = OUT / f"{seed}-anchor-001"
            if not folder.exists():
                capture(movie(seed), folder, 16503, 16511)
            print(seed, anchor(seed))
        return
    shifted = prepare.shifted_inputs()
    model = OUT / "expanded-model.json"
    if args.action == "screen":
        prepare.checks()
        save(model, {seed: screen(seed, shifted) for seed in MOVIE_HASH})
        return
    result = json.loads(model.read_text())
    if args.action == "replay":
        for seed, evidence in result.items():
            replay(seed, evidence, shifted)
        return
    report = {}
    for seed, evidence in result.items():
        actual = findings(seed, evidence, shifted)
        witness = pin(seed, actual, run=args.action == "pin") if actual else None
        report[seed] = dict(
            parent_movie_sha256=MOVIE_HASH[seed], branch_ram_sha256=RAM_HASH[seed],
            initial=[{key: value for key, value in row.items() if key != "leaders"} for row in evidence["initial"]],
            groups=[{key: value for key, value in row.items() if key != "leaders"} for row in evidence["groups"]],
            independent_return=evidence["independent_return"], native_count=len(actual),
            native_selections=[list(pair) for pair in sorted((row["id"], row["milestones"]["selected-water"])
                                                            for row in actual)],
            entries=[row["milestones"]["entry"] for row in actual if "entry" in row["milestones"]],
            water=[row["milestones"]["water"] for row in actual if "water" in row["milestones"]], verified=witness,
        )
    if args.action == "report":
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
