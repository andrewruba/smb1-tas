#!/usr/bin/env python3
"""Check small NES input changes before the stacked 4-2 brick contact."""

from collections import defaultdict
from dataclasses import replace
import argparse
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E458"
sys.path[:0] = [str(HERE.parent / path) for path in (
    "E337-four-two-deep-foot-steering", "E329-four-two-west-brick-handoff")]
import handoff
import steering

side, hold, carry = steering.side, steering.hold, handoff.carry
WEST = (6898, 6909, 6914, 680, 12685)
LATER = (6899, 6908, 6915, 681, 12700)
BUDGET, WIDTH = 6_000_000, 180_000
CONTROL = HERE.parent / "E220-four-two-upper-side-timer/candidates/refined-first-strip-hold.fm2"


def sources():
    movie = HERE.parent / "E179-four-two-stacked-strip-crest/candidates/west-camera-stop.fm2"
    west, west_hash = carry.pin_samples(movie, handoff.ARCHIVE / "E179/fceux-west-001")
    assert carry.x16(west[6920]) == 12765
    tiles, _, pins = handoff.controls()
    assert pins["E179"]["trace_sha256"] == west_hash
    folder = side.ARCHIVE / "hold-001"
    trace = folder / "trace.csv"
    receipt = carry.load(folder / "run.json")
    trace_pin, manifest_pin, _ = side.ARCHIVES["hold"]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert carry.digest(folder / "run.json") == manifest_pin
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(trace) == trace_pin
    histories = defaultdict(dict)
    for episode, frame, ram in carry.observed(folder):
        if 6908 <= frame <= 6921 and episode != "baseline":
            histories[episode][frame] = ram
    later = []
    for episode, samples in sorted(histories.items()):
        candidate = folder / "candidates" / f"{episode}.fm2"
        assert carry.digest(candidate) == receipt["candidate_sha256"][candidate.name]
        later.append((candidate, samples))
    assert len(later) == 64
    return tiles, [(movie, west)], later, pins


def move(before, pad, vertical, tiles):
    pose, camera, timer = before
    assert not timer and pose.x16 // 16 - camera == 112
    moved = hold.contact.motion(pose, pad)
    camera += max(0, moved.x16 // 16 - pose.x16 // 16)
    y, speed_y, *_ = vertical
    hit = handoff.probe(tiles, moved.x16, y, speed_y >= 0)
    moved = replace(moved, collision=255)
    if hit == "deep" and moved.speed >= 0 and moved.moving == 1:
        return hold.contact.physics.impede(moved, 1), camera, 16
    if hit == "air":
        return moved, camera, 0
    return None


def opening(group, controls, tiles):
    launch, branch, contact, target_camera, minimum = group
    profile = dict(handoff.arc(launch, 11, contact + 7))
    prior, active, checks, checked, peak = set(), {}, 0, 0, 0
    for movie, samples in controls:
        before = side.state(samples[branch])
        active.setdefault(before, (branch, movie, b""))
        for frame in range(branch + 1, contact + 1):
            observed = samples[frame]
            assert all(observed[addr] == 0 for addr in (0x723, 0x704, 0x3A1))
            assert handoff.terrain(observed) == tiles
            predicted = move(before, observed[0x6FC], profile[frame], tiles)
            assert predicted == side.state(observed), (frame, predicted, side.state(observed))
            before = predicted
            checked += 1
        prior.add(before)
    for frame in range(branch + 1, contact + 1):
        following = {}
        a = 128 if frame < launch + 11 else 0
        for before, (start, movie, path) in active.items():
            for raw in side.AIR:
                pad = raw | a
                checks += 1
                assert checks <= BUDGET
                after = move(before, pad, profile[frame], tiles)
                if after is None:
                    continue
                pose, camera, timer = after
                if timer and frame == contact and camera == target_camera and pose.x16 + 16 >= minimum:
                    following.setdefault(after, (start, movie, path + bytes((pad,))))
                if not timer and frame < contact and 0 <= pose.speed <= 40 and camera <= target_camera:
                    if pose.x16 + 40 * (contact - frame) >= minimum:
                        following.setdefault(after, (start, movie, path + bytes((pad,))))
        active = following
        peak = max(peak, len(active))
        assert peak <= WIDTH
    novel = {state: path for state, path in active.items() if state not in prior}
    summary = dict(previous_contacts=len(prior), matching_control_updates=checked,
                   contacts=len(active), new_contacts=len(novel), advances=checks, peak=peak)
    return novel, profile, summary


def feet(active, profile, contact):
    advances, peak = 0, 0
    for frame in range(contact + 1, contact + 7):
        following = {}
        for before, (branch, movie, path) in active.items():
            for raw in side.AIR:
                after = steering.foot_step(before, raw, profile[frame][0])
                advances += 1
                if after is not None:
                    following.setdefault(after, (branch, movie, path + bytes((raw,))))
        active = following
        peak = max(peak, len(active))
        assert peak <= WIDTH and advances <= BUDGET
    return active, dict(advances=advances, peak=peak, handoffs=len(active))


def west_side(states, vertical, tiles):
    y, speed_y, *_ = vertical
    checks, left_probes, east_corrections = 0, 0, 0
    farthest_x = 0
    for pose, _, _ in states:
        for raw in side.AIR:
            moved = hold.contact.motion(pose, raw)
            hit = handoff.probe(tiles, moved.x16, y, speed_y >= 0)
            checks += 1
            farthest_x = max(farthest_x, moved.x16)
            if hit == "left":
                left_probes += 1
                east_corrections += moved.speed <= 0
    return dict(advances=checks, y=y, farthest_pre_side_x=farthest_x / 16,
                left_probes=left_probes, east_corrections=east_corrections)


def run():
    tiles, west, later, pins = sources()
    report = dict(controls=pins)
    checks = 0
    for label, group, controls in (("west", WEST, west), ("later", LATER, later)):
        contact = group[2]
        novel, profile, initial = opening(group, controls, tiles)
        states, continued = feet(novel, profile, contact)
        checks += initial["advances"] + continued["advances"]
        report[label] = dict(opening=initial, feet=continued)
        if label == "west" and states:
            best = max(states, key=lambda state: state[0].x16)
            report[label]["f6920_x"] = best[0].x16 / 16
            report[label]["shortage_sixteenths"] = 798 * 16 - best[0].x16
            next_side = west_side(states, profile[6921], tiles)
            report[label]["f6921_side"] = next_side
            checks += next_side["advances"]
        if label == "later":
            result = steering.recover(states, checks)
            checks += result["advances"]
            report[label]["recovery"] = result
            assert result["peak"] <= WIDTH
    assert checks <= BUDGET
    report["checks"] = checks
    return report


def export(model):
    leaders = [lead for lead in model["later"]["recovery"]["best"]
               if not lead["hopped"] and lead["x"] > 812.6875]
    for idx, leader in enumerate(leaders, 1):
        _, lines, indices, _ = hold.h.read_movie(ROOT / leader["parent"])
        pads = leader["masks"] + [193 if f == 6944 else 65 for f in range(leader["frame"] + 1, 6983)]
        edits = [dict(frame=frame, length=1, buttons=hold.contact.fm2_pad(pad))
                 for frame, pad in enumerate(pads, leader["branch"] + 1)]
        (OUT / f"leader-{idx}.fm2").write_bytes(hold.h.edited_movie(lines, indices, dict(edits=edits)))
    return leaders


def checkpoint(frame, ram):
    x, camera = carry.x16(ram), carry.camera(ram)
    return dict(frame=frame, x=x / 16, y=ram[0xCE], camera=camera, gap=x // 16 - camera,
                speed=ram[0x57], force=ram[0x705], side_timer=ram[0x785])


def check_replay(leader, actual, tiles, archive):
    launch, branch, contact, _, _ = LATER
    assert actual[branch] == archive[branch]
    profile = dict(handoff.arc(launch, 11, contact + 6))
    current = side.state(actual[branch])
    for frame, pad in enumerate(leader["masks"], branch + 1):
        if frame <= contact:
            current = move(current, pad, profile[frame], tiles)
        elif frame <= contact + 6:
            current = steering.foot_step(current, pad, profile[frame][0])
        else:
            current = side.step(current, pad, frame)
        assert current == side.state(actual[frame]), (frame, current, side.state(actual[frame]))
    return len(leader["masks"])


def report(model):
    leaders = export(model)
    tiles, _, archived_starts, _ = sources()
    start_samples = {movie: samples for movie, samples in archived_starts}
    control, control_hash = carry.pin_samples(CONTROL, OUT / "pin-control")
    archive, _ = carry.pin_samples(CONTROL, handoff.ARCHIVE / "E220/fceux-refined-hold-001")
    assert control == archive
    frames = (6915, 6921, 6923, 6934, 6938, 6943, 6982)
    playback = dict(control_sha256=control_hash, control_matches=len(control),
                    control=[checkpoint(f, control[f]) for f in frames[1:]], leaders=[])
    for idx, leader in enumerate(leaders, 1):
        name = f"leader-{idx}"
        movie = OUT / f"{name}.fm2"
        actual, trace_hash = carry.pin_samples(movie, OUT / f"pin-{name}")
        held = checkpoint(6938, actual[6938])
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (
            leader["x"], 681, leader["raw_speed"], 1)
        assert actual[6982][0x0E] == 8
        playback["leaders"].append(dict(model=leader, movie_sha256=carry.digest(movie),
                                        trace_sha256=trace_hash,
                                        matching_model_updates=check_replay(
                                            leader, actual, tiles, start_samples[ROOT / leader["parent"]]),
                                        checkpoints=[checkpoint(f, actual[f]) for f in frames]))
        if idx == 1:
            retained = HERE / "candidates" / "refined-stacked-strip.fm2"
            retained.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, retained)
    model["later"]["recovery"]["best"] = model["later"]["recovery"]["best"][:2]
    return dict(model, playback=playback)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("model", "export", "report"), default="model", nargs="?")
    stage = parser.parse_args().stage
    if stage == "model":
        print(json.dumps(run(), indent=2))
    elif stage == "export":
        print(f"Exported {len(export(carry.load(OUT / 'model.json')))} new NES controller tapes.")
    else:
        print(json.dumps(report(carry.load(OUT / "model.json")), indent=2))
