#!/usr/bin/env python3
"""Compare different real 4-2 second-strip contact geometries."""

import argparse
from collections import defaultdict
from dataclasses import dataclass, replace
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E340"
sys.path[:0] = [str(EXPERIMENTS / name) for name in (
    "E224-four-two-second-strip-combined", "E317-four-two-variable-corner-jump",
)]
import strip
from jump import gravity


E130 = EXPERIMENTS / "E130-four-two-shelf-descent"
E154 = EXPERIMENTS / "E154-four-two-early-inward-strip"
MOVIE = E130 / "candidates/fast-descent.fm2"
MOVIE_SHA = "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16"
START, SCOUT_END, BRIDGE = 6921, 6952, 6982
AIR = strip.AIR
HOLD = 132 * 16
PACE = 14586
WITNESS_OFFSET = 126
LB, RB, LRB = ".L....B.", "R.....B.", "RL....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
hold_model = strip.hold
digest, rows, h = hold_model.digest, hold_model.rows, hold_model.h
ARCHIVES = tuple((f"E130/edge-{launch}-001", "brick-stop") for launch in range(6922, 6926)) + (
    ("E154/entry-001", None), ("E154/early-001", None),
    ("E178/scout-early-001", None), ("E178/scout-west-001", None),
    ("E178/scout-high-001", None), ("E178/scout-deep-001", None),
)
CONTROLS = (
    ("E130/fceux-earlier-thin-strip-001", E130 / "candidates/earlier-thin-strip.fm2"),
    ("E154/fceux-inward-001", E154 / "candidates/early-response.fm2"),
    ("E154/fceux-early-001", E154 / "candidates/earlier-launch.fm2"),
)


def scout_config():
    stops = event("brick-stop", 6930, SCOUT_END, {"0x0057": 0, "0x0785": 16})
    trials, seen = [], set()
    profiles = [(hold, None) for hold in range(6, 16)]
    profiles.extend(product(range(8, 12), (2, 4)))
    for launch, (hold, release), prep in product(range(6923, 6927), profiles, (RB, LB, LRB)):
        turn_offsets = (None, 3, 6, 9, 12) if release is None else (None, 6, 9, 12)
        for offset in turn_offsets:
            pads = dict.fromkeys(range(START + 1, SCOUT_END + 1), RB)
            pads[launch - 1] = prep
            if offset is not None:
                pads[launch + offset] = pads[launch + offset + 1] = LB
            for frame in range(launch, launch + hold):
                if frame - launch != release:
                    pads[frame] = pads[frame][:-1] + "A"
            signature = tuple(pads.values())
            if signature in seen:
                continue
            seen.add(signature)
            edits, frame = [], START + 1
            for buttons, group in groupby(signature):
                length = sum(1 for _ in group)
                edits.append(dict(frame=frame, length=length, buttons=buttons))
                frame += length
            trials.append(dict(id=f"vertical-{len(trials):03d}", edits=edits))
    assert len(trials) <= 1000
    return job(START, SCOUT_END, trials, [stops], SCOUT_END)


def event(label, begin, end, when):
    return dict(id=label, kind="diagnostic", start_frame=begin, end_frame=end, when={**ROOM, **when})


def job(branch, end, trials, events, trace_start):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=trace_start, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def execute(name, movie_path, config):
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie_path),
                    "--config", str(path), "--out", str(OUT / f"{name}-001"), "--timeout", "150"],
                   cwd=ROOT, check=True)


def scout_native():
    assert digest(MOVIE) == MOVIE_SHA
    OUT.mkdir(exist_ok=True)
    execute("scout", MOVIE, scout_config())


def ram_vertical(ram):
    return (ram[0xCE], gravity.signed(ram[0x9F]), ram[0x433], ram[0x416],
            ram[0x709], ram[0x70A], ram[0x1D])


@dataclass(frozen=True)
class Contact:
    frame: int
    ram: bytes
    movie: Path
    checksum: str
    source: str

    @property
    def motion(self):
        return strip.state(self.ram)


def relevant(ram):
    x = ram[0x86] + 256 * ram[0x6D]
    return (850 <= x <= 867 and 111 <= ram[0xCE] <= 136 and ram[0x1D] in (1, 2)
            and ram[0x57] == 0 and ram[0x785] == 16 and ram[0x704] == ram[0x723] == 0
            and ram[0x754] == 1 and all(ram[int(k, 16)] == v for k, v in ROOM.items()))


def contacts(source, milestone):
    folder = LOCAL / source
    report = json.loads((folder / "run.json").read_text())
    table = folder / ("milestones.csv" if milestone else "trace.csv")
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert digest(table) == report["outputs_sha256"][table.name]
    found = {}
    for row in rows(table):
        episode, frame = row["episode_id"], int(row["frame"])
        if frame < 6930 or episode in found or episode == "baseline":
            continue
        if milestone and row["milestone_id"] != milestone:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if not relevant(ram):
            continue
        filename = f"{episode}.fm2"
        movie = folder / "candidates" / filename
        found[episode] = Contact(frame, ram, movie, report["candidate_sha256"][filename], source)
    return list(found.values())


def profile(start_frame, start_vertical):
    result = {}
    for frame in range(start_frame + 1, start_frame + 34):
        start_vertical = gravity.fall(start_vertical, False)
        result[frame] = start_vertical
        y, speed, *_ = start_vertical
        if y >= 176 and speed >= 0:
            assert y <= 180, (frame, start_vertical)
            break
    return result


def recover_step(before, mask, vertical, floor):
    pose, camera, timer = hold_model.advance(before, mask, floor)
    x = pose.x16 // 16
    if not 832 <= x < 916:
        return None, "corridor"
    if vertical is None:
        return (pose, camera, timer), None
    y, speed_y, *_ = vertical
    if speed_y < 0 and 144 <= y + 18 < 160 and strip.brick_at(x + 8) and y % 16 >= 4:
        return None, "head"
    if speed_y >= 0 and 112 <= y < 128 and (strip.brick_at(x + 3) or strip.brick_at(x + 12)):
        if y <= 116:
            return None, "upper_support"
        pose, timer = strip.stop(pose, timer, pose.moving == 2)
    elif 120 <= y <= 135:
        if strip.brick_at(x + 2):
            pose, timer = strip.stop(pose, timer, True)
        elif strip.brick_at(x + 13):
            pose, timer = strip.stop(pose, timer, False)
    return (pose, camera, timer), None


def pinned_controls():
    tools = json.loads((ROOT / "toolchain.json").read_text())
    controls, checks = [], {}
    for source, movie in CONTROLS:
        folder = LOCAL / source
        receipt = json.loads((folder / "validation.json").read_text())
        table = folder / "trace.csv"
        assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(table)
        assert receipt["hashes"]["movie"] == digest(movie)
        assert receipt["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(table)}
        start = next(frame for frame, ram in saved.items() if relevant(ram))
        contact = Contact(start, saved[start], movie, receipt["hashes"]["movie"], source)
        controls.append(contact)
        checks[source] = 0
        fell = profile(start, ram_vertical(saved[start]))
        for frame in range(start + 1, max(saved) + 1):
            after = saved[frame]
            if after[0x785] == 0:
                break
            vertical = fell.get(frame)
            floor = frame == max(fell)
            assert after[0x6FC] & 128 == 0, (source, frame)
            if vertical and not floor:
                assert ram_vertical(after) == vertical, (source, frame, ram_vertical(after), vertical)
            if floor:
                assert (after[0xCE], after[0x1D]) == (176, 0), (source, frame)
            expected, exclusion = recover_step(strip.state(saved[frame - 1]), after[0x6FC], vertical, floor)
            assert exclusion is None and expected == strip.state(after), (source, frame, expected, strip.state(after))
            checks[source] += 1
    return controls, checks


def potential(contact, fell):
    candidate_frames = [frame for frame, (y, speed, *_) in fell.items()
                        if 120 <= y <= 135 or speed >= 0 and 117 <= y <= 127]
    last_contact = max(candidate_frames, default=contact.frame)
    end_hold = last_contact + 15
    pose, camera, _ = contact.motion
    displacement = hold_model.optimistic(0, end_hold - last_contact)
    return dict(last_contact=last_contact, end_hold=end_hold, floor=max(fell),
                offset=pose.x16 - 16 * camera + 16 * len(candidate_frames) + displacement)


def root_key(contact):
    return contact.frame, contact.motion, ram_vertical(contact.ram)


def choose(contacts_by_source, controls):
    grouped = defaultdict(dict)
    for contact in contacts_by_source:
        key = root_key(contact)
        fell = profile(contact.frame, key[-1])
        group = tuple((y, speed) for y, speed, *_ in fell.values())
        grouped[group].setdefault(key, (contact, potential(contact, fell)))

    selected = {root_key(contact): contact for contact in controls}

    def order(item):
        contact, bound = item
        pose, camera, _ = contact.motion
        return -bound["offset"], -pose.x16 + 16 * camera, bound["floor"], contact.frame

    groups = [sorted(options.values(), key=order)[:4] for options in grouped.values()]
    for index in range(4):
        for contact, _ in sorted((group[index] for group in groups if len(group) > index), key=order):
            if len(selected) == 24:
                break
            selected.setdefault(root_key(contact), contact)
    return list(selected.values()), len(grouped), sum(map(len, grouped.values()))


def score(after, frame):
    pose, camera, _ = after
    return (pose.x16 - 16 * camera,
            pose.x16 + hold_model.optimistic(pose.speed, BRIDGE - frame), pose.x16)


def recover(contact, allowed_updates):
    fell = profile(contact.frame, ram_vertical(contact.ram))
    bound = potential(contact, fell)
    active = {(contact.motion, False): b""}
    best, winners, updates, peak, excluded = None, [], 0, 1, defaultdict(int)
    truncated = None
    for frame in range(contact.frame + 1, bound["end_hold"] + 1):
        following = {}
        for (before, hopped), history in active.items():
            pose, _, timer = before
            masks = AIR
            if pose.state == 0:
                masks = hold_model.GROUND
                if not hopped and 1 < timer <= 7:
                    masks += tuple(mask | 128 for mask in AIR)
            for mask in masks:
                if updates >= allowed_updates:
                    truncated = "updates"
                    break
                updates += 1
                after, exclusion = recover_step(before, mask, fell.get(frame), frame == bound["floor"])
                if exclusion:
                    excluded[exclusion] += 1
                    continue
                moved, camera, timer = after
                took_off = hopped or bool(mask & 128)
                if timer <= 0:
                    excluded["camera_released"] += 1
                    continue
                if frame >= bound["last_contact"] and moved.x16 + hold_model.optimistic(
                        moved.speed, timer - 1) < 16 * (camera + WITNESS_OFFSET):
                    continue
                if timer == 1:
                    values = score(after, frame)
                    result = (values, after, frame, history + bytes([mask]))
                    if best is None or values > best[0]:
                        best = result
                    if values[0] >= HOLD and values[1] >= PACE:
                        winners.append(result)
                else:
                    following.setdefault((after, took_off), history + bytes([mask]))
            if truncated:
                break
        active = following
        peak = max(peak, len(active))
        if peak > 160_000:
            truncated = "layer"
        if truncated or not active:
            break
    return best, winners, dict(advances=updates, peak=peak, excluded=dict(excluded), truncated=truncated, **bound)


def result_row(contact, model_result):
    values, after, frame, history = model_result
    pose, camera, _ = after
    before, before_camera, _ = contact.motion
    return dict(frame=frame, x=pose.x16 / 16, camera=camera, speed=pose.speed,
                offset=values[0] / 16, bridge_projection=values[1] / 16,
                masks=list(history), source=contact.source, parent=str(contact.movie.relative_to(ROOT)),
                parent_sha256=contact.checksum, start=contact.frame, start_x=before.x16 / 16,
                start_camera=before_camera, start_y=contact.ram[0xCE])


def screen():
    strip.check_terrain()
    controls, checks = pinned_controls()
    start_sets = {}
    for archive, milestone in (*ARCHIVES, ("E340/scout-001", "brick-stop")):
        start_sets[archive] = contacts(archive, milestone)
    chosen, groups, distinct = choose([row for collection in start_sets.values() for row in collection], controls)
    available = 5_000_000
    summaries, best, winners = [], [], []
    for contact in chosen:
        assert digest(contact.movie) == contact.checksum
        leader, qualifying, record = recover(contact, available)
        record["parent"] = str(contact.movie.relative_to(ROOT))
        record["start"] = contact.frame
        available -= record["advances"]
        summaries.append(record)
        if leader:
            best.append(result_row(contact, leader))
        winners.extend(result_row(contact, row) for row in qualifying[:6])
        if not available:
            break
    best.sort(key=lambda row: (row["offset"], row["bridge_projection"]), reverse=True)
    winners.sort(key=lambda row: (row["offset"], row["bridge_projection"]), reverse=True)
    return dict(pinned_updates=checks, contacts={key: len(value) for key, value in start_sets.items()},
                geometries=groups, distinct=distinct, chosen=len(chosen), advances=5_000_000 - available,
                roots=summaries, best=best, qualifying=winners[:12])


def observed(ram):
    pose, camera, timer = strip.state(ram)
    return dict(x=pose.x16 / 16, camera=camera, speed=pose.speed, timer=timer,
                y=ram[0xCE], offset=(pose.x16 // 16) - camera)


def replay():
    report = json.loads((OUT / "screen.json").read_text())
    distinct = [row for row in report["best"] if row["source"] == "E340/scout-001"]
    candidates = report["qualifying"][:6] or distinct[:1]
    result = []
    for index, row in enumerate(candidates, 1):
        label = f"replay-{index:02}"
        movie = ROOT / row["parent"]
        assert digest(movie) == row["parent_sha256"]
        edits = [dict(frame=frame, length=1, buttons=hold_model.contact.fm2_pad(mask))
                 for frame, mask in enumerate(row["masks"], row["start"] + 1)]
        edits.append(dict(frame=row["frame"] + 1, length=BRIDGE - row["frame"], buttons=RB))
        gate = event("bridge", BRIDGE, BRIDGE, {})
        execute(label, movie, job(row["start"], BRIDGE, [dict(id="witness", edits=edits)], [gate], row["start"]))
        folder = OUT / f"{label}-001"
        trace = folder / "trace.csv"
        native = {int(sample["frame"]): bytes.fromhex(sample["ram_hex"]) for sample in rows(trace)
                  if sample["episode_id"] == "witness"}
        hold = observed(native[row["frame"]])
        assert tuple(hold[key] for key in ("x", "camera", "speed", "timer")) == (
            row["x"], row["camera"], row["speed"], 1)
        candidate = folder / "candidates/witness.fm2"
        result.append(dict(model=row, hold=hold, bridge=observed(native[BRIDGE]),
                           native_trace=str(trace.relative_to(ROOT)), movie=str(candidate.relative_to(ROOT)),
                           sha256=digest(candidate)))
    (OUT / "replay.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def receipt():
    native = json.loads((OUT / "scout-001/run.json").read_text())
    screen_result = json.loads((OUT / "screen.json").read_text())
    roots = screen_result["roots"]
    counts = defaultdict(int)
    for row in roots:
        counts[row["floor"] - row["last_contact"]] += 1
    return dict(
        native=dict(changed_histories=native["counters"]["episodes"] - 1,
                    counters=native["counters"],
                    milestone_sha256=native["outputs_sha256"]["milestones.csv"]),
        screen=dict(pinned_updates=screen_result["pinned_updates"],
                    contacts=screen_result["contacts"], distinct=screen_result["distinct"],
                    shaped_profiles=screen_result["geometries"], tested=len(roots),
                    tested_from_new_scout=sum(row["parent"].startswith("local/experiments/E340/") for row in roots),
                    advances=screen_result["advances"], peak=max(row["peak"] for row in roots),
                    upper_support_exclusions=sum(row["excluded"].get("upper_support", 0) for row in roots),
                    last_possible_correction_to_floor=counts,
                    truncated=sum(row["truncated"] is not None for row in roots),
                    best=screen_result["best"], qualifying=screen_result["qualifying"]),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "check", "screen", "replay", "report"))
    args = parser.parse_args()
    if args.stage == "scout":
        scout_native()
    elif args.stage == "check":
        print(json.dumps(pinned_controls()[1], indent=2))
    elif args.stage == "screen":
        result = screen()
        (OUT / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
    elif args.stage == "replay":
        print(json.dumps(replay(), indent=2))
    else:
        print(json.dumps(receipt(), indent=2))


if __name__ == "__main__":
    main()
