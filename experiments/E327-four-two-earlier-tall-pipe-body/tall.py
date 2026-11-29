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
RB, LB, B = carry.RIGHT, carry.BRAKE, carry.NEUTRAL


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
    return dict(histories=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                live=len(leaders), qualified=[carry.keep_movie(*r) for r in list(distinct.values())[:3]],
                distinct_qualified=len(distinct), best=next((carry.keep_movie(*r) for r in leaders), None))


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
