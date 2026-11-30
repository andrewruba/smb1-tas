#!/usr/bin/env python3
"""Replay E444's measured Super Mario Bros. controller candidates."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

from carry_later import END, GATE, OUT, START, coast, exact, phases, write


ROOT = Path(__file__).resolve().parents[2]


def leaders(report):
    selected = report["leaders"].copy()
    if report["stage"] == "initial":
        return selected
    for cohort in report["cohorts"]:
        if "interruption" in cohort or cohort["forces"] == [72]:
            continue
        launch = str(cohort["launch"])
        for camera, group in cohort["carry"].items():
            for row in (group["qualifiers"] or group["leaders"]).values():
                prior = selected[launch]
                score = row["held_offset"], row["bridge_x_upper"]
                previous = prior["held_offset"], prior["bridge_x_upper"]
                if score > previous or score == previous and prior["force_origin"] == 72:
                    selected[launch] = dict(camera=int(camera), **row)
    return selected


def plans(report):
    original = coast.input_rows(coast.PARENT)
    trials = {}
    for launch, best in sorted(leaders(report).items()):
        if best["held_offset"] < GATE:
            continue
        force = best["force_origin"]
        count = report["phase_sources"][str(force)]["coasts"] if force != 72 else 0
        omitted = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - count:]
        edits = {frame: "." + original[frame - 1][2][1:] for frame in omitted}
        edits.update((frame, phases.mask_text(mask)) for frame, mask in enumerate(best["masks"], START + 1))
        assert max(edits) == best["frame"]
        trials[f"launch-{launch}"] = edits
    return trials


def replay(stage):
    report = json.loads((OUT / f"{stage}.json").read_text())
    edits = plans(report)
    if not edits:
        return
    config = coast.configuration(edits)
    name = f"native-{stage}"
    write(OUT / f"{name}.json", config)
    subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT),
                    "--config", str(OUT / f"{name}.json"), "--out", str(OUT / name)],
                   cwd=ROOT, check=True)


def native_evidence(stage, report):
    folder = OUT / f"native-{stage}"
    receipt = json.loads((folder / "run.json").read_text())
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][trace.name] == coast.digest(trace)
    assert receipt["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    assert receipt["hashes_sha256"]["config"] == coast.digest(OUT / f"native-{stage}.json")
    edits = plans(report)
    assert receipt["counters"]["episodes"] == len(edits) + 1
    control = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT)
    best_by_launch = leaders(report)
    selected = {label: best_by_launch[label.split("-")[1]] for label in edits}
    observed, first_stop, matched = {}, {}, 0
    dates = {START, 6939, 6940, 6941, 6942, 6963, END} | {row["frame"] for row in selected.values()}
    for label, frame, ram in coast.rows(trace):
        if label == "baseline" and frame in control:
            assert ram == control[frame]
            matched += 1
        if label in {"baseline", *edits} and frame in dates:
            observed.setdefault(label, {})[frame] = coast.pose(frame, ram)
        if label in edits and ram[0x785] == 16 and START < frame <= END and label not in first_stop:
            first_stop[label] = coast.pose(frame, ram)
    source = coast.input_rows(coast.PARENT)
    results = {}
    for label, best in selected.items():
        movie = folder / "candidates" / f"{label}.fm2"
        sha = coast.digest(movie)
        assert sha == receipt["candidate_sha256"][movie.name]
        for frame, (candidate, parent) in enumerate(zip(coast.input_rows(movie), source, strict=True), 1):
            assert candidate[:2] == parent[:2] and candidate[3:] == parent[3:]
            assert candidate[2] == edits[label].get(frame, parent[2])
        records = observed[label]
        held, stop = records[best["frame"]], first_stop[label]
        assert (stop["frame"], stop["y"], stop["speed"], stop["collision"]) == (
            int(label.split("-")[1]) + 16, 118, 0, 254)
        assert records[START]["force"] == best["force_origin"]
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (
            best["x"], best["camera"], best["raw"], 1)
        results[label] = dict(movie_sha256=sha, first_stop=stop, frames=records,
                              held_delta_sixteenths=round(16 * (held["x"] - held["camera"] - GATE)),
                              bridge_delta_sixteenths=round(16 * (records[END]["x"] - observed["baseline"][END]["x"])))
    return dict(counters=receipt["counters"], matched_controls=matched, trace_sha256=coast.digest(trace),
                baseline=observed["baseline"], results=results)


def pinned_gain():
    label = "launch-6926"
    pairs, proof = {}, {}
    for stage, name in (("initial", "pin-stock-6926"), ("all", "pin-force-68-6926")):
        folder = OUT / f"native-{stage}"
        movie = folder / "candidates" / f"{label}.fm2"
        pinned = exact.pinned(f"E444/{name}", movie)
        native = {f: ram for label_in_trace, f, ram in coast.rows(folder / "trace.csv")
                  if label_in_trace == label and f in pinned}
        assert len(native) == 46 and all(pinned[f] == ram for f, ram in native.items())
        pairs[stage] = pinned
        receipt = json.loads((OUT / name / "validation.json").read_text())
        proof[stage] = dict(movie_sha256=receipt["hashes"]["movie"],
                            trace_sha256=receipt["trace_sha256"], matched_native_updates=len(native),
                            frames={f: coast.pose(f, pinned[f]) for f in (START, 6942, 6950, 6965, 6970, END)})
    old, new = pairs["initial"], pairs["all"]
    assert list(old) == list(new) == list(range(START, END + 1))
    delta = {f: coast.world_x(new[f]) - coast.world_x(old[f]) for f in old}
    approach_gain = max(delta[f] for f in delta if f < 6942)
    assert approach_gain == 19 and delta[6939] == 0
    lead = [f for f in delta if f >= 6942 and delta[f]]
    assert lead == list(range(6970, END + 1))
    assert all(coast.world_x(new[f]) - coast.world_x(old[f]) == 1 for f in lead)
    checkpoint = proof["all"]["frames"][END]
    assert (checkpoint["x"], checkpoint["speed"], checkpoint["separation"]) == (910.875, 39, 131)
    candidate = Path(__file__).with_name("candidates") / "force-68-late-bridge.fm2"
    if candidate.exists():
        assert coast.digest(candidate) == proof["all"]["movie_sha256"]
    return dict(approach_peak_sixteenths=approach_gain, approach_rejoin=6939,
                first_retained_gain=lead[0], last_observed_gain=lead[-1], gain_sixteenths=1, runs=proof)


def report():
    result = {}
    for stage in ("initial", "all"):
        path = OUT / f"{stage}.json"
        if not path.exists():
            continue
        model = json.loads(path.read_text())
        compact = {key: value for key, value in model.items() if key not in ("cohorts", "phase_sources")}
        compact["cohorts"] = [{key: value for key, value in row.items() if key != "carry"} for row in model["cohorts"]]
        result[stage] = dict(model=compact)
        if (OUT / f"native-{stage}/run.json").exists():
            result[stage]["native"] = native_evidence(stage, model)
    assert sum(row.get("native", {}).get("counters", {}).get("emulated_frames", 0)
               for row in result.values()) <= 15_000
    if (OUT / "pin-force-68-6926/validation.json").exists():
        result["pinned_gain"] = pinned_gain()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("replay-initial", "replay-all", "report"))
    action = parser.parse_args().action
    if action == "report":
        print(json.dumps(report(), sort_keys=True, indent=2))
    else:
        replay(action.split("-")[1])
