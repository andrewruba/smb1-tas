#!/usr/bin/env python3
"""Check the stock NES stacked-brick handoff and its local controller release."""

import argparse
from itertools import combinations, product
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E461"
PARENT = HERE.parent / "E458-four-two-stacked-strip-contact-phase"
sys.path[:0] = [str(PARENT), str(HERE.parent / "E215-four-two-shelf-coast-force")]
import coast
from contact import carry, checkpoint, handoff

MOVIE = PARENT / "candidates/refined-stacked-strip.fm2"
OBSERVER = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
ARCHIVE = OUT.parent / "E458/pin-leader-1"
START, HOLD, BRIDGE, SHORE = 6934, 6938, 6982, 7055
HELD_PAD = ("........", "R.......", ".L......", "RL......",
            "......B.", "R.....B.", ".L....B.", "RL....B.")
AFTER_PAD = ("R.......", "R.....B.", ".L....B.", "RL....B.")
DOWN_PAD = ("..D.....", "R.D...B.")


def original():
    samples, sha = carry.pin_samples(MOVIE, ARCHIVE)
    prior = carry.load(PARENT / "evidence.json")["playback"]["leaders"][0]
    assert (sha, carry.digest(MOVIE)) == (prior["trace_sha256"], prior["movie_sha256"])
    before = checkpoint(HOLD, samples[HOLD])
    assert (before["x"], before["camera"], before["speed"], before["force"], before["side_timer"]) == (
        812.75, 681, 24, 140, 1)
    assert (samples[HOLD - 1][0x33], samples[HOLD - 1][0x45], samples[HOLD][0x6FC]) == (3, 1, 1)
    assert (coast.world_x(samples[BRIDGE]), samples[BRIDGE][0x57]) == (14630, 40)
    return samples, sha


def geometry():
    tiles, _, _ = handoff.controls()
    pinned, sha = original()
    assert all(handoff.terrain(pinned[frame]) == tiles for frame in range(6910, 6924))
    profiles = {}
    for length in range(1, 33):
        profile = tuple(handoff.arc(6899, length, 6945))
        profiles.setdefault(profile, []).append(length)
    first_states, rows = 0, []
    for profile, lengths in profiles.items():
        best, eligible = None, 0
        for index, (frame, (y, vy, *_)) in enumerate(profile):
            if not 53 <= y <= 63 or vy < 0:
                continue
            for x16 in range(793 * 16, 794 * 16):
                assert handoff.probe(tiles, x16, y, True) == "deep"
                first_states += 1
                feet, next_side = handoff.continue_feet(tiles, profile[index + 1:], x16)
                if not next_side:
                    continue
                gap = next_side["margin_ticks"]
                eligible += gap >= 0 and next_side["side"] == "left"
                if best is None or gap > best["side_margin_sixteenths"]:
                    best = dict(first=frame, y=y, feet=feet, side_frame=next_side["frame"], side_y=next_side["y"],
                                side_margin_sixteenths=gap)
        if best is not None:
            rows.append(dict(a_holds=lengths, best=best, left_probe_contacts=eligible))
    assert first_states <= 2048
    return dict(pinned_e458_sha256=sha, distinct_profiles=len(profiles), first_foot_states=first_states,
                profiles_with_side=rows)


def schedules():
    baseline = coast.input_rows(MOVIE)
    rows = {}
    for frame in range(START + 1, HOLD + 4):
        parent = baseline[frame - 1][2]
        choices = HELD_PAD if frame <= HOLD else AFTER_PAD
        rows[frame] = tuple(mask for mask in choices if mask != parent)
    histories = [((frame, mask),) for frame, masks in rows.items() for mask in masks]
    histories += [((frame, mask),) for frame in range(START + 1, HOLD + 1) for mask in DOWN_PAD]
    histories += [((start, a), (end, b)) for start, end in combinations(rows, 2)
                  for a, b in product(rows[start], rows[end])]
    assert len(histories) == len(set(histories)) <= 850
    return {f"trial-{index:04d}": dict(edits) for index, edits in enumerate(histories)}


def native():
    original()
    plans = schedules()
    config = coast.configuration(plans)
    config["branch_frame"] = START
    config["trace_windows"] = [dict(start_frame=START, end_frame=HOLD + 5),
                               dict(start_frame=BRIDGE, end_frame=BRIDGE)]
    config["milestones"] = [dict(id="camera-hold", kind="diagnostic", start_frame=HOLD, end_frame=HOLD,
                                 when={"0x0785": 1})]
    config["limits"]["max_emulated_frames"] = START + (len(plans) + 2) * (BRIDGE - START)
    assert config["limits"]["max_emulated_frames"] <= 48_000
    path = OUT / "screen.json"
    path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / "native")], cwd=ROOT, check=True)


def evaluate():
    folder = OUT / "native"
    receipt = carry.load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(MOVIE)
    assert receipt["hashes_sha256"]["config"] == carry.digest(OUT / "screen.json")
    assert receipt["outputs_sha256"][trace.name] == carry.digest(trace)
    pinned, _ = original()
    plans = schedules()
    observed = {label: {} for label in ["baseline", *plans]}
    for label, frame, data in coast.rows(trace):
        observed[label][frame] = data
    dates = set(range(START, HOLD + 6)) | {BRIDGE}
    assert receipt["counters"]["episodes"] == len(plans) + 1
    assert set(observed["baseline"]) == dates and all(pinned[frame] == observed["baseline"][frame] for frame in dates)
    stock_hold, stock_bridge = (checkpoint(f, pinned[f]) for f in (HOLD, BRIDGE))
    results = {}
    for label, plan in plans.items():
        snapshots = observed[label]
        assert snapshots.keys() == dates
        first = min(plan)
        assert all(snapshots[frame] == pinned[frame] for frame in dates if frame < first)
        held, bridge = (checkpoint(f, snapshots[f]) for f in (HOLD, BRIDGE))
        results[label] = dict(edits=plan, held=held, bridge=bridge)
    at_hold = [label for label, row in results.items() if row["held"]["camera"] == stock_hold["camera"]
               and row["held"]["side_timer"] == 1]
    passes = [label for label, row in results.items() if row["bridge"]["gap"] >= 132
              and row["bridge"]["speed"] == 40 and row["bridge"]["x"] >= 911.625]
    bridged = [label for label in at_hold if results[label]["held"]["x"] >= stock_hold["x"]
               and results[label]["bridge"]["gap"] >= stock_bridge["gap"]
               and results[label]["bridge"]["speed"] == 40 and results[label]["bridge"]["x"] > stock_bridge["x"]]
    near = [label for label in at_hold if results[label]["held"]["x"] > stock_hold["x"]]
    selected = max(passes or near or bridged, key=lambda label: (results[label]["held"]["x"],
                   results[label]["bridge"]["x"], -len(plans[label])), default=None)
    b_only = next(row for row in results.values() if row["edits"] == {HOLD: "R.....B."})
    return observed, selected, dict(counters=receipt["counters"], matched_control_samples=len(dates),
                                    max_held_x=max(results[label]["held"]["x"] for label in at_hold),
                                    bridge_advances=len(bridged), both_gates=len(passes),
                                    control=dict(held=stock_hold, bridge=stock_bridge),
                                    selected=results.get(selected), right_b_only=b_only,
                                    trace_sha256=carry.digest(trace))


def replay(tape, out, end):
    subprocess.run([sys.executable, "-B", str(OBSERVER), "--movie", str(tape), "--out", str(out),
                    "--start", str(START), "--end", str(end)], cwd=ROOT, check=True)


def shore(control, changed):
    def live(ram):
        return tuple(ram[a] for a in (0x75F, 0x75C, 0x0E, 0xB5)) == (3, 1, 8, 1)

    def lift(ram):
        return any(ram[0x0F + slot] and 0x24 <= ram[0x16 + slot] <= 0x2C and ram[0x3A2 + slot] < 128
                   for slot in range(6))

    def events(samples):
        after_bridge = range(BRIDGE + 1, SHORE + 1)
        platform = next((f for f in after_bridge if live(samples[f]) and lift(samples[f])), None)
        ground = next((f for f in after_bridge if live(samples[f]) and coast.world_x(samples[f]) >= 996 * 16
                       and samples[f][0xCE] == 176 and samples[f][0x1D] == 0), None)
        return dict(lift_support=platform, shore_support=ground)

    dates = [f for f in range(BRIDGE, SHORE + 1) if live(control[f]) and live(changed[f])]
    deltas = [coast.world_x(changed[f]) - coast.world_x(control[f]) for f in dates]
    return dict(common_live_frames=len(dates), last_common_frame=dates[-1], gap_range=[
        min(checkpoint(f, changed[f])["gap"] for f in dates), max(checkpoint(f, changed[f])["gap"] for f in dates)],
        delta_x16_range=[min(deltas), max(deltas)], control=events(control), selected=events(changed),
        last_control=checkpoint(dates[-1], control[dates[-1]]),
        last_selected=checkpoint(dates[-1], changed[dates[-1]]))


def report(stage):
    observed, winner, receipts = evaluate()
    if winner is not None:
        movie = OUT / f"native/candidates/{winner}.fm2"
        parent, edited = coast.input_rows(MOVIE), coast.input_rows(movie)
        winning_rows = schedules()[winner]
        for frame, (a, b) in enumerate(zip(parent, edited, strict=True), 1):
            assert a[:2] == b[:2] and a[3:] == b[3:] and b[2] == winning_rows.get(frame, a[2])
        playback = {}
        comparison = {}
        for name, tape in (("baseline", MOVIE), (winner, movie)):
            folder = OUT / f"pin-{name}"
            if stage == "pin":
                replay(tape, folder, BRIDGE)
            samples, sha = carry.pin_samples(tape, folder)
            assert all(samples[frame] == row for frame, row in observed[name].items())
            if name == "baseline":
                prior, _ = original()
                assert all(prior[frame] == ram for frame, ram in samples.items())
            comparison[name] = samples
            playback[name] = dict(movie_sha256=carry.digest(tape), trace_sha256=sha, samples=len(samples))
        a, b = comparison["baseline"], comparison[winner]
        changed = min(winning_rows)
        assert all(a[frame] == b[frame] for frame in range(START, changed))
        delta = {frame: coast.world_x(b[frame]) - coast.world_x(a[frame]) for frame in a}
        retained = HERE / "candidates/release-force.fm2"
        if stage == "pin":
            retained.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, retained)
        assert carry.digest(retained) == carry.digest(movie)
        receipts.update(pinned=playback, first_positive=next((f for f in delta if delta[f] > 0), None),
                        held_gain_sixteenths=delta[HOLD], bridge_gain_sixteenths=delta[BRIDGE],
                        first_raw40=next(f for f in b if b[f][0x57] == 40),
                        controls_first_raw40=next(f for f in a if a[f][0x57] == 40))
        receipts["camera_release"] = {
            f: dict(control=dict(checkpoint(f, a[f]), facing=a[f][0x33]),
                    selected=dict(checkpoint(f, b[f]), facing=b[f][0x33]))
            for f in (HOLD, HOLD + 1)}
        if stage == "carry":
            for name, tape in (("baseline", MOVIE), (winner, movie)):
                replay(tape, OUT / f"carry-{name}", SHORE)
        if (OUT / f"carry-{winner}/complete.txt").is_file():
            carried = {}
            for name, tape in (("baseline", MOVIE), (winner, movie)):
                samples, sha = carry.pin_samples(tape, OUT / f"carry-{name}")
                assert all(samples[f] == ram for f, ram in comparison[name].items())
                carried[name] = samples
                playback[name]["carry_trace_sha256"] = sha
            receipts["carry"] = shore(carried["baseline"], carried[winner])
    return dict(geometry=geometry(), release=receipts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "native", "pin", "carry", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    if stage == "native":
        native()
    else:
        result = geometry() if stage == "geometry" else report(stage)
        print(json.dumps(result, indent=2, sort_keys=True))
