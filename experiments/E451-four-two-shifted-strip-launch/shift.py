#!/usr/bin/env python3
"""Measure small controller-produced X shifts before the early second-strip jump."""

from collections import defaultdict
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E451"
HELPERS = HERE.parent


def helper(name, source):
    spec = spec_from_file_location(name, HELPERS / source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


phases = helper("shifted_strip_phases", "E438-four-two-second-strip-force-carry/carry_phases.py")
exact, coast, earlier = phases.exact, phases.coast, phases.earlier
VERIFY = HELPERS / "E105-eight-four-nearer-fish/verify.py"

FIRST, LOWER, LAUNCH, BRIDGE = 6886, 6921, 6924, 6982
REFERENCE_X16, HELD = 12969, 131.75


def controls():
    original, lower = coast.baseline()
    late = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT)
    assert lower[6921] == late[6921] and lower[6922] == late[6922]
    rows = {f: (lower if f <= LOWER else late)[f] for f in range(FIRST, BRIDGE + 1)}
    control = coast.pose(FIRST, rows[FIRST])
    assert (control["x"], control["y"], control["speed"], control["camera"]) == (723.0625, 107, 40, 611)
    pads = {date: sum(1 << i for i, button in enumerate(original[date - 1][2]) if button != ".")
            for date in range(FIRST, BRIDGE + 1)}
    return pads, rows


def seeds(pads):
    rows = [(date,) for date in range(6887, 6895)]
    rows += [(first, last) for first, last in combinations(range(6887, 6892), 2) if last - first >= 2]
    choices = {}
    for dates in rows:
        for coast_count in (0, 1, 3, 8):
            brakes = {f: (pads[f] & ~3) | 2 for f in dates}
            coasts = {f: pads[f] & ~3 for f in range(LOWER - coast_count + 1, LOWER + 1)}
            assert all(pads[f] & 3 == 1 for f in brakes | coasts)
            choices[f"left-{'-'.join(map(str, dates))}-coast-{coast_count}"] = brakes | coasts
    assert len(choices) == 56
    return choices


def playback(label, end, choices, budget, parent):
    folder, config_path = OUT / label, OUT / f"{label}.json"
    trials = [dict(id=case, edits=[dict(frame=date, length=1, buttons=phases.mask_text(pad))
                                  for date, pad in sorted(edits.items())]) for case, edits in choices.items()]
    checkpoint = dict(id="gameplay-at-horizon", kind="diagnostic", start_frame=end, end_frame=end,
                      when={"0x000e": 8, "0x075f": 3, "0x075c": 1})
    config = dict(schema_version=2, branch_frame=FIRST, end_frame=end, trials=trials, references={}, continuations=[],
                  milestones=[checkpoint], trace_windows=[dict(start_frame=FIRST, end_frame=end)],
                  limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=budget))
    if not folder.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(config, indent=2) + "\n")
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT),
                        "--config", str(config_path), "--out", str(folder)], cwd=ROOT, check=True, stdout=sys.stderr)
    receipt = json.loads((folder / "run.json").read_text())
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == config
    assert receipt["counters"]["control_replays"] == 1 and receipt["counters"]["emulated_frames"] <= budget
    assert receipt["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    assert receipt["outputs_sha256"]["trace.csv"] == coast.digest(trace)
    observations = defaultdict(dict)
    for case, date, ram in coast.rows(trace):
        observations[case][date] = ram
    assert observations.pop("baseline") == {f: parent[f] for f in range(FIRST, end + 1)}
    assert set(observations) == set(choices) and all(rows[FIRST] == parent[FIRST] for rows in observations.values())
    return observations, dict(counters=receipt["counters"], trace_sha256=coast.digest(trace))


def root_selection(observations, stock, expanded):
    observed = {}
    grouped = defaultdict(list)
    distinct = set()
    base, _, _ = exact.STRIP.state(stock)
    for case, rows in observations.items():
        ram = rows[LOWER]
        pose, camera, timer = exact.STRIP.state(ram)
        shift = REFERENCE_X16 - pose.x16
        observed[case] = dict(coast.pose(LOWER, ram), shift_sixteenths=shift)
        if shift not in (1, 2, 3) or pose != replace(base, x16=pose.x16, force=pose.force):
            continue
        if timer or pose.x16 // 16 - camera != 112 or exact.G.ram_vertical(ram) != exact.G.ram_vertical(stock):
            continue
        if (pose, camera) not in distinct:
            grouped[shift].append((case, pose, camera))
            distinct.add((pose, camera))
    for group in grouped.values():
        group.sort(key=lambda row: row[1].force)
    selected = []
    # Sample different force bands at each reachable X before filling a second band at the same X.
    for band in (0, 2, 1, 3):
        for shift, group in sorted(grouped.items()):
            row = group[min(len(group) - 1, (len(group) * band) // 4)]
            if row not in selected:
                selected.append(row)
    if expanded:
        selected.extend(row for group in grouped.values() for row in group if row not in selected)
        assert len(selected) == 11
    return observed, selected if expanded else selected[:8], {shift: len(group) for shift, group in grouped.items()}


def model(selected, stock, expanded):
    _, tiles = exact.deep.verified_controls()
    control = exact.exact_control(tiles)
    checks, seconds = (7_000_000, 100) if expanded else (6_000_000, 90)
    cmp = phases.Comparison(tiles, checks, seconds)
    bound = cmp.backward_bound()
    pose, camera, _ = exact.STRIP.state(stock)
    stock_contacts = cmp.opening(LAUNCH, (pose, camera))
    expected = json.loads((HELPERS / "E419-four-two-first-deep-strip-earlier-carry/evidence.json").read_text())
    assert phases.contact_counts(stock_contacts) == {int(k): v for k, v in expected["first_contacts"].items()}
    union, checked, carries = {}, {}, {}
    interruption = None
    try:
        for index, (case, pose, camera) in enumerate(selected):
            contacts = cmp.opening(LAUNCH, (pose, camera))
            novel = contacts.keys() - stock_contacts.keys()
            added = novel - union.keys()
            for key in contacts:
                if key in added:
                    union[key] = bytes((index,)) + contacts[key]
            checked[case] = dict(contacts=phases.contact_counts(contacts),
                                 new_to_control=phases.contact_counts(novel), added=phases.contact_counts(added))
        for camera in earlier.CAMERAS:
            group = {key: path for key, path in union.items() if key[1] == camera}
            result = cmp.carry(LAUNCH, group, bound)
            for leaders in (result["leaders"], result["qualifiers"]):
                for lead in leaders.values():
                    lead["seed"] = selected[lead["masks"].pop(0)][0]
            carries[camera] = dict(new_contacts=len(group), **result)
    except exact.deep.LimitReached as reason:
        interruption = str(reason)
    return dict(control=control, checks=dict(cmp.moves), peak=cmp.peak, interruption=interruption,
                checked=checked, carries=carries, novel_count=len(union))


def bridge_replay(result, prefix, sources, control, screen_only, batch):
    choices, leaders = {}, {}
    for camera, group in result["carries"].items():
        lead = group["qualifiers"].get(camera) or group["leaders"].get(camera)
        if lead is None or lead["held_offset"] < HELD:
            continue
        label = f"camera-{camera}"
        choices[label] = prefix[lead["seed"]] | {date: pad for date, pad in enumerate(lead["masks"], LOWER + 1)}
        leaders[label] = lead, camera
    if not choices:
        return None
    assert len(choices) <= 3
    variants, receipt = playback(batch, BRIDGE, choices, 9_000, control)
    measured = []
    for label, rows in variants.items():
        lead, camera = leaders[label]
        assert rows[LOWER] == sources[lead["seed"]][LOWER]
        held, finish = (coast.pose(f, rows[f]) for f in (lead["frame"], BRIDGE))
        live = rows[BRIDGE][0x0E] == 8
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (lead["x"], camera, lead["raw"], 1)
        measured.append(dict(case=label, held=held, bridge=finish, live=live,
                             x_gain=finish["x"] - coast.pose(BRIDGE, control[BRIDGE])["x"], prediction=lead))
    banked = [v for v in measured if v["live"] and v["bridge"]["separation"] >= 131
              and (v["x_gain"] > 0 or v["held"]["x"] - v["held"]["camera"] > HELD)]
    proof = None
    if banked and not screen_only:
        winner = max(banked, key=lambda v: (v["bridge"]["separation"], v["x_gain"]))
        label = winner["case"]
        movie = OUT / batch / "candidates" / f"{label}.fm2"
        folder = OUT / f"fceux-{batch}-{label}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(FIRST), "--end", str(BRIDGE)], cwd=ROOT, stdout=sys.stderr, check=True,
                           env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
        pinned = exact.pinned(f"E451/{folder.name}", movie)
        sha = coast.digest(folder / "trace.csv")
        assert variants[label] == pinned
        retained = HERE / "candidates" / f"shifted-strip-{batch}.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retained)
        proof = dict(movie=retained.relative_to(HERE).as_posix(), movie_sha256=coast.digest(movie), trace_sha256=sha,
                     matching_samples=len(pinned))
    return dict(receipt=receipt, measured=measured, pinned_gain=proof)


def run(screen_only, expanded):
    pads, control = controls()
    prefix = seeds(pads)
    observations, receipt = playback("roots", LOWER, prefix, 9_100, control)
    lower, selected, widths = root_selection(observations, control[LOWER], expanded)
    result = model(selected, control[LOWER], expanded)
    batch = "bridge-expanded" if expanded else "bridge"
    report = dict(movie_sha256=coast.digest(coast.PARENT), roots=receipt, distinct_by_shift=widths,
                  selected={case: lower[case] for case, _, _ in selected}, exact=result,
                  bridge=bridge_replay(result, prefix, observations, control, screen_only, batch))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="skip any independent FCEUX replay")
    parser.add_argument("--expanded", action="store_true", help="compare all eleven measured lower-floor states")
    options = parser.parse_args()
    print(json.dumps(run(options.screen_only, options.expanded), indent=2))
