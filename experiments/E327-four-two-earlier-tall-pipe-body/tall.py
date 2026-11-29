#!/usr/bin/env python3
"""Test stock NES 4-2 controller inputs at the second upstream pipe."""

import argparse
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E327"
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry

carry.OUT = OUT
MOVIE = ROOT / "experiments/E326-four-two-early-near-pipe-rebound/candidates/earlier-ledge.fm2"
PARENT_SHA = "e091d95f3a1f901aa9aedf1c96b8346ee1977656f43cca385c4797822516ac0e"
LEDGE, BODY, EXIT, PACE = 7079, 7102, 7130, 7152
RB, LB, B, BOTH = carry.RIGHT, carry.BRAKE, carry.NEUTRAL, carry.BOTH


def body_schedules():
    for coast, turn in product(range(8), (7095, 7096)):
        changes = [(7081, 7082, LB), (7083, 7086, B), (7095, BODY, B), (turn, turn, LB)]
        if coast:
            changes.append((7088, 7087+coast, B))
        yield f"coast-{coast}-turn-{turn}", carry.route(LEDGE, BODY, [(7082, 5)], changes)


def bodies(play):
    assert carry.digest(MOVIE) == PARENT_SHA
    anchor, trace_hash = carry.pin_samples(MOVIE, LOCAL / "E326/fceux-earlier-ledge-001")
    p = carry.pose(LEDGE, anchor[LEDGE])
    assert (p["x"], p["y"], p["speed"], p["force"], p["camera"], p["facing"]) == (1205.5625, 112, 40, 0, 1093, 1)
    job = carry.job_for(MOVIE, LEDGE, BODY, body_schedules(), ((LEDGE, BODY),))
    data, receipt = carry.batch("body-001", MOVIE, job, play)
    assert receipt["trials"] == 16 and receipt["advances"] <= 8000
    shared = [f for f in anchor if f in data["baseline"]]
    assert all(data["baseline"][f] == anchor[f] for f in shared)
    observed, unique = [], set()
    for name, path in data.items():
        if name == "baseline":
            continue
        for f, ram in path.items():
            if not (carry.live(ram) and f >= 7097 and ram[0x1D] == 0 and ram[0xCE] == 80
                    and carry.camera(ram) <= 1130 and 1242*16 <= carry.x16(ram) < 1250*16):
                continue
            pose = carry.pose(f, ram)
            key = tuple(pose[k] for k in ("frame", "x", "camera", "speed", "force", "facing", "moving"))
            if key not in unique:
                unique.add(key)
                observed.append((name, pose))
            break
    observed.sort(key=lambda r: (r[1]["frame"], -r[1]["x"], r[1]["force"], r[0]))
    selected, names = [], set()
    for qualifies in (lambda q: q["x"] >= 1246 and q["force"] < 48,
                      lambda q: q["x"] >= 1246, lambda q: q["x"] < 1246):
        root = next(((name, pose) for name, pose in observed if name not in names and qualifies(pose)), None)
        if root:
            name, pose = root
            names.add(name)
            selected.append(carry.keep_movie(receipt, name, pose))
    return dict(anchor=p, anchor_trace_sha256=trace_hash, matched=len(shared), histories=receipt["trials"],
                advances=receipt["advances"], distinct_body_supports=len(observed), selected=selected,
                trace_sha256=receipt["trace_sha256"])


def releases(root):
    branch = root["frame"]
    if root["x"] >= 1246:
        for wait, initial, held, next_pad in product(range(3), (B, RB), (1, 3), (B, RB)):
            jump = branch+wait+1
            moves = [(branch+1, jump-1, B), (jump, jump, initial), (jump+1, jump+1, next_pad)]
            name = f"east-{wait}-{int(initial == RB)}-{held}-{int(next_pad == RB)}"
            yield name, carry.route(branch, EXIT, [(jump, held)], moves)
    else:
        for wait, held in product((0, 1), (7, 9)):
            jump = branch+wait+1
            yield f"west-{wait}-{held}", carry.route(branch, EXIT, [(jump, held)], [(branch+1, jump+2, B)])
    for wait, jump in product((6, 8, 10), (0, 7121, 7122, 7123)):
        moves = [(branch+1, branch+wait, B)]
        yield f"below-{wait}-{jump}", carry.route(branch, EXIT, [(jump, 1)] if jump else [], moves)


def projected(pose):
    return pose["x"] + sum(min(40, max(0, pose["speed"]+2*n)) for n in range(1, PACE-pose["frame"]+1))/16


def from_ledge(roots, make_schedules, end):
    schedules, origins = [], {}
    for index, root in enumerate(roots, 1):
        movie = ROOT / root["path"]
        assert carry.digest(movie) == root["sha256"]
        _, lines, indices, _ = carry.fm2.read_movie(movie)
        prefix = tuple(lines[i].split(b"|")[2].decode("ascii").replace(" ", ".")
                       for i in indices[LEDGE:root["frame"]])
        for name, tail in make_schedules(root):
            label = f"root-{index}-{name}"
            schedules.append((label, prefix + tail))
            origins[label] = root
    return carry.job_for(MOVIE, LEDGE, end, schedules, ((LEDGE, end),)), origins


def release(body, play):
    if not body["selected"]:
        return dict(qualified=[], distinct_qualified=0, best=None)
    job, originals = from_ledge(body["selected"], releases, EXIT)
    data, receipt = carry.batch("release-001", MOVIE, job, play)
    assert receipt["trials"] <= 112 and receipt["advances"] <= 15_000
    finalists, leaders = [], []
    for name, rows in data.items():
        if name == "baseline":
            continue
        root = originals[name]
        branch = root["frame"]
        assert all(root[k] == v for k, v in carry.pose(branch, rows[branch]).items())
        if not carry.live(rows[EXIT]):
            continue
        leaders.append((receipt, name, carry.pose(EXIT, rows[EXIT])))
        for frame, ram in rows.items():
            if frame <= branch or not carry.live(ram) or ram[0x1D] != 0:
                continue
            p = carry.pose(frame, ram)
            if p["separation"] >= 132 and projected(p) >= 1336.625 and p["destination"] == [47, 0]:
                finalists.append((receipt, name, p))
    finalists.sort(key=lambda r: (-r[2]["speed"], -r[2]["timer"], -projected(r[2]), r[2]["frame"], r[1]))
    distinct = {}
    for r in finalists:
        p = r[2]
        distinct.setdefault((p["frame"], p["x"], p["y"], p["speed"], p["force"], p["camera"]), r)
    leaders.sort(key=lambda r: (r[2]["separation"] < 132, -r[2]["x"], -r[2]["separation"], r[1]))
    under_plant = "root-1-below-10-0"
    failed = data.get(under_plant)
    witness = None if failed is None else carry.keep_movie(
        receipt, under_plant, {"plant_contact": carry.pose(7127, failed[7127]), "last_safe": carry.pose(7126, failed[7126])}
    )
    return dict(histories=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                live=len(leaders), qualified=[carry.keep_movie(*r) for r in list(distinct.values())[:3]],
                distinct_qualified=len(distinct), best=next((carry.keep_movie(*r) for r in leaders), None),
                early_under_plant=witness)


def ground_schedules(root):
    branch = root["frame"]
    for wait, run, both in product(range(11), (8, 10, 11, 12, 13, 14), (2, 4, 6)):
        phase = branch+wait+run+1
        changes = [(branch+1, branch+wait, B), (phase, phase+both-1, BOTH)]
        yield f"ground-{wait}-{run}-{both}", carry.route(branch, 7132, changes=changes)


def grounds(body, play):
    pool = [p for p in body["selected"] if p["x"] >= 1246]
    if not pool:
        return dict(histories=0, qualified=[], best=None)
    job, origins = from_ledge(pool, ground_schedules, 7132)
    data, receipt = carry.batch("ground-001", MOVIE, job, play)
    assert receipt["trials"] <= 396 and receipt["advances"] <= 30_000
    checked, leaders, exits, ready = [], [], [], {}
    for name, rows in data.items():
        if name == "baseline":
            continue
        root = origins[name]
        assert all(root[k] == v for k, v in carry.pose(root["frame"], rows[root["frame"]]).items())
        samples = [carry.pose(f, b) for f, b in rows.items() if f > root["frame"] and carry.live(b)]
        first_clear = next((p for p in samples if p["x"] >= 1267), None)
        if first_clear:
            checked.append((name, first_clear))
        if not samples:
            continue
        safe = samples[-1]
        leaders.append((name, {"last_live": safe, "first_clear": first_clear}))
        if safe["frame"] != 7132:
            continue
        exits.append((name, safe))
        for p in samples:
            if p["state"] != 0 or p["x"] < 1267 or p["separation"] < 132 or p["destination"] != [47, 0]:
                continue
            if projected(p) >= 1336.625:
                ready.setdefault((p["frame"], p["x"], p["camera"], p["speed"], p["force"]), (name, p))
    choices = sorted(ready.values(), key=lambda r: (-r[1]["speed"], -r[1]["timer"], -projected(r[1]), r[0]))
    leaders.sort(key=lambda r: (r[1]["last_live"]["frame"] < 7132, r[1]["last_live"]["separation"] < 132,
                                -r[1]["last_live"]["x"], -r[1]["last_live"]["frame"], r[0]))
    first = min(checked, key=lambda r: (r[1]["frame"], -r[1]["x"], r[0]), default=None)
    widest = max(exits, key=lambda r: (r[1]["separation"], r[1]["x"]), default=None)
    return dict(histories=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                live_at_7132=len(exits), clears_plant=len(checked), qualified_count=len(choices),
                qualified=[carry.keep_movie(receipt, name, p) for name, p in choices[:3]],
                first_clear=carry.keep_movie(receipt, *first) if first else None,
                widest=carry.keep_movie(receipt, *widest) if widest else None,
                best=carry.keep_movie(receipt, *leaders[0]) if leaders else None)


def carry_schedules(root):
    branch, speed = root["frame"], root["speed"]
    yield "run", carry.route(branch, PACE)
    for delay, held, prep in product(range(1, 4), (2, 5), (False, True)):
        if prep and (delay == 1 or speed < 25):
            continue
        frame = branch+delay
        changes = [(frame-1, frame-1, LB)] if prep else ()
        yield f"hop-{delay}-{held}-{int(prep)}", carry.route(branch, PACE, [(frame, held)], changes)


def continue_route(released, play):
    if not released["qualified"]:
        return dict(histories=0, ready=0, best=None)
    job, originals = from_ledge(released["qualified"], carry_schedules, PACE)
    data, receipt = carry.batch("carry-001", MOVIE, job, play)
    assert receipt["trials"] <= 39 and receipt["advances"] <= 12_000
    leaders = []
    for name, rows in data.items():
        if name == "baseline":
            continue
        root = originals[name]
        branch = root["frame"]
        assert all(root[k] == v for k, v in carry.pose(branch, rows[branch]).items())
        if carry.live(rows[PACE]):
            p = carry.pose(PACE, rows[PACE])
            p["ready"] = p["x"] >= 1336.625 and p["separation"] >= 132 and p["destination"] == [47, 0]
            leaders.append((receipt, name, p))
    leaders.sort(key=lambda r: (not r[2]["ready"], r[2]["separation"] < 132, -r[2]["x"], r[1]))
    return dict(histories=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                best=next((carry.keep_movie(*r) for r in leaders), None),
                ready=sum(p["ready"] for _, _, p in leaders))


def pin(witness, name, play):
    if witness is None:
        return None
    source = ROOT / witness["path"]
    assert carry.digest(source) == witness["sha256"]
    source_rows = {f: b for label, f, b in carry.observed(source.parents[1]) if label == source.stem}
    target = HERE / "candidates" / f"{name}.fm2"
    folder = OUT / f"fceux-{name}-001"
    if play:
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            target.write_bytes(source.read_bytes())
        if not folder.exists():
            worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
            env = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(worker), "--movie", str(target), "--out", str(folder),
                            "--start", str(min(source_rows)), "--end", str(max(source_rows))], cwd=ROOT, env=env,
                           check=True, stdout=sys.stderr)
    assert carry.digest(target) == witness["sha256"]
    rows, trace_sha256 = carry.pin_samples(target, folder)
    assert rows == source_rows
    return dict(movie=target.name, sha256=witness["sha256"], trace_sha256=trace_sha256, matched=len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "pin", "report"))
    stage = parser.parse_args().stage
    body = bodies(stage == "scout")
    released = release(body, stage == "scout")
    ground = grounds(body, stage == "scout")
    candidates = {"qualified": (ground["qualified"] + released["qualified"])[:3]}
    tail = continue_route(candidates, stage == "scout")
    pinned = {}
    if stage != "scout" and body["selected"]:
        pinned["body"] = pin(body["selected"][0], "early-body", stage == "pin")
        witness = ground.get("best") if ground.get("live_at_7132") else released["early_under_plant"]
        if tail["ready"]:
            witness = tail["best"]
        pinned["release"] = pin(witness, "under-plant", stage == "pin")
    print(json.dumps(dict(body=body, release=released, ground=ground, carry=tail, pinned=pinned),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
