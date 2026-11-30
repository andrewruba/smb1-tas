#!/usr/bin/env python3
"""Measure Mario's stock frame-6944 strip hold and its local controller continuation."""

import argparse
from dataclasses import replace
import json
from itertools import product
from pathlib import Path
import shutil
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E456"
sys.path[:0] = [str(HERE.parent / name) for name in (
    "E449-four-two-complete-later-strip-phases",
    "E423-four-two-late-first-deep-strip-reset",
)]
import late
from remaining import Comparison, Opening, OpeningWidth, exact, phases

LAUNCH, STOP, CAMERA = 6928, 6944, 745
coast = phases.coast
START, END = exact.START, exact.END
STOCK = 72
FORCES = tuple(range(0, 256, 4))
CHECK_LIMIT, SECONDS = 85_000_000, 200
GROUP_SIZE = 8
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
HELD_BASE = 131.75


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


class Movement(Comparison):
    def __init__(self, tiles, check_limit=CHECK_LIMIT, seconds=SECONDS):
        super().__init__(tiles)
        self.check_limit = check_limit
        self.seconds = seconds

    def count(self, phase, number):
        self.moves[phase] += number
        if self.moves.total() > self.check_limit:
            raise exact.deep.LimitReached("movement budget")
        if monotonic() - self.started >= self.seconds:
            raise exact.deep.LimitReached("time budget")


def ranking(lead):
    return lead["held_offset"], lead["bridge_x_upper"], lead["raw"]


def model():
    previous, tiles = late.controls()
    geometry = load(Path(late.__file__).with_name("evidence.json"))
    matches = [row for row in geometry["screen"]["qualifying"]
               if (row["launch"], row["first_frame"], row["camera"]) == (LAUNCH, STOP, CAMERA)]
    assert len(matches) == 1 and matches[0]["a_hold"] == [11]
    control = exact.exact_control(tiles)
    base, camera, archive = phases.starting_poses(tuple(force for force in FORCES if force != STOCK))
    roots = {STOCK: base} | {force: row[0] for force, row in archive.items()}
    exact.FIRST_CAMERAS = (CAMERA,)

    comparison = Movement(tiles)
    opener = Opening(comparison)
    reference = exact.Comparison(tiles)
    expected = reference.opening(LAUNCH, (base, camera))
    first = opener.run(LAUNCH, {STOCK: base}, camera)
    assert first.keys() == expected.keys()
    assert all(first[key] == bytes((STOCK,)) + mask for key, mask in expected.items())
    del expected
    checks = reference.moves["opening"]

    pending = [list(FORCES[index:index + GROUP_SIZE]) for index in range(0, len(FORCES), GROUP_SIZE)]
    pending = [(STOCK,)] + [tuple(force for force in group if force != STOCK) for group in pending]
    seen, completed, cohorts, leaders = set(), set(), [], {}
    bound = comparison.backward_bound()
    while pending:
        forces = pending.pop(0)
        before = comparison.moves.copy()
        opener.peak = 0
        row = dict(forces=forces)
        try:
            contacts = first if forces == (STOCK,) else opener.run(LAUNCH, {force: roots[force] for force in forces}, camera)
            unique = {key: data for key, data in contacts.items() if key not in seen}
            carry = comparison.carry(LAUNCH, unique, bound)
            row.update(contacts=len(contacts), new_contacts=len(unique),
                       terminals=carry["terminal_counts"].get(CAMERA, 0))
            lead = (carry["qualifiers"] or carry["leaders"]).get(CAMERA)
            if lead:
                lead["force_origin"] = lead["masks"].pop(0)
                row["leader"] = lead
                label = "stock" if forces == (STOCK,) else "alternate"
                if label not in leaders or ranking(lead) > ranking(leaders[label]):
                    leaders[label] = lead
            completed.update(forces)
            seen.update(unique)
        except OpeningWidth:
            row["interruption"] = "opening layer cap"
            if len(forces) > 1:
                cut = len(forces) // 2
                pending[:0] = [forces[:cut], forces[cut:]]
        except exact.deep.LimitReached as error:
            row["interruption"] = str(error)
            if "budget" in str(error):
                pending.clear()
        row.update(checks=dict(comparison.moves - before), peak_opening=opener.peak)
        cohorts.append(row)
        print(forces, row.get("leader", {}).get("held_offset"), row.get("interruption", "complete"),
              flush=True, file=sys.stderr)
    return dict(controls=control, terrain_cells=previous["tile_cells"], geometry=matches[0],
                original_opener_checks=checks, matched_stock_paths=len(first), checks=dict(comparison.moves),
                cohorts=cohorts, completed_forces=sorted(completed),
                uncompleted_forces=sorted(set(FORCES) - completed), distinct_contact_states=len(seen),
                peak_carry=comparison.peak, leaders=leaders,
                coast_counts={force: source[1] for force, source in archive.items()})


def upper_bound():
    _, tiles = late.controls()
    base, _, _ = phases.starting_poses(())
    comparison = Movement(tiles, 12_000_000, 65)
    bound = comparison.backward_bound()
    first = (CAMERA + 111) * 16
    roots = product((1, 2), (0, 1))
    groups = []
    for facing, running in roots:
        contacts = {(replace(base, x16=first + fraction, speed=0, force=force, cache=cached,
                             moving=1, facing=facing, collision=254, state=1, running=running, timer=0),
                     CAMERA, 16): b""
                    for fraction, force, cached in product(range(16), FORCES, range(41))}
        row = dict(facing=facing, running_nonzero=bool(running), granted_states=len(contacts))
        groups.append(row)
        try:
            result = comparison.carry(LAUNCH, contacts, bound)
            lead = result["leaders"].get(CAMERA)
            if lead:
                row["leader"] = {key: value for key, value in lead.items() if key != "masks"}
            row["terminals"] = result["terminal_counts"].get(CAMERA, 0)
        except exact.deep.LimitReached as error:
            row["interruption"] = str(error)
            break
    return dict(groups=groups, checks=dict(comparison.moves), peak_carry=comparison.peak)


def plans(report):
    original = coast.input_rows(coast.PARENT)
    trials = {}
    for label, lead in report["leaders"].items():
        force, held = lead["force_origin"], lead["frame"]
        count = 0 if force == STOCK else report["coast_counts"][str(force)]
        omitted = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - count:]
        base = {frame: "." + original[frame - 1][2][1:] for frame in omitted}
        base.update((frame, phases.mask_text(mask)) for frame, mask in enumerate(lead["masks"], START + 1))
        assert max(base) == held
        base.update({frame: "R.....B." for frame in range(held + 1, END + 1)})
        trials[label] = base
        for delay, prep, hold in product(range(1, 8), ("left", "leftb", "direct"), (1, 2, 4, 6)):
            turn = held + delay
            jump = turn + (prep != "direct")
            if jump > END:
                continue
            change = {frame: "R.....BA" for frame in range(jump, min(jump + hold, END + 1))}
            if prep != "direct":
                change[turn] = ".L....B." if prep == "leftb" else ".L......"
            trials[f"{label}-{prep}-{turn}-a{hold}"] = base | change
    assert len(trials) <= 170
    return trials


def native(report):
    config = coast.configuration(plans(report))
    config["trace_windows"] = [dict(start_frame=START, end_frame=END)]
    assert config["limits"]["max_emulated_frames"] <= 35_000
    path = OUT / "gameplay.json"
    save(path, config)
    subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT),
                    "--config", str(path), "--out", str(OUT / "native")], cwd=ROOT, check=True)


def qualifies(bridge):
    return bridge["speed"] == 40 and bridge["x"] >= 911.625 and bridge["separation"] >= 132


def inspect(report):
    folder = OUT / "native"
    receipt = load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][trace.name] == coast.digest(trace)
    assert receipt["hashes_sha256"]["config"] == coast.digest(OUT / "gameplay.json")
    assert receipt["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    pinned = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT)
    edits = plans(report)
    assert receipt["counters"]["episodes"] == len(edits) + 1
    rows = {label: {} for label in edits}
    matches = 0
    for label, frame, ram in coast.rows(trace):
        if label == "baseline" and frame in pinned:
            assert ram == pinned[frame], frame
            matches += 1
        elif label in rows:
            rows[label][frame] = ram
    assert matches > 0
    outcomes = {}
    for label, snapshots in rows.items():
        group = label.split("-")[0]
        lead = report["leaders"][group]
        assert snapshots.keys() == set(range(START, END + 1))
        first = next(frame for frame, ram in snapshots.items() if ram[0x785] == 16)
        stop, held, bridge = (coast.pose(frame, snapshots[frame]) for frame in (first, lead["frame"], END))
        assert (first, stop["y"], stop["camera"], stop["collision"], stop["speed"]) == (STOP, 118, CAMERA, 254, 0)
        assert snapshots[START][0x705] == lead["force_origin"]
        assert (held["x"], held["speed"], held["camera"], held["side_timer"]) == (lead["x"], lead["raw"], CAMERA, 1)
        assert all(snapshots[frame] == rows[group][frame] for frame in range(START, lead["frame"] + 1))
        delta = coast.world_x(snapshots[END]) - coast.world_x(rows[group][END])
        outcomes[label] = dict(stop=stop, held=held, bridge=bridge, delta_sixteenths=delta)
    passing = [label for label, result in outcomes.items() if qualifies(result["bridge"])]
    eligible = [label for label, result in outcomes.items()
                if result["held"]["x"] - CAMERA > HELD_BASE or (result["delta_sixteenths"] > 0
                    and result["bridge"]["separation"] == outcomes[label.split("-")[0]]["bridge"]["separation"])]
    best = max(passing or eligible, key=lambda label: (outcomes[label]["held"]["x"], outcomes[label]["bridge"]["x"],
                                                       outcomes[label]["bridge"]["speed"]), default=None)
    controls = {label: outcomes[label] for label in report["leaders"]}
    return rows, outcomes, dict(matched_control_samples=matches, controls=controls, passing=passing, best=best,
                                tapes=len(edits), counters=receipt["counters"], trace_sha256=coast.digest(trace))


def selected(report, run_pin):
    rows, outcomes, result = inspect(report)
    best = result["best"]
    if not best:
        return result
    baseline = best.split("-")[0]
    result["best_playback"] = outcomes[best]
    parent = coast.input_rows(coast.PARENT)
    for label in dict.fromkeys((baseline, best)):
        movie = OUT / "native/candidates" / f"{label}.fm2"
        edits = plans(report)[label]
        for date, (changed, original) in enumerate(zip(coast.input_rows(movie), parent, strict=True), 1):
            assert changed[:2] == original[:2] and changed[3:] == original[3:]
            assert changed[2] == edits.get(date, original[2])
        archive = OUT / ("pin-" + label)
        if run_pin:
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                            "--out", str(archive), "--start", str(START), "--end", str(END)], cwd=ROOT, check=True)
        pinned = exact.pinned(str(archive.relative_to(OUT.parent)), movie)
        assert rows[label] == pinned
        result.setdefault("pinned", {})[label] = dict(movie_sha256=coast.digest(movie), matched_samples=len(pinned),
            trace_sha256=coast.digest(archive / "trace.csv"))
        if label == best:
            retained = HERE / "candidates" / movie.name
            if run_pin:
                retained.parent.mkdir(exist_ok=True)
                shutil.copyfile(movie, retained)
            assert coast.digest(retained) == coast.digest(movie)
    result["first_positive"] = next((frame for frame in rows[best]
        if coast.world_x(rows[best][frame]) > coast.world_x(rows[baseline][frame])), None)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("model", "upper-bound", "native", "pin", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    model_path = OUT / "model.json"
    bound_path = OUT / "upper-bound.json"
    if stage == "model":
        save(model_path, model())
    elif stage == "upper-bound":
        save(bound_path, upper_bound())
    elif stage == "native":
        native(load(model_path))
    else:
        previous = load(model_path)
        playback = selected(previous, stage == "pin")
        compact = {key: value for key, value in previous.items() if key not in ("coast_counts", "cohorts")}
        compact["groups"] = [{key: value for key, value in group.items() if key != "leader"}
                             for group in previous["cohorts"]]
        compact_report = dict(model=compact, playback=playback)
        if bound_path.is_file():
            compact_report["upper_bound"] = load(bound_path)
        print(json.dumps(compact_report, indent=2, sort_keys=True))
