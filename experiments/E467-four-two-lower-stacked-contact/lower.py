#!/usr/bin/env python3
"""Check the first lower stacked brick with stock NES Mario controller inputs."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E467"
sys.path.insert(0, str(HERE.parent / "E461-four-two-stacked-strip-release-phase"))
import release

coast, carry, handoff = release.coast, release.carry, release.handoff
MOVIE = HERE.parent / "E218-four-two-first-strip-coast/candidates/west-camera-coast.fm2"
ARCHIVE = OUT.parent / "E218/fceux-hold-001"
FIRST, HORIZON, BRIDGE = 6896, 6944, 6982
CAMERA, RB, LB, B = 681, "R.....B.", ".L....B.", "......B."


def plans():
    comparison = {"right-run-off": dict.fromkeys(range(FIRST + 1, HORIZON + 1), RB)}
    for launch, held, prep, coast_age in product(range(6898, 6904), range(1, 8), (RB, LB), (0, 3, 5)):
        label = f"j{launch}-a{held}-p{int(prep == LB)}-c{coast_age}"
        rows = dict.fromkeys(range(FIRST + 1, HORIZON + 1), RB)
        rows[launch - 1] = prep
        if coast_age:
            rows[launch + coast_age] = B
        for frame in range(launch, launch + held):
            rows[frame] = rows[frame][:-1] + "A"
        comparison[label] = rows
    assert len(comparison) == 253
    return comparison


def controls():
    tiles, _, proof = handoff.controls()
    samples, sha = carry.pin_samples(MOVIE, ARCHIVE)
    assert sha == proof["E218"]["trace_sha256"]
    seed = coast.pose(FIRST, samples[FIRST])
    assert (seed["x"], seed["y"], seed["speed"], seed["camera"], seed["state"]) == (748.0625, 112, 40, 636, 0)
    assert [tiles[x, y] for y, x in product((80, 144), (784, 800, 816, 832))] == [0, 192, 192, 0] * 2
    return samples, dict(original_sha256=carry.digest(MOVIE), trace_sha256=sha, start=seed)


def native(label, candidates, end, run):
    pinned, proof = controls()
    folder, config_path = OUT / label, OUT / f"{label}.json"
    if run:
        config = coast.configuration(candidates)
        config.update(branch_frame=FIRST, end_frame=end,
                      trace_windows=[dict(start_frame=FIRST, end_frame=end)],
                      milestones=[dict(id="first-brick", kind="diagnostic", start_frame=6908, end_frame=6921,
                                       when={"0x0785": 16})])
        config["limits"]["max_emulated_frames"] = FIRST + (len(candidates) + 2) * (end - FIRST)
        assert config["limits"]["max_emulated_frames"] <= (19_200 if label == "opening" else 27_000)
        config_path.write_text(json.dumps(config, indent=2) + "\n")
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(MOVIE),
                        "--config", str(config_path), "--out", str(folder)], cwd=ROOT, check=True)
    receipt = carry.load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["config"] == carry.digest(config_path)
    assert receipt["hashes_sha256"]["movie"] == carry.digest(MOVIE)
    assert receipt["outputs_sha256"][trace.name] == carry.digest(trace)
    assert receipt["counters"]["episodes"] == len(candidates) + 1
    observed = {trial: {} for trial in ("baseline", *candidates)}
    for label, frame, ram in coast.rows(trace):
        observed[label][frame] = ram
    timesteps = set(range(FIRST, end + 1))
    assert all(tape.keys() == timesteps and tape[FIRST] == pinned[FIRST] for tape in observed.values())
    assert all(pinned[f] == ram for f, ram in observed.pop("baseline").items())
    return observed, dict(control=proof, matched_control=len(timesteps), trace_sha256=carry.digest(trace),
                          counters=receipt["counters"])


def contacts(samples):
    date = next((f for f, ram in samples.items() if ram[0x785] == 16 and ram[0x57] == 0), None)
    first = coast.pose(date, samples[date]) if date is not None else None
    before = date if date is not None else HORIZON
    head = next((f for f in range(FIRST + 1, before + 1)
                 if carry.signed(samples[f - 1][0x9F]) < 0 and samples[f][0x9F] == 1), None)
    last = next((f for f, ram in samples.items() if ram[0x785] == 1 and date is not None and f > date), None)
    held = coast.pose(last, samples[last]) if last is not None else None
    ground = next((f for f, ram in samples.items() if f >= 6910 and ram[0x1D] == 0
                   and ram[0xCE] in (112, 176) and coast.world_x(ram) >= 788 * 16), None)
    return dict(first=first, head=head, held=held, ground=coast.pose(ground, samples[ground]) if ground else None)


def eligible(description, samples):
    first = description["first"]
    return bool(first and 117 <= first["y"] <= 135 and first["camera"] == CAMERA and first["collision"] == 254
                and carry.signed(samples[first["frame"]][0x9F]) >= 0 and description["head"] is None)


def followup(before, observed, candidates):
    ranked = sorted((label for label, result in before.items() if eligible(result, observed[label])),
                    key=lambda label: (before[label]["first"]["frame"], -before[label]["first"]["x"], label))
    roots = {}
    for label in ranked:
        first = before[label]["first"]
        ram = observed[label][first["frame"]]
        key = first["frame"], coast.world_x(ram), tuple(ram[a] for a in (0x705, 0x9F, 0x433, 0x416, 0x33, 0x45))
        roots.setdefault(key, label)
    configs = {}
    for label in list(roots.values())[:4]:
        frame = before[label]["first"]["frame"]
        opening = {date: pad for date, pad in candidates[label].items() if date <= frame}
        for left, restart, hop in product((1, 2), range(3, 8), (False, True)):
            pads = {f: (RB if f >= frame + restart else B) for f in range(frame + 1, BRIDGE + 1)}
            pads[frame + left] = LB
            if hop:
                pads[6944] = "R.....BA"
            configs[f"{label}-left{left}-run{restart}-hop{int(hop)}"] = opening | pads
    assert len(configs) <= 80
    return configs, len(roots)


def prior_descents():
    e130 = HERE.parent / "E130-four-two-shelf-descent"
    receipt = carry.load(e130 / "evidence.json")["batches"]
    samples = {}
    for name in ("descent", "early-descent"):
        folder = OUT.parent / "E130" / f"{name}-001"
        trace, manifest = folder / "trace.csv", folder / "run.json"
        expected = receipt[name]
        assert carry.digest(manifest) == expected["manifest_sha256"]
        assert carry.digest(trace) == expected["outputs_sha256"]["trace.csv"]
        first = {}
        for label, frame, ram in coast.rows(trace):
            if ram[0x785] == 16 and ram[0x57] == 0 and 775 * 16 <= coast.world_x(ram) < 832 * 16:
                first.setdefault(label, coast.pose(frame, ram))
        lower = [r for r in first.values() if 117 <= r["y"] <= 135]
        samples[name] = dict(first_stops=len(first), lower_stops=len(lower),
                             farthest_camera=max(r["camera"] for r in lower),
                             trace_sha256=carry.digest(trace))
    return samples


def lower_bound(runoff):
    gravity = handoff.gravity

    def path(cached, held):
        state = (112, *gravity.leap(cached)[1:])
        motion = [state]
        for age in range(100):
            state = gravity.fall(state, age < held)
            motion.append(state)
            if state[0] >= 176 and state[1] >= 0:
                return tuple(motion)
        raise ValueError("Vertical profile did not reach lower support")

    profiles = {}
    for cached in (0, 16, 25):
        assert path(cached, 40) == path(cached, 80)
        arcs = {path(cached, held) for held in range(1, 41)}
        cross = [(a[0], b[0]) for arc in arcs for a, b in zip(arc, arc[1:]) if a[0] < 112 <= b[0]]
        assert cross and max(b for _, b in cross) <= 116
        profiles[cached] = dict(profiles=len(arcs), crossing_updates=len(cross),
                                max_crossing_y=max(b for _, b in cross), max_rise_in_y=max(b - a for a, b in cross))
    late = {f: runoff[f][0xCE] for f in range(6903, 6913)}
    assert late[6903] == 112 and late[6912] == 132
    assert list(late.values()) == sorted(late.values())
    # X788 is the first column of the lower right foot. The left foot enters later.
    most_before_overlap = 788 * 16 - 1
    precontact = most_before_overlap + 40
    assert precontact // 16 - 112 == 678
    return dict(dry_classes=profiles, measured_runoff_y=late, first_foot_x=788,
                maximum_incoming_x=precontact / 16, maximum_camera=precontact // 16 - 112)


def report(stage):
    configs = plans()
    observed, metadata = native("opening", configs, HORIZON, stage == "opening")
    measured = {label: contacts(rows) for label, rows in observed.items()}
    groups = Counter((r["first"]["camera"], r["first"]["y"]) for r in measured.values() if r["first"])
    eligible_configs, roots = followup(measured, observed, configs)
    at_camera = [label for label, r in measured.items() if r["first"] and r["first"]["camera"] == CAMERA]
    best = max((r for r in measured.values() if r["held"]),
               key=lambda r: (r["held"]["x"] - r["held"]["camera"], -r["held"]["frame"]), default=None)
    result = dict(opening=metadata, contact_groups={f"{cam}/{y}": n for (cam, y), n in sorted(groups.items())},
                  first_contacts=sum(groups.values()), at_camera={name: measured[name] for name in at_camera},
                  lower_roots_at_camera=roots, highest_held=best, runoff=measured["right-run-off"],
                  followup=None)
    if not roots:
        result["lower_approach_bound"] = lower_bound(observed["right-run-off"])
        result["prior_descents"] = prior_descents()
    if eligible_configs and stage != "opening":
        follow_rows, detail = native("recovery", eligible_configs, BRIDGE, stage == "recovery")
        ranked = [{**contacts(tape), "bridge": coast.pose(BRIDGE, tape[BRIDGE]), "trial": label}
                  for label, tape in follow_rows.items()]
        ranked.sort(key=lambda row: (row["bridge"]["separation"], row["bridge"]["x"]), reverse=True)
        result["followup"] = dict(receipt=detail, leading=ranked[:4])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("opening", "recovery", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(report(stage), indent=2, sort_keys=True))
