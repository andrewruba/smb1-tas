#!/usr/bin/env python3
"""Compare post-lock dry jumps at the stock 4-2 roof edge."""

import argparse
from itertools import product
import json
from pathlib import Path
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E313"
sys.path.insert(0, str(ROOT / "experiments/E310-four-two-early-main-roof"))
import stairs


roof, wall = stairs.roof, stairs.wall
BRANCH, END = 7596, 7666
B, RIGHT, LEFT, A = 64, 65, 66, 128
HOLDS, GLIDES, BRAKES = range(11, 23), (RIGHT, B), range(7618, 7631)
CORNER_PADS = tuple(product(range(4), repeat=3))
GROUPS = ("support", "bypass", "clearance", "near_lip")
RETAINED = HERE / "candidates"


class History(NamedTuple):
    launch: int
    hold: int
    preparation: int
    glide: int
    brake: int
    window: int = 0
    corner: tuple = ()

    def label(self):
        label = f"j{self.launch}-h{self.hold}-p{self.preparation & 3}-g{self.glide & 3}-b{self.brake}"
        if self.corner:
            label += f"-w{self.window}-" + "".join(str(pad) for pad in self.corner)
        return label


def input_rows(history):
    launch, hold, preparation, glide, brake, window, corner = history
    pads = bytearray([RIGHT] * (END - BRANCH))
    if launch > BRANCH + 1:
        pads[launch - BRANCH - 2] = preparation
    pads[launch - BRANCH - 1:brake - BRANCH - 1] = bytes([glide] * (brake - launch))
    pads[brake - BRANCH - 1:] = bytes([LEFT] * (END + 1 - brake))
    for frame in range(launch, launch + hold):
        pads[frame - BRANCH - 1] |= A
    for frame, direction in enumerate(corner, window):
        index = frame - BRANCH - 1
        pads[index] = (pads[index] & A) | B | direction
    return pads


def windows(launch, hold):
    y, speed, force, fraction = 32, -5, 0, 0
    found = []
    for frame in range(launch, END + 1):
        gravity = 40 if frame < launch + hold and speed < 0 else 144
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        if speed >= 0 and y >= (32, 44)[len(found)]:
            found.append(frame)
            if len(found) == 2:
                return tuple(found)
    raise RuntimeError(f"Missing descending contact window for launch {launch}, hold {hold}")


def source():
    terrain_hash = stairs.setup_terrain()
    ram, trace_hash = stairs.pinned(roof.CONTROL, roof.MOVIE, BRANCH, END)
    root = stairs.pose(ram[BRANCH])
    assert (root.x, root.y, root.state, root.motion) == (14113, 32, 0, (40, 72, 40, 1, 1, True, 10))
    assert all(warp_locked(snapshot) for snapshot in ram.values())
    for frame in range(BRANCH + 1, END + 1):
        expected = wall.step(stairs.pose(ram[frame - 1]), ram[frame][0x6FC])
        assert expected == stairs.pose(ram[frame]), (frame, expected, stairs.pose(ram[frame]))
    return root, ram[BRANCH], {"parent_movie_sha256": roof.MOVIE_SHA,
                              "parent_trace_sha256": trace_hash, "terrain_sha256": terrain_hash}


def warp_locked(ram):
    return ram[0x6D6] == 6 and ram[0x723] == 1 and ram[0x71A] * 256 + ram[0x71C] == 770


def poses(start, pads):
    samples = []
    for pad in pads:
        start = wall.step(start, pad)
        samples.append(start)
    return samples


def endpoint(frame, pose):
    return roof.optimistic_x(frame, pose.x, pose.motion[0])


def describe(frame, pose):
    return stairs.pose_summary(frame, pose) | {
        "vy": pose.vy, "horizontal_force": pose.motion[1], "sides": pose.sides,
        "optimistic_x_on_7710": endpoint(frame, pose) / 16,
    }


def measure(results, history, samples):
    clearance = support = bypass = None
    near_lip = None
    roof_reland = None
    changed_sides = None
    for frame, pose in enumerate(samples, BRANCH + 1):
        if frame <= history.launch:
            continue
        if roof_reland is None and pose.y == 32 and pose.state == 0:
            roof_reland = (frame, pose)
        if changed_sides is None and pose.sides != 3:
            changed_sides = (frame, pose)
        if (near_lip is None and pose.state != 0 and pose.vy > 0 and 24 <= pose.y <= 40
                and 952 * 16 <= pose.x < 964 * 16):
            near_lip = (frame, pose)
        if clearance is None and pose.vy >= 0 and 56 <= pose.y <= 63 and pose.motion[0] < 0:
            clearance = (frame, pose)
        if support is None and pose.state == 0 and pose.y == 128:
            support = (frame, pose)
        if bypass is None and support is None and pose.state != 0 and pose.y > 132 and pose.vy > 0:
            bypass = (frame, pose)
    for name, observed in zip(GROUPS, (support, bypass, clearance, near_lip)):
        if observed:
            results[name].setdefault(observed, (history, roof_reland, changed_sides))


def ranking(group, name):
    def order(item):
        (frame, pose), (history, _, _) = item
        if name == "near_lip":
            return abs(frame - 7626), abs(pose.x - 957 * 16), -pose.vy, -pose.motion[0], history
        if name == "clearance":
            return frame, endpoint(frame, pose), history
        return endpoint(frame, pose), frame, pose.x, history

    ranked = sorted(group.items(), key=order)
    leaders = []
    seen = set()
    for (frame, pose), (history, reland, sides) in ranked:
        if history in seen:
            continue
        seen.add(history)
        leaders.append(dict(id=history.label(), history=history._asdict(), **describe(frame, pose),
                            roof_reland=describe(*reland) if reland else None,
                            first_side_or_foot_contact=describe(*sides) if sides else None))
        if len(leaders) == 6:
            break
    return leaders


def screen(root):
    results = {name: {} for name in GROUPS}
    prefixes = {}
    counts = dict(base_histories=0, eligible_window_histories=0, base_advances=0,
                  window_variants=0, window_advances=0)
    for launch, hold in product(range(7597, 7604), HOLDS):
        contact_windows = windows(launch, hold)
        preparations = (RIGHT,) if launch == 7597 else (RIGHT, LEFT)
        for preparation, glide, brake in product(preparations, GLIDES, BRAKES):
            history = History(launch, hold, preparation, glide, brake)
            pads = input_rows(history)
            samples = poses(root, pads)
            counts["base_histories"] += 1
            counts["base_advances"] += len(samples)
            measure(results, history, samples)
            for frame in contact_windows:
                if not 7626 <= frame <= END - 2:
                    continue
                offset = frame - BRANCH - 1
                pose = samples[offset - 1]
                if 944 * 16 <= pose.x <= 976 * 16 and pose.y <= 60:
                    counts["eligible_window_histories"] += 1
                    key = (frame, pose, bytes(pads[offset + 3:]))
                    prefixes.setdefault(key, (history, samples[:offset]))
    assert counts["base_histories"] == 4_056
    for (frame, pose, tail), (history, prefix) in prefixes.items():
        for corner in CORNER_PADS:
            changed = history._replace(window=frame, corner=corner)
            suffix = poses(pose, bytes(B | direction for direction in corner) + tail)
            counts["window_variants"] += 1
            counts["window_advances"] += len(suffix)
            measure(results, changed, prefix + suffix)
    assert counts["base_advances"] + counts["window_advances"] <= 22_000_000
    assert counts["window_variants"] <= 519_168
    groups = {name: dict(distinct=len(group), leaders=ranking(group, name)) for name, group in results.items()}
    qualifies = sum(endpoint(frame, pose) <= roof.MOUTH for name in ("support", "bypass")
                    for frame, pose in results[name])
    return counts | dict(distinct_window_prefixes=len(prefixes), groups=groups, qualifying_states=qualifies)


def selected(data):
    leaders = {}
    for name in GROUPS:
        for result in data["groups"][name]["leaders"]:
            leaders.setdefault(result["id"], result)
    assert len(leaders) <= 24
    return leaders


def native(data, root, branch_ram):
    leaders = selected(data)
    original = stairs.movie_pads(roof.MOVIE)
    histories = {key: History(**(result["history"] | {"corner": tuple(result["history"]["corner"])}))
                 for key, result in leaders.items()}
    trials = [stairs.edited_trial(key, dict(enumerate(input_rows(history), BRANCH + 1)), original)
              for key, history in histories.items()]
    stairs.OUT = OUT
    actual = stairs.run_native("leaders", roof.MOVIE, BRANCH, END, trials, 9_600)
    for key, history in histories.items():
        assert actual[key][BRANCH] == branch_ram
        for frame, pose in enumerate(poses(root, input_rows(history)), BRANCH + 1):
            got = actual[key][frame]
            assert warp_locked(got) and pose == stairs.pose(got), (key, frame, pose, stairs.pose(got))
    return actual


def report(data, root, branch_ram):
    native_folder = OUT / "leaders-001"
    run = stairs.read_json(native_folder / "run.json")
    actual = native(data, root, branch_ram)
    pinned = {}
    for name in ("support", "near_lip"):
        leader = data["groups"][name]["leaders"][0]
        key = name.replace("_", "-")
        movie = RETAINED / f"{key}.fm2"
        native_movie = native_folder / "candidates" / f"{leader['id']}.fm2"
        movie_hash = roof.digest(movie)
        assert movie_hash == roof.digest(native_movie)
        samples, pin_hash = stairs.pinned(OUT / f"fceux-{key}-001", movie, BRANCH, END)
        assert samples == actual[leader["id"]]
        pinned[name] = dict(id=leader["id"], movie_sha256=movie_hash, trace_sha256=pin_hash,
                            matched_ram_samples=len(samples), on_7626=describe(7626, stairs.pose(samples[7626])))
    cap = pinned["support"]["on_7626"]
    assert (cap["x"], cap["y"], cap["raw_speed"], cap["vy"]) == (957.0625, 6, 40, 4)
    result = {key: value for key, value in data.items() if key != "groups"}
    result["groups"] = {name: dict(distinct=group["distinct"], best=group["leaders"][0] if group["leaders"] else None)
                        for name, group in data["groups"].items()}
    result["parent_movement_updates"] = END - BRANCH
    result["native"] = dict(checked_histories=len(actual), compared_movement_updates=(END - BRANCH) * len(actual),
                            counters=run["counters"], trace_sha256=run["outputs_sha256"]["trace.csv"])
    result["pinned"] = pinned
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "native", "report"))
    action = parser.parse_args().action
    root, branch_ram, provenance = source()
    path = OUT / "screen.json"
    if action == "check":
        print(json.dumps(provenance, indent=2))
    elif action == "screen":
        OUT.mkdir(parents=True, exist_ok=True)
        data = provenance | screen(root)
        path.write_text(json.dumps(data, indent=2) + "\n")
        print(json.dumps({key: value for key, value in data.items() if key != "groups"}, indent=2))
    else:
        data = json.loads(path.read_text())
        assert all(data[key] == value for key, value in provenance.items())
        if action == "native":
            actual = native(data, root, branch_ram)
            print(f"{len(actual)} histories match {(END - BRANCH) * len(actual)} native movement updates")
        else:
            print(json.dumps(report(data, root, branch_ram), indent=2))


if __name__ == "__main__":
    main()
