#!/usr/bin/env python3
"""Compare very short late roof hops in the stock SMB1 4-2 warp room."""

import argparse
from itertools import product
import json
from pathlib import Path
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E330"
sys.path.insert(0, str(ROOT / "experiments/E313-four-two-postlock-falling-jump"))
import descent


stairs, roof = descent.stairs, descent.roof
BRANCH, END = descent.BRANCH, descent.END
A, B, RIGHT, LEFT = descent.A, descent.B, descent.RIGHT, descent.LEFT
EDGE = 957 * 16
MAX_NATIVE = 8
MAX_ADVANCES = 900_480
POLICIES = tuple(product(range(4), repeat=3))
GROUPS = ("support", "early_support", "lip", "bypass", "clearance", "corner")


class History(NamedTuple):
    launch: int
    hold: int
    prepare: int
    glide: int
    brake_at: int
    brake: int
    steering: tuple[int, ...] = ()

    def label(self):
        name = f"j{self.launch}-h{self.hold}-p{self.prepare & 3}-g{self.glide & 3}-b{self.brake_at}-{self.brake}"
        if self.steering:
            name += "-s" + "".join(map(str, self.steering))
        return name


def controls(history):
    launch, hold, prepare, glide, brake_at, brake, steering = history
    launch_index, brake_index = launch - BRANCH - 1, brake_at - BRANCH - 1
    pads = bytearray([RIGHT] * (END - BRANCH))
    pads[launch_index - 1] = prepare
    pads[launch_index:brake_index] = bytes([glide] * (brake_at - launch))
    pads[brake_index:] = bytes([brake] * (END + 1 - brake_at))
    for index in range(launch_index, launch_index + hold):
        pads[index] |= A
    if steering:
        entry, side = descent.windows(launch, hold)
        for frame, direction in zip((entry - 8, entry, side), steering, strict=True):
            index = frame - BRANCH - 1
            pads[index] = (pads[index] & A) | B | direction
    return bytes(pads)


def return_key(moment):
    frame, pose = moment
    return descent.endpoint(frame, pose), frame, pose.x


def corner_key(moment):
    return abs(moment[1].x - EDGE), *return_key(moment)[:2]


def early_key(moment):
    return moment[0], *return_key(moment)


def observations(history, samples):
    found = {}
    offset = history.launch - BRANCH
    previous = samples[offset - 1]
    for frame, pose in enumerate(samples[offset:], history.launch + 1):
        moment = frame, pose
        if pose.y == 32 and pose.state == 0:
            found.setdefault("reland", moment)
        if pose.sides != 3:
            found.setdefault("contact", moment)
        if pose.state and pose.vy > 0 and pose.y <= 44:
            if previous.x < EDGE <= pose.x:
                found.setdefault("lip", moment)
            if pose.y >= 32 and ("corner" not in found or corner_key(moment) < corner_key(found["corner"])):
                found["corner"] = moment
        if pose.vy >= 0 and 56 <= pose.y <= 63 and pose.motion[0] < 0:
            found.setdefault("clearance", moment)
        if pose.state == 0 and pose.y == 128:
            found.setdefault("support", moment)
        if "support" not in found and pose.state and pose.y > 132 and pose.vy > 0:
            found.setdefault("bypass", moment)
        previous = pose
    if "support" in found:
        found["early_support"] = found["support"]
    return found


def screen(root):
    counts = dict(base_schedules=0, variant_schedules=0, base_histories=0, variant_histories=0,
                  selected_bases=0, advances=0)
    groups = {name: {} for name in GROUPS}
    seen = set()

    def evaluate(history, kind):
        counts[f"{kind}_schedules"] += 1
        pads = controls(history)
        if pads in seen:
            return {}
        seen.add(pads)
        counts[f"{kind}_histories"] += 1
        counts["advances"] += len(pads)
        found = observations(history, descent.poses(root, pads))
        for name in GROUPS:
            if name in found:
                groups[name].setdefault(found[name], (history, found))
        return found

    seeds = []
    for launch, hold in product(range(7607, 7623), range(1, 4)):
        returning = []
        at_corner = []
        for prepare, glide, brake_at, brake in product((RIGHT, LEFT), (RIGHT, B), range(launch, 7632), (2, LEFT)):
            history = History(launch, hold, prepare, glide, brake_at, brake)
            found = evaluate(history, "base")
            returning.extend((return_key(found[name]), history) for name in ("support", "bypass") if name in found)
            if "corner" in found:
                at_corner.append((corner_key(found["corner"]), history))
        pair = [min(ranking)[1] for ranking in (returning, at_corner) if ranking]
        seeds.extend(dict.fromkeys(pair))

    for history, steering in product(seeds, POLICIES):
        evaluate(history._replace(steering=steering), "variant")
    counts["selected_bases"] = len(seeds)
    assert counts["base_schedules"] == 6_720
    assert counts["variant_schedules"] == len(seeds) * 64 <= 6_144
    assert counts["advances"] <= MAX_ADVANCES

    ordered = {}
    for name, group in groups.items():
        order = {"early_support": early_key, "lip": early_key, "clearance": early_key, "corner": corner_key}.get(
            name, return_key)
        leaders = []
        for moment in sorted(group, key=order)[:MAX_NATIVE]:
            history, found = group[moment]
            leaders.append(dict(id=history.label(), history=history._asdict(), **descent.describe(*moment),
                                roof_reland=descent.describe(*found["reland"]) if "reland" in found else None,
                                first_contact=descent.describe(*found["contact"]) if "contact" in found else None))
        ordered[name] = dict(distinct=len(group), leaders=leaders)
    gates = {name: sum(descent.endpoint(*moment) <= roof.MOUTH for moment in groups[name])
             for name in ("support", "bypass")}
    return counts | dict(groups=ordered, qualifying_states=gates)


def selected(data):
    leaders = {}
    for rank in range(MAX_NATIVE):
        for name in GROUPS:
            group = data["groups"][name]["leaders"]
            if rank < len(group):
                case = group[rank]
                leaders.setdefault(case["id"], case)
            if len(leaders) == MAX_NATIVE:
                return leaders
    return leaders


def native(data, root, branch_ram):
    leaders = selected(data)
    original = stairs.movie_pads(roof.MOVIE)
    pads = {name: controls(History(**case["history"])) for name, case in leaders.items()}
    trials = [stairs.edited_trial(name, dict(enumerate(rows, BRANCH + 1)), original) for name, rows in pads.items()]
    stairs.OUT = OUT
    actual = stairs.run_native("leaders", roof.MOVIE, BRANCH, END, trials, 8_500)
    folder = OUT / "leaders-001"
    pinned_control, _ = stairs.pinned(roof.CONTROL, roof.MOVIE, BRANCH, END)
    assert stairs.trace(folder / "trace.csv", BRANCH, END, "baseline") == pinned_control
    for name, rows in pads.items():
        assert actual[name][BRANCH] == branch_ram
        for frame, calculated in enumerate(descent.poses(root, rows), BRANCH + 1):
            observed = actual[name][frame]
            assert descent.warp_locked(observed) and calculated == stairs.pose(observed), (name, frame)
    receipt = stairs.read_json(folder / "run.json")
    metrics = dict(checked_histories=len(actual), compared_movement_updates=len(actual) * (END - BRANCH),
                   pinned_control_ram_samples=len(pinned_control), counters=receipt["counters"],
                   trace_sha256=receipt["outputs_sha256"]["trace.csv"], selected=list(leaders))
    return actual, metrics


def summary(data):
    return data | {"groups": {name: {"distinct": group["distinct"], "best": next(iter(group["leaders"]), None)}
                              for name, group in data["groups"].items()}}


def report(data, root, branch_ram):
    actual, metrics = native(data, root, branch_ram)
    pinned = {}
    folder = OUT / "leaders-001/candidates"
    for movie in sorted((HERE / "candidates").glob("*.fm2")):
        matching = [name for name in actual if roof.digest(folder / f"{name}.fm2") == roof.digest(movie)]
        assert len(matching) == 1, movie
        name = matching[0]
        samples, trace_hash = stairs.pinned(OUT / f"fceux-{movie.stem}-001", movie, BRANCH, END)
        assert samples == actual[name]
        case = selected(data)[name]
        found = observations(History(**case["history"]), [stairs.pose(samples[f]) for f in range(BRANCH + 1, END + 1)])
        pinned[movie.stem] = dict(id=name, movie_sha256=roof.digest(movie), trace_sha256=trace_hash,
                                  matched_ram_samples=len(samples),
                                  observations={key: descent.describe(*value) for key, value in found.items()})
    return summary(data) | {"native": metrics, "pinned": pinned}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "native", "report"))
    stage = parser.parse_args().stage
    root, branch_ram, provenance = descent.source()
    path = OUT / "screen.json"
    if stage == "check":
        result = provenance | {"matched_movement_updates": END - BRANCH}
    elif stage == "screen":
        data = provenance | screen(root)
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n")
        result = summary(data)
    else:
        data = stairs.read_json(path)
        assert all(data[key] == value for key, value in provenance.items())
        result = native(data, root, branch_ram)[1] if stage == "native" else report(data, root, branch_ram)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
