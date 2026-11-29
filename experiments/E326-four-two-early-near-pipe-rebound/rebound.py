#!/usr/bin/env python3
"""Test an early jump off the first pipe in stock NES World 4-2."""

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
OUT = LOCAL / "E326"
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry

carry.OUT = OUT
PARENT = ROOT / "experiments/E130-four-two-shelf-descent/candidates/fast-far-floor.fm2"
OLD_BATCH = LOCAL / "E136/near-001"
OLD_NAME = "j7039-a08-pre0"
START, LAND, LEDGE, SOURCE_PACE = 7038, 7060, 7090, 7152
LEFT, RIGHT, BOTH, COAST = carry.BRAKE, carry.RIGHT, carry.BOTH, carry.NEUTRAL


def controls():
    parent, pinned = carry.pin_samples(PARENT, LOCAL / "E130/fceux-fast-far-floor-001")
    assert (carry.x16(parent[START]), parent[START][0xCE], parent[START][0x57],
            parent[START][0x700], parent[START][0x705], carry.camera(parent[START])) == (17649, 176, 40, 40, 124, 991)
    movie = OLD_BATCH / "candidates" / f"{OLD_NAME}.fm2"
    receipt = carry.load(OLD_BATCH / "run.json")
    trace = OLD_BATCH / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(PARENT)
    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    assert carry.digest(trace) == receipt["outputs_sha256"][trace.name]
    older = {f: b for name, f, b in carry.observed(OLD_BATCH) if name == OLD_NAME and f <= LAND}
    assert (carry.x16(older[7056]), older[7056][0xCE], older[7056][0x57], older[7056][0x1D]) == (18369, 128, 40, 0)
    assert older[7057][0x0E] == 11 and older[7056][0x09] % 2 == 1 and older[7057][0x09] % 2 == 0
    return parent, older, dict(parent_trace=pinned, inherited_trace=carry.digest(trace),
                               original_lip=carry.pose(7056, older[7056]),
                               original_plant_contact=carry.pose(7057, older[7057]))


def land_schedules():
    for start, held in product(range(7039, 7042), range(7, 12)):
        yield f"straight-{start}-{held}", carry.route(START, LAND, [(start, held)])
        for brake, length, mask in product((7048, 7050, 7052, 7054), range(1, 6), (LEFT, BOTH)):
            name = f"land-{start}-{held}-{brake}-{length}-{int(mask == BOTH)}"
            yield name, carry.route(START, LAND, [(start, held)], [(brake, brake+length-1, mask)])


def early_root(ram):
    if not (carry.live(ram) and ram[0x1D] == 0 and ram[0xCE] == 128
            and ram[0x57] >= 25 and not ram[0x57] & 128 and not ram[0x6FC] & 128):
        return False
    x = carry.x16(ram)
    if not 1140*16 <= x < 1150*16:
        return False
    # Grant the largest one-update brake before an even game-counter collision.
    return (ram[0x09] & 1) == 0 or x + ram[0x57] - 2 < 1150*16


def land(parent, original, play):
    job = carry.job_for(PARENT, START, LAND, land_schedules(), ((START, START), (7053, LAND)))
    data, receipt = carry.batch("landing-001", PARENT, job, play)
    assert receipt["trials"] <= 615 and receipt["advances"] <= 22_000
    assert all(parent[f] == data["baseline"][f] for f in parent.keys() & data["baseline"].keys())
    assert all(data["straight-7039-8"][f] == ram for f, ram in original.items())
    observed = {}
    for name, rows in data.items():
        if name == "baseline":
            continue
        root = next(((f, b) for f, b in rows.items() if early_root(b)), None)
        if root:
            f, ram = root
            p = carry.pose(f, ram)
            key = (f, p["x"], p["speed"], p["force"], p["facing"], p["camera"])
            observed.setdefault(key, (name, p))
    sorted_roots = sorted(observed.values(), key=lambda r: (r[1]["frame"], -r[1]["x"], -r[1]["speed"], r[0]))
    selected, distinct_geometry = [], set()
    for name, pose in sorted_roots:
        key = (pose["frame"], pose["x"], pose["speed"])
        if key in distinct_geometry:
            continue
        distinct_geometry.add(key)
        selected.append(carry.keep_movie(receipt, name, pose))
        if len(selected) == 4:
            break
    return dict(trials=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                distinct_roots=len(observed), selected=selected)


def jump_schedules(branch):
    brakes = (None, (7071, 7074, LEFT), (7071, 7074, BOTH), (7074, 7077, LEFT))
    for held, initial, braking in product((1, 2, 3, 4, 5, 7, 9, 11, 13, 16, 19, 22),
                                          (RIGHT, LEFT, BOTH, COAST), range(len(brakes))):
        changes = [(branch+1, branch+1, initial)]
        if braking:
            changes.append(brakes[braking])
        name = f"rebound-{held}-{(RIGHT, LEFT, BOTH, COAST).index(initial)}-{braking}"
        yield name, carry.route(branch, LEDGE, [(branch+1, held)], changes)


def projection(pose):
    speed = max(0, pose["speed"])
    motion = sum(max(16, min(40, speed+2*n)) for n in range(1, SOURCE_PACE-pose["frame"]+1))
    return pose["x"] + motion/16


def inspect(rows):
    surviving = [(f, b) for f, b in rows.items() if carry.live(b)]
    passed = next((carry.pose(f, b) for f, b in surviving if carry.x16(b) >= 1171*16), None)
    if passed is None:
        return None
    floor = next((carry.pose(f, b) for f, b in surviving if b[0xCE] == 112 and b[0x1D] == 0
                  and 1204*16 <= carry.x16(b) < 1240*16), None)
    contacts = [carry.pose(f, b) for f, b in surviving if 117 <= b[0xCE] <= 131 and b[0x785] == 16
                and b[0x57] == 0 and 1202*16 <= carry.x16(b) < 1240*16]
    contact = max(contacts, key=projection, default=None)
    upper = projection(contact) if contact else None
    endpoint = carry.pose(LEDGE, rows[LEDGE])
    return dict(plant_pass=passed, ledge_floor=floor, contact=contact, relaxed_7152=upper,
                qualifies=contact is not None and contact["frame"] <= 7089 and upper >= 1336.625,
                endpoint=endpoint)


def rebounds(landed, play):
    batches, leaders = [], []
    for index, root in enumerate(landed["selected"], 1):
        movie = ROOT / root["path"]
        assert carry.digest(movie) == root["sha256"]
        branch = root["frame"]
        job = carry.job_for(movie, branch, LEDGE, jump_schedules(branch), ((branch, LEDGE),))
        data, receipt = carry.batch(f"rebound-{index:02d}", movie, job, play)
        ref = carry.pose(branch, data["baseline"][branch])
        assert all(root[k] == v for k, v in ref.items())
        outcomes = [(name, inspect(rows)) for name, rows in data.items() if name != "baseline"]
        outcomes = [(name, out) for name, out in outcomes if out is not None]
        leaders.extend((receipt, name, out) for name, out in outcomes)
        batches.append(dict(root=root["path"], trials=receipt["trials"], advances=receipt["advances"],
                            trace_sha256=receipt["trace_sha256"], clears_plant=len(outcomes),
                            with_ledge_support=sum(out["ledge_floor"] is not None for _, out in outcomes),
                            earlier_contacts=sum(out["contact"] is not None and out["contact"]["frame"] <= 7089
                                                 for _, out in outcomes)))
    assert sum(b["trials"] for b in batches) <= 768 and sum(b["advances"] for b in batches) <= 70_000
    leaders.sort(key=lambda r: (not r[2]["qualifies"], -(r[2]["relaxed_7152"] or 0),
                                (r[2]["ledge_floor"] or {}).get("frame", 9999),
                                -r[2]["endpoint"]["x"], r[1]))
    best = next((carry.keep_movie(*entry) for entry in leaders), None)
    qualified = {}
    for receipt, name, out in leaders:
        if out["qualifies"]:
            c = out["contact"]
            qualified.setdefault((c["frame"], c["x"], c["force"], c["camera"]), (receipt, name, out))
    first_ledge = min((r for r in leaders if r[2]["ledge_floor"]),
                      key=lambda r: (r[2]["ledge_floor"]["frame"], -r[2]["ledge_floor"]["speed"],
                                     -r[2]["ledge_floor"]["x"], r[1]), default=None)
    return dict(batches=batches, best=best, qualified=[carry.keep_movie(*v) for v in list(qualified.values())[:2]],
                distinct_qualified=len(qualified), first_ledge=carry.keep_movie(*first_ledge) if first_ledge else None)


def recovery_schedules(branch):
    turns = ((0, COAST), (1, LEFT), (2, LEFT), (1, BOTH), (2, BOTH))
    jumps = [(0, 0), *product((7102, 7106, 7110), (8, 16, 24))]
    for index, ((duration, direction), restart, (jump, held)) in enumerate(product(turns, (4, 6, 8), jumps)):
        changes = [(branch+1, branch+restart-1, COAST)]
        if duration:
            changes.append((branch+1, branch+duration, direction))
        yield f"recover-{index:03d}", carry.route(branch, SOURCE_PACE, [(jump, held)] if jump else [], changes)


def recover(rebounds, play):
    batches, leaders = [], []
    for index, parent in enumerate(rebounds["qualified"], 1):
        movie = ROOT / parent["path"]
        assert carry.digest(movie) == parent["sha256"]
        root = parent["contact"]
        branch = root["frame"]
        job = carry.job_for(movie, branch, SOURCE_PACE, recovery_schedules(branch), ((branch, SOURCE_PACE),))
        data, receipt = carry.batch(f"recovery-{index:02d}", movie, job, play)
        assert carry.pose(branch, data["baseline"][branch]) == root
        for name, rows in data.items():
            if name == "baseline" or not carry.live(rows[SOURCE_PACE]):
                continue
            p = carry.pose(SOURCE_PACE, rows[SOURCE_PACE])
            qualifies = p["x"] >= 1336.625 and p["separation"] >= 132 and p["destination"] == [47, 0]
            leaders.append((receipt, name, dict(pose=p, qualifies=qualifies)))
        batches.append(dict(root=parent["path"], trials=receipt["trials"], advances=receipt["advances"],
                            trace_sha256=receipt["trace_sha256"]))
    assert sum(b["trials"] for b in batches) <= 300 and sum(b["advances"] for b in batches) <= 45_000
    leaders.sort(key=lambda r: (not r[2]["qualifies"], r[2]["pose"]["separation"] < 132,
                                -r[2]["pose"]["x"], -r[2]["pose"]["separation"], r[1]))
    return dict(batches=batches, best=next((carry.keep_movie(*r) for r in leaders), None),
                qualifies=sum(out["qualifies"] for _, _, out in leaders))


def precise_schedules(branch):
    for index, (prep, held, first, second) in enumerate(product((None, LEFT, BOTH, RIGHT), range(5, 9),
                                                                 (LEFT, BOTH, COAST, RIGHT), (LEFT, BOTH, COAST, RIGHT))):
        changes = [(7078, 7078, first), (7079, 7079, second)]
        if prep:
            changes.append((7054, 7054, prep))
        yield f"foot-{index:03d}", carry.route(branch, 7088, [(7055 if prep else 7054, held)], changes)


def precise_contacts(landing, play):
    summaries, choices = [], []
    for index, root in enumerate(landing["selected"][:2], 1):
        movie = ROOT / root["path"]
        assert carry.digest(movie) == root["sha256"] and root["frame"] == 7053
        job = carry.job_for(movie, 7053, 7088, precise_schedules(7053), ((7053, 7088),))
        samples, receipt = carry.batch(f"precise-{index:02d}", movie, job, play)
        matched = 0
        for name, rows in samples.items():
            if name == "baseline":
                continue
            for f in (7078, 7079, 7080):
                ram = rows[f]
                x = carry.x16(ram)
                if not (carry.live(ram) and 117 <= ram[0xCE] <= 123 and ram[0x785] == 16 and ram[0x57] == 0
                        and 1202*16 <= x and carry.camera(ram) <= 1093 and carry.signed(ram[0x9F]) > 0):
                    continue
                pose = carry.pose(f, ram)
                # Motion was east before the one-pixel correction. A right-foot probe at X+12 crosses X1216.
                pose["right_foot"] = x >= 1203*16 and ram[0x45] == 1
                choices.append((receipt, name, dict(contact=pose, relaxed_7152=projection(pose))))
                matched += 1
                break
        summaries.append(dict(root=root["path"], histories=receipt["trials"], advances=receipt["advances"],
                              trace_sha256=receipt["trace_sha256"], contacts=matched))
    assert sum(v["histories"] for v in summaries) <= 512 and sum(v["advances"] for v in summaries) <= 55_000
    choices.sort(key=lambda r: (not r[2]["contact"]["right_foot"], -r[2]["relaxed_7152"],
                                -r[2]["contact"]["x"], r[1]))
    selected, used = [], set()
    for predicate in (lambda p: p["right_foot"], lambda p: p["right_foot"] and p["facing"] != 1,
                      lambda p: p["right_foot"]):
        for receipt, name, witness in choices:
            p = witness["contact"]
            key = tuple(p[k] for k in ("frame", "x", "y", "force", "facing", "moving"))
            if key not in used and predicate(p):
                selected.append(carry.keep_movie(receipt, name, witness))
                used.add(key)
                break
    return dict(batches=summaries, selected=selected,
                best=carry.keep_movie(*choices[0]) if choices else None,
                right_foot_histories=sum(r[2]["contact"]["right_foot"] for r in choices))


def hold_schedules(branch):
    for index, (first, restart) in enumerate(product((LEFT, BOTH, COAST, RIGHT), range(2, 9))):
        changes = [(branch+1, branch+restart-1, COAST), (branch+1, branch+1, first)]
        yield f"hold-{index:02d}", carry.route(branch, 7100, changes=changes)


def hold_after_foot(precise, play):
    batches, leaders = [], []
    for index, root in enumerate(precise["selected"], 1):
        movie = ROOT / root["path"]
        assert carry.digest(movie) == root["sha256"]
        branch = root["contact"]["frame"]
        job = carry.job_for(movie, branch, 7100, hold_schedules(branch), ((branch, 7100),))
        data, receipt = carry.batch(f"hold-{index:02d}", movie, job, play)
        control = carry.pose(branch, data["baseline"][branch])
        assert all(root["contact"][k] == v for k, v in control.items())
        for name, rows in data.items():
            if name == "baseline" or not carry.live(rows[7100]):
                continue
            nudges = [carry.pose(f, b) for f, b in rows.items() if f > branch and b[0x57] == 0
                      and b[0x785] == 16 and b[0x45] == 2 and carry.x16(b) > carry.x16(rows[f-1])]
            endpoint = carry.pose(7100, rows[7100])
            relaxed = projection(endpoint)
            ready = endpoint["separation"] >= 132 and relaxed >= 1336.625 and endpoint["destination"] == [47, 0]
            leaders.append((receipt, name, dict(endpoint=endpoint, nudges=nudges, relaxed_7152=relaxed, qualifies=ready)))
        batches.append(dict(root=root["path"], histories=receipt["trials"], advances=receipt["advances"],
                            trace_sha256=receipt["trace_sha256"]))
    assert sum(v["histories"] for v in batches) <= 84 and sum(v["advances"] for v in batches) <= 30_000
    leaders.sort(key=lambda r: (not r[2]["qualifies"], -r[2]["endpoint"]["separation"],
                                -r[2]["relaxed_7152"], -len(r[2]["nudges"]), r[1]))
    witness = max(leaders, key=lambda r: len(r[2]["nudges"]), default=None)
    return dict(batches=batches, best=next((carry.keep_movie(*r) for r in leaders), None),
                max_nudges=carry.keep_movie(*witness) if witness else None,
                qualifies=sum(out["qualifies"] for _, _, out in leaders))


def pin(witness, label, play):
    if witness is None:
        return None
    source = ROOT / witness["path"]
    assert carry.digest(source) == witness["sha256"]
    native = {f: b for name, f, b in carry.observed(source.parents[1]) if name == source.stem}
    start, end = min(native), max(native)
    movie = HERE / "candidates" / f"{label}.fm2"
    folder = OUT / f"fceux-{label}-001"
    if play:
        movie.parent.mkdir(exist_ok=True)
        if not movie.exists():
            movie.write_bytes(source.read_bytes())
        if not folder.exists():
            worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
            env = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(worker), "--movie", str(movie), "--out", str(folder),
                            "--start", str(start), "--end", str(end)], cwd=ROOT, env=env, check=True,
                           stdout=sys.stderr)
    assert carry.digest(movie) == witness["sha256"]
    pinned, hash_ = carry.pin_samples(movie, folder)
    assert all(pinned[f] == ram for f, ram in native.items())
    result = dict(movie=movie.name, sha256=witness["sha256"], matched=len(native), trace_sha256=hash_)
    if label == "ledge-foot":
        hooks = folder / "hooks.csv"
        with hooks.open(newline="") as stream:
            sample = [row for row in csv.DictReader(stream) if row["site"] == "foot_check"
                      and 7079 <= int(row["frame"]) <= 7081]
        feet = [(int(row["frame"]), int(row["cpu_a"]), int(row["s0"]), int(row["s1"]), int(row["s4"]))
                for row in sample]
        assert feet == [(7079, 82, 82, 0, 6), (7080, 82, 82, 0, 10), (7081, 82, 82, 0, 14)]
        result.update(foot_checks=feet, hooks_sha256=carry.digest(hooks))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "pin", "report"))
    stage = parser.parse_args().stage
    archive, old, base = controls()
    landing = land(archive, old, stage == "scout")
    jumped = rebounds(landing, stage == "scout")
    carried = recover(jumped, stage == "scout")
    precise = precise_contacts(landing, stage == "scout")
    held = hold_after_foot(precise, stage == "scout")
    pins = {}
    if stage != "scout":
        pins["ledge"] = pin(jumped["first_ledge"], "earlier-ledge", stage == "pin")
        witness = held["best"] if held["qualifies"] else held["max_nudges"] or precise["best"] or jumped["best"]
        pins["foot"] = pin(witness, "ledge-foot", stage == "pin")
    print(json.dumps(dict(control=base, landing=landing, rebound=jumped, recovery=carried, precise=precise,
                          held=held, pinned=pins), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
