#!/usr/bin/env python3
"""Compare alternate starting force phases on Mario's second 4-2 brick-strip jump."""

from collections import Counter
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = EXPERIMENTS.parent
OUT = ROOT / "local/experiments/E438"
MODEL_REPORT = OUT / "model.json"
REMAINING_REPORT = OUT / "remaining.json"
sys.path.insert(0, str(EXPERIMENTS / "E419-four-two-first-deep-strip-earlier-carry"))
import earlier


def load_coast_helper():
    path = EXPERIMENTS / "E215-four-two-shelf-coast-force/coast.py"
    spec = spec_from_file_location("second_strip_coast", path)
    helper = module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


coast = load_coast_helper()
exact = earlier.exact
START, END = exact.START, exact.END
PHASES = (4, 36, 68, 100, 132, 164, 196, 228)
CAP_CHECKS, CAP_SECONDS = 4_000_000, 90
HELD_OFFSET = 131.75
BUTTONS = "RLDUTSBA"
MOVIE = coast.PARENT


class Comparison(exact.Comparison):
    def __init__(self, tiles, max_checks, max_seconds):
        super().__init__(tiles)
        self.max_checks = max_checks
        self.max_seconds = max_seconds

    def count(self, phase, number):
        self.moves[phase] += number
        if self.moves.total() > self.max_checks:
            raise exact.deep.LimitReached("exact movement cap")
        if monotonic() - self.started >= self.max_seconds:
            raise exact.deep.LimitReached("exact time cap")


def starting_poses(phases):
    input_rows, pinned = coast.baseline()
    reference = pinned[START]
    base_pose, camera, timer = exact.STRIP.state(reference)
    assert (base_pose.x16, base_pose.speed, base_pose.cache, base_pose.force, camera, timer) == (
        12969, 40, 40, 72, 698, 0)
    counts = {((base_pose.force + 28 * count) & 255): count for count in range(64)}
    episodes = {f"coast-{counts[force]:02d}-right-6947": force for force in phases}
    archive = coast.OUT / "coast-001"
    receipt = json.loads(Path(coast.__file__).with_name("evidence.json").read_text())
    assert coast.digest(archive / "run.json") == receipt["run_manifest_sha256"]
    trace = archive / "trace.csv"
    assert coast.digest(trace) == receipt["trace_sha256"]
    vertical = exact.G.ram_vertical(reference)
    roots = {}
    for label, frame, ram in coast.rows(trace):
        if frame != START or label not in episodes:
            continue
        force = episodes[label]
        pose, observed_camera, observed_timer = exact.STRIP.state(ram)
        assert (pose, observed_camera, observed_timer) == (replace(base_pose, force=force), camera, timer)
        assert exact.G.ram_vertical(ram) == vertical
        prefix = archive / "candidates" / f"{label}.fm2"
        count = counts[force]
        edited = set(coast.CAP_UPDATES[-count:])
        movie_rows = coast.input_rows(prefix)
        for update, (candidate, original) in enumerate(zip(movie_rows[:START], input_rows[:START], strict=True), 1):
            if update in edited:
                assert candidate[:2] == original[:2] and candidate[3:] == original[3:]
                assert candidate[2] == "." + original[2][1:]
            else:
                assert candidate == original
        roots[force] = (pose, count, coast.digest(prefix))
    assert set(roots) == set(phases)
    return base_pose, camera, roots


def contact_counts(keys):
    return dict(Counter(key[1] for key in keys))


def model(remaining=False):
    pinned, tiles = exact.deep.verified_controls()
    checked = exact.exact_control(tiles)
    all_phases = tuple(force for force in range(0, 256, 4) if force != 72)
    selected = tuple(force for force in all_phases if force not in PHASES) if remaining else PHASES
    base_pose, base_camera, roots = starting_poses(all_phases if remaining else PHASES)
    limits = (14_000_000, 120) if remaining else (CAP_CHECKS, CAP_SECONDS)
    comparison = Comparison(tiles, *limits)
    bound = comparison.backward_bound()
    launch = earlier.LAUNCH
    old = comparison.opening(launch, (base_pose, base_camera))
    expected = json.loads(Path(earlier.__file__).with_name("evidence.json").read_text())
    assert dict(Counter(str(key[1]) for key in old)) == expected["first_contacts"]

    result = dict(controls=checked, pinned_thin_strip=pinned["thin_strip"], phase_checks={}, groups={})
    extra = {}
    try:
        if remaining:
            first_report = json.loads(MODEL_REPORT.read_text())
            prior_contacts = set(old)
            for force in PHASES:
                pose, _, _ = roots[force]
                contacts = comparison.opening(launch, (pose, base_camera))
                unique = contacts.keys() - prior_contacts
                assert {str(camera): count for camera, count in contact_counts(unique).items()} == (
                    first_report["phase_checks"][str(force)]["added_to_union"])
                prior_contacts.update(unique)
            result["reconstructed_previous_contacts"] = contact_counts(prior_contacts)
        else:
            prior_contacts = old.keys()
        for force in selected:
            pose, count, digest = roots[force]
            contacts = comparison.opening(launch, (pose, base_camera))
            new = contacts.keys() - prior_contacts
            unique = new - extra.keys()
            for key in contacts:
                if key in unique:
                    extra[key] = bytes((force,)) + contacts[key]
            result["phase_checks"][force] = dict(
                coasts=count, archived_movie_sha256=digest,
                contacts=contact_counts(contacts),
                added_to_union=contact_counts(unique))
            result["phase_checks"][force]["new_to_previous_phases" if remaining else "new_to_e419"] = (
                contact_counts(new))
        for camera in earlier.CAMERAS:
            if not remaining:
                base = {key: path for key, path in old.items() if key[1] == camera}
                before = comparison.carry(launch, base, bound)
                assert before == {k: {int(cam): value for cam, value in v.items()}
                                  for k, v in expected["groups"][str(camera)].items() if k != "archive_overlap"}
            after = comparison.carry(launch, {key: path for key, path in extra.items() if key[1] == camera}, bound)
            for choices in (after["leaders"], after["qualifiers"]):
                for row in choices.values():
                    row["force_origin"] = row["masks"].pop(0)
            result["groups"][camera] = dict(new_contacts=sum(key[1] == camera for key in extra), **after)
    except exact.deep.LimitReached as reason:
        result["interruption"] = str(reason)
    result.update(movement_checks=dict(comparison.moves), peak_width=comparison.peak)
    return result


def mask_text(value):
    return "".join(button if value & (1 << bit) else "." for bit, button in enumerate(BUTTONS))


def replay(remaining=False):
    report_path = REMAINING_REPORT if remaining else MODEL_REPORT
    report = json.loads(report_path.read_text())
    assert "interruption" not in report
    original = coast.input_rows(MOVIE)
    trials = {}
    for camera, group in report["groups"].items():
        rows = group["qualifiers"] or group["leaders"]
        best = rows.get(camera)
        if best is None or best["held_offset"] < HELD_OFFSET:
            continue
        count = report["phase_checks"][str(best["force_origin"])]["coasts"]
        edits = {frame: "." + original[frame - 1][2][1:] for frame in coast.CAP_UPDATES[-count:]}
        edits.update({frame: mask_text(mask) for frame, mask in enumerate(best["masks"], START + 1)})
        assert max(edits) == best["frame"]
        trials[f"camera-{camera}"] = edits
    if not trials:
        print("No modeled leader reaches the pinned held separation.")
        return
    config = coast.configuration(trials)
    native = "native-remaining" if remaining else "native"
    config_path = OUT / f"{native}.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(MOVIE),
                    "--config", str(config_path), "--out", str(OUT / native)], check=True, cwd=ROOT)


def native_evidence(name, model_result):
    folder = OUT / name
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "run.json").read_text())
    assert receipt["status"] == "complete"
    trace_digest = coast.digest(trace)
    assert receipt["outputs_sha256"]["trace.csv"] == trace_digest
    assert receipt["hashes_sha256"]["movie"] == coast.digest(MOVIE)
    assert receipt["counters"]["control_replays"] == 1
    config_path = OUT / f"{name}.json"
    assert receipt["hashes_sha256"]["config"] == coast.digest(config_path)
    config = json.loads(config_path.read_text())
    pinned = exact.pinned("E130/fceux-earlier-thin-strip-001", MOVIE)
    source_rows = coast.input_rows(MOVIE)
    checked_frames = {START, 6939, 6940, 6948, 6963, END}
    leads = {}
    for trial in config["trials"]:
        label = trial["id"]
        camera = label.split("-")[1]
        group = model_result["groups"][camera]
        leads[label] = (group["qualifiers"] or group["leaders"])[camera]
        checked_frames.add(leads[label]["frame"])
    observed = {}
    control_matches = 0
    for label, update, ram in coast.rows(trace):
        if label == "baseline" and update in pinned:
            assert pinned[update] == ram, update
            control_matches += 1
        if update in checked_frames:
            observed.setdefault(label, {})[update] = coast.pose(update, ram)
    results = {}
    for trial in config["trials"]:
        label = trial["id"]
        movie = folder / "candidates" / f"{label}.fm2"
        digest = coast.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == digest
        changed = {edit["frame"]: edit["buttons"] for edit in trial["edits"]}
        for update, (possible, source) in enumerate(zip(coast.input_rows(movie), source_rows, strict=True), 1):
            assert possible[:2] == source[:2] and possible[3:] == source[3:]
            assert possible[2] == changed.get(update, source[2])
        camera = label.split("-")[1]
        lead = leads[label]
        samples = observed[label]
        held = samples[lead["frame"]]
        assert samples[START]["force"] == lead["force_origin"]
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (
            lead["x"], int(camera), lead["raw"], 1)
        results[label] = dict(movie_sha256=digest, checkpoints=samples,
                              bridge_gain_sixteenths=int((samples[END]["x"] - observed["baseline"][END]["x"]) * 16))
    return dict(counters=receipt["counters"], control_matches=control_matches, trace_sha256=trace_digest,
                baseline=observed["baseline"], candidates=results)


def evidence():
    result = {}
    for label, report_path, folder in (("initial", MODEL_REPORT, "native"),
                                       ("remaining", REMAINING_REPORT, "native-remaining")):
        model_result = json.loads(report_path.read_text())
        result[label] = dict(model=model_result)
        if (OUT / folder / "run.json").exists():
            result[label]["native"] = native_evidence(folder, model_result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("model", "replay", "remaining", "replay-remaining", "report"))
    args = parser.parse_args()
    if args.stage in ("model", "remaining"):
        OUT.mkdir(parents=True, exist_ok=True)
        remaining = args.stage == "remaining"
        result = model(remaining=remaining)
        with (REMAINING_REPORT if remaining else MODEL_REPORT).open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    elif args.stage in ("replay", "replay-remaining"):
        replay(remaining=args.stage == "replay-remaining")
    else:
        print(json.dumps(evidence(), indent=2, sort_keys=True))
