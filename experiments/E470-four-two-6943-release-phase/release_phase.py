#!/usr/bin/env python3
"""Check a later Mario brick hold and its running release using stock controller inputs."""

import argparse
from dataclasses import replace
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E470"
sys.path.insert(0, str(HERE.parent / "E456-four-two-6944-strip-hold"))
import strip_hold as prior

coast, exact, late, phases = prior.coast, prior.exact, prior.late, prior.phases
OPEN, CONTACT, START, HELD, END = 6927, 6943, 6965, 6966, 6982
CAMERAS, FORCES = (744, 745, 746), (72, 0, 120, 200)
MOVIE = HERE.parent / "E448-four-two-6943-strip-hold/candidates/alternate-6969-no-b-a1.fm2"
ARCHIVE = "E448/pin-alternate-6969-no-b-a1"
RB, RBA = "R.....B.", "R.....BA"
HELD_PADS = ("R.......", "RL......", RB, "RL....B.")


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def pinned():
    rows = exact.pinned(ARCHIVE, MOVIE)
    assert coast.pose(CONTACT, rows[CONTACT])["x"] == 856.9375
    assert (rows[START][0x33], rows[START][0x45], rows[HELD][0x57], rows[HELD][0x705]) == (3, 1, 24, 132)
    assert coast.pose(END, rows[END])["x"] == 910.625
    return rows


def bound(tight=False):
    controls, tiles = late.controls()
    verified = exact.exact_control(tiles)
    base, _, _ = phases.starting_poses(())
    values = {}
    for camera in (746,) if tight else CAMERAS:
        comparison = prior.Movement(tiles, 4_000_000, 60)
        generous = comparison.backward_bound()
        subpixel = (camera + 111) * 16
        fractions = list(range(16))
        proof = None
        if tight:
            profile = tuple((y, vy >= 0) for y, vy, *_ in exact.vertical_samples(OPEN).values())
            geometry = late.LateScreen(tiles)
            (offset, positions), = geometry.opening(OPEN, 40, profile, (CONTACT,))
            assert OPEN + offset == CONTACT
            window = [x for x in late.points(positions) if x // 16 == camera + 112]
            fractions = list(range(max(window) % 16 + 1))
            proof = dict(granted_first_foot_x=[x / 16 for x in window],
                         max_fraction=fractions[-1], precontact_checks=dict(geometry.count))
        rows = []
        for facing, running in product((1, 2), (0, 1)):
            contacts = {(replace(base, x16=subpixel + frac, speed=0, force=force, cache=cache, moving=1,
                                 facing=facing, collision=254, state=1, running=running, timer=0),
                         camera, 16): b""
                        for frac, force, cache in product(fractions, range(0, 256, 4), range(41))}
            summary = dict(facing=facing, running_nonzero=bool(running), granted=len(contacts))
            try:
                held = comparison.carry(OPEN, contacts, generous)
                lead = held["leaders"].get(camera)
                summary["terminal_count"] = held["terminal_counts"].get(camera, 0)
                if lead:
                    summary["best"] = {key: value for key, value in lead.items() if key != "masks"}
            except exact.deep.LimitReached as error:
                summary["interruption"] = str(error)
                rows.append(summary)
                break
            rows.append(summary)
        values[camera] = dict(groups=rows, checks=dict(comparison.moves), peak=comparison.peak)
        if proof:
            values[camera]["opening_bound"] = proof
    return dict(terrain=controls, verified_motion=verified, cameras=values)


def adjacent():
    _, tiles = late.controls()
    base, start_camera, source = phases.starting_poses(tuple(f for f in FORCES if f != 72))
    roots = {72: base} | {f: result[0] for f, result in source.items()}
    results = {}
    for camera in (744, 746):
        exact.FIRST_CAMERAS = (camera,)
        rows = {}
        seen = set()
        for force in FORCES:
            physics = prior.Movement(tiles, 4_000_000, 60)
            opening = prior.Opening(physics)
            result = {}
            try:
                paths = opening.run(OPEN, {force: roots[force]}, start_camera)
                unique = {state: path for state, path in paths.items() if state not in seen}
                carried = physics.carry(OPEN, unique, physics.backward_bound())
                result.update(contacts=len(paths), distinct_new=len(unique), terminals=carried["terminal_counts"].get(camera, 0))
                best = carried["leaders"].get(camera)
                if best:
                    best["force_origin"] = best["masks"].pop(0)
                    result["leader"] = best
                seen.update(unique)
            except prior.OpeningWidth:
                result["interruption"] = "opening width"
            except exact.deep.LimitReached as error:
                result["interruption"] = str(error)
            result.update(checks=dict(physics.moves), opening_peak=opening.peak, carry_peak=physics.peak)
            rows[force] = result
        results[camera] = dict(by_force=rows, states=len(seen))
    return results


def schedules():
    result = {}
    for mask_number, held in enumerate(HELD_PADS):
        base = dict.fromkeys(range(HELD, END + 1), RB)
        base[HELD] = held
        result[f"hold{mask_number}-run"] = base
        for turn, prep, length in product(range(6968, 6971), (".L......", ".L....B."), (1, 2, 4, 6)):
            chosen = {frame: RBA for frame in range(turn + 1, turn + 1 + length)}
            result[f"hold{mask_number}-turn{turn}-b{int(prep[-2] == 'B')}-a{length}"] = base | chosen | {turn: prep}
        for jump, held_a in product((6968, 6969), (1, 4)):
            result[f"hold{mask_number}-direct{jump}-a{held_a}"] = base | {
                frame: RBA for frame in range(jump, jump + held_a)}
    assert len(result) == 116
    return result


def native(run):
    controls = pinned()
    plans = schedules()
    path, folder = OUT / "release.json", OUT / "native"
    if run:
        config = coast.configuration(plans)
        config.update(branch_frame=START, end_frame=END, trace_windows=[dict(start_frame=START, end_frame=END)],
                      milestones=[dict(id="maintain-hold", kind="diagnostic", start_frame=HELD, end_frame=HELD,
                                       when={"0x0785": 1})])
        config["limits"]["max_emulated_frames"] = START + (len(plans) + 2) * (END - START)
        assert config["limits"]["max_emulated_frames"] <= 10_000
        save(path, config)
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(MOVIE), "--config", str(path),
                        "--out", str(folder)], cwd=ROOT, check=True)
    manifest, trace = load(folder / "run.json"), folder / "trace.csv"
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    assert manifest["hashes_sha256"]["movie"] == coast.digest(MOVIE)
    assert manifest["hashes_sha256"]["config"] == coast.digest(path)
    assert manifest["outputs_sha256"][trace.name] == coast.digest(trace)
    observed = {label: {} for label in ("baseline", *plans)}
    for label, f, ram in coast.rows(trace):
        observed[label][f] = ram
    dates = set(range(START, END + 1))
    assert all(trace.keys() == dates for trace in observed.values())
    assert all(observed["baseline"][f] == controls[f] for f in dates)
    assert all(trace[START] == controls[START] for trace in observed.values())
    assert manifest["counters"]["episodes"] == len(plans) + 1
    outcome = {label: dict(held=coast.pose(HELD, data[HELD]), bridge=coast.pose(END, data[END]))
               for label, data in observed.items()}
    stock = outcome["baseline"]
    improved = [label for label in plans if outcome[label]["held"]["x"] >= stock["held"]["x"]
                and outcome[label]["bridge"]["x"] > stock["bridge"]["x"]
                and outcome[label]["bridge"]["separation"] >= 131 and outcome[label]["bridge"]["speed"] == 40]
    pass_bridge = [label for label in improved if outcome[label]["bridge"]["x"] >= 911.625
                   and outcome[label]["bridge"]["separation"] >= 132]
    gain = max(pass_bridge or improved, key=lambda label: (outcome[label]["held"]["x"],
               outcome[label]["bridge"]["x"], -len(label)), default=None)
    return observed, gain, dict(control=stock, tapes=len(plans), matched_control=len(dates), passes=pass_bridge,
                                improvements=len(improved), counters=manifest["counters"], trace_sha256=coast.digest(trace),
                                best=outcome.get(gain), max_held=max(row["held"]["x"] for row in outcome.values()))


def verification(label, movie, stage):
    path = OUT / f"pin-{label}"
    retry = OUT / f"pin-{label}-retry"
    if (retry / "complete.txt").is_file() or (path.exists() and not (path / "complete.txt").is_file()):
        path = retry
    if stage == "pin" and not (path / "complete.txt").is_file():
        def run(out, platform):
            subprocess.run([sys.executable, "-B", str(prior.VERIFY), "--movie", str(movie), "--out", str(out),
                            "--start", str(CONTACT), "--end", str(END)], cwd=ROOT, check=True,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"))

        platform = os.environ.get("QT_QPA_PLATFORM", "minimal")
        alternative = "minimal" if platform == "offscreen" else "offscreen"
        if path == retry:
            run(retry, alternative)
        else:
            try:
                run(path, platform)
            except subprocess.CalledProcessError:
                if (path / "trace.csv").stat().st_size != 0:
                    raise
                path = retry
                run(retry, alternative)
    samples = exact.pinned(str(path.relative_to(OUT.parent)), movie)
    return samples, dict(movie_sha256=coast.digest(movie), trace_sha256=coast.digest(path / "trace.csv"),
                         samples=len(samples))


def playback(stage):
    native_rows, label, result = native(stage == "native")
    if label is None or stage == "native":
        return result
    changed = OUT / "native/candidates" / f"{label}.fm2"
    retain = HERE / "candidates/earlier-release-jump.fm2"
    parent = coast.input_rows(MOVIE)
    edits = schedules()[label]
    changed_rows = []
    for frame, (a, b) in enumerate(zip(parent, coast.input_rows(changed), strict=True), 1):
        assert a[:2] == b[:2] and a[3:] == b[3:] and b[2] == edits.get(frame, a[2])
        if a[2] != b[2]:
            changed_rows.append(frame)
    result.update(label=label, changed_rows=changed_rows, pin={})
    snapshots = {}
    for name, movie in (("baseline", MOVIE), (label, changed)):
        samples, receipt = verification(name, movie, stage)
        assert all(samples[f] == trace for f, trace in native_rows[name].items())
        snapshots[name] = samples
        result["pin"][name] = dict(receipt, matched_native=len(native_rows[name]))
    stock, candidate = snapshots["baseline"], snapshots[label]
    assert all(stock[f] == candidate[f] for f in stock if f < min(changed_rows))
    deltas = {f: coast.world_x(candidate[f]) - coast.world_x(stock[f]) for f in stock}
    result["delta_x16"] = deltas[END]
    result["first_positive"] = next(f for f in deltas if deltas[f] > 0)
    result["snapshots"] = {f: dict(stock=dict(coast.pose(f, stock[f]), facing=stock[f][0x33]),
                                 changed=dict(coast.pose(f, candidate[f]), facing=candidate[f][0x33]))
                           for f in sorted({HELD, 6967, *changed_rows, END})}
    if stage == "pin":
        retain.parent.mkdir(exist_ok=True)
        shutil.copyfile(changed, retain)
    assert coast.digest(retain) == coast.digest(changed)
    return result


def east_schedules():
    modeling = load(OUT / "adjacent.json")["746"]["by_force"]
    available = {int(force): result["leader"] for force, result in modeling.items() if "leader" in result}
    _, _, prefixes = phases.starting_poses(tuple(force for force in available if force != 72))
    parent = coast.input_rows(coast.PARENT)
    scenarios = {}
    for force, lead in available.items():
        train = 0 if force == 72 else prefixes[force][1]
        earlier = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - train:]
        edits = {f: "." + parent[f - 1][2][1:] for f in earlier}
        edits.update({f: phases.mask_text(pad) for f, pad in enumerate(lead["masks"], exact.START + 1)})
        assert max(edits) == HELD
        base = edits | dict.fromkeys(range(HELD + 1, END + 1), RB)
        scenarios[f"east-{force}-run"] = base
        for prep, hold in ((".L......", 1), (".L....B.", 1), (".L......", 2)):
            choice = "b" if prep[-2] == "B" else "plain"
            scenarios[f"east-{force}-{choice}-a{hold}"] = base | {HELD: "RL......", 6968: prep} | {
                f: RBA for f in range(6969, 6969 + hold)}
    assert len(scenarios) <= 16
    return scenarios


def east_playback(stage):
    plans = east_schedules()
    if not plans:
        return None
    config_path, folder = OUT / "east.json", OUT / "east"
    if stage == "east":
        config = coast.configuration(plans)
        config["trace_windows"] = [dict(start_frame=exact.START, end_frame=END)]
        assert config["limits"]["max_emulated_frames"] <= 10_000
        save(config_path, config)
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT),
                        "--config", str(config_path), "--out", str(folder)], cwd=ROOT, check=True)
    manifest, trace = load(folder / "run.json"), folder / "trace.csv"
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    assert manifest["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    assert manifest["hashes_sha256"]["config"] == coast.digest(config_path)
    assert manifest["outputs_sha256"][trace.name] == coast.digest(trace)
    observed = {label: {} for label in ("baseline", *plans)}
    for label, f, ram in coast.rows(trace):
        observed[label][f] = ram
    dates = set(range(exact.START, END + 1))
    assert all(sample.keys() == dates for sample in observed.values())
    pinned_control = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT)
    overlap = dates & set(pinned_control)
    assert all(observed["baseline"][f] == pinned_control[f] for f in overlap)
    report = dict(counters=manifest["counters"], trace_sha256=coast.digest(trace), matching_control=len(overlap), outcomes={})
    for name in plans:
        samples = observed[name]
        first = next(f for f in range(exact.START + 1, END + 1) if samples[f][0x785] == 16)
        before, held, bridge = (coast.pose(f, samples[f]) for f in (first, HELD, END))
        assert (first, before["camera"], before["y"], before["collision"], before["speed"]) == (CONTACT, 746, 118, 254, 0)
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (877.25, 746, 24, 1)
        report["outcomes"][name] = dict(first=before, held=held, bridge=bridge)
    best = max(plans, key=lambda name: (report["outcomes"][name]["bridge"]["separation"],
                                      report["outcomes"][name]["bridge"]["x"],
                                      report["outcomes"][name]["bridge"]["speed"]))
    report["best"] = best
    endpoint = report["outcomes"][best]["bridge"]
    if stage in ("pin", "report") and endpoint["x"] > 911.5625 and endpoint["separation"] >= 131 and endpoint["speed"] == 40:
        movie = folder / "candidates" / f"{best}.fm2"
        samples, receipt = verification(best, movie, stage)
        assert all(samples[f] == observed[best][f] for f in samples)
        parent = coast.input_rows(coast.PARENT)
        for frame, (a, b) in enumerate(zip(parent, coast.input_rows(movie), strict=True), 1):
            assert a[:2] == b[:2] and a[3:] == b[3:] and b[2] == plans[best].get(frame, a[2])
        report["pin"] = dict(receipt, matched_native=len(samples))
        retain = HERE / "candidates/east-camera-restart.fm2"
        if stage == "pin":
            retain.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, retain)
        assert coast.digest(retain) == coast.digest(movie)
    return report


def neighbor_playback(stage):
    _, winning, _ = native(False)
    assert winning == "hold1-turn6968-b0-a1"
    reference = coast.input_rows(MOVIE)
    phases_near = sorted({(4 + delta) & 255 for delta in range(-20, 21, 4)})
    _, _, prefixes = phases.starting_poses(tuple(phases_near))
    original = coast.input_rows(coast.PARENT)
    tail = {f: reference[f - 1][2] for f in range(exact.START + 1, HELD)}
    tail.update(schedules()[winning])
    scenarios = {}
    for force in phases_near:
        count = prefixes[force][1]
        omitted = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - count:]
        prefix = {f: "." + original[f - 1][2][1:] for f in omitted}
        scenarios[f"phase-{force}"] = prefix | tail
    files = OUT / "neighbors"
    configuration = OUT / "neighbors.json"
    if stage == "neighbors":
        config = coast.configuration(scenarios)
        config["trace_windows"] = [dict(start_frame=exact.START, end_frame=END)]
        assert config["limits"]["max_emulated_frames"] <= 9000
        save(configuration, config)
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT), "--config",
                        str(configuration), "--out", str(files)], cwd=ROOT, check=True)
    receipt, trace = load(files / "run.json"), files / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["config"] == coast.digest(configuration)
    assert receipt["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    assert receipt["outputs_sha256"][trace.name] == coast.digest(trace)
    samples = {name: {} for name in ("baseline", *scenarios)}
    for name, frame, ram in coast.rows(trace):
        samples[name][frame] = ram
    earlier = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT)
    overlap = set(earlier) & set(samples["baseline"])
    assert all(samples["baseline"][f] == earlier[f] for f in overlap)
    pinned_winner, _ = verification(winning, OUT / "native/candidates" / f"{winning}.fm2", "report")
    assert all(samples["phase-4"][f] == ram for f, ram in pinned_winner.items())
    outcomes = {}
    for force in phases_near:
        line = samples[f"phase-{force}"]
        assert line[exact.START][0x705] == force
        first = next((f for f, ram in line.items() if ram[0x785] == 16), None)
        outcomes[force] = dict(first=coast.pose(first, line[first]) if first else None,
                               held=coast.pose(HELD, line[HELD]), bridge=coast.pose(END, line[END]))
    gains = []
    for force, result in outcomes.items():
        first, held, bridge = (result[key] for key in ("first", "held", "bridge"))
        if (first and (first["frame"], first["camera"], first["y"], first["collision"]) == (CONTACT, 745, 118, 254)
                and (held["camera"], held["side_timer"]) == (745, 1) and held["x"] >= 876.75
                and bridge["separation"] >= 131 and bridge["speed"] == 40 and bridge["x"] > 911.5625):
            gains.append(force)
    report = dict(counters=receipt["counters"], trace_sha256=coast.digest(trace), matched_control=len(overlap),
                  outcomes=outcomes, gains=gains)
    if gains and stage in ("pin", "report"):
        winner = max(gains, key=lambda force: outcomes[force]["bridge"]["x"])
        label = f"phase-{winner}"
        movie = files / "candidates" / f"{label}.fm2"
        observed, pin = verification(label, movie, stage)
        assert all(samples[label][f] == ram for f, ram in observed.items())
        report["pinned"] = dict(pin, force=winner, matched_native=len(observed))
        retained = HERE / "candidates/nearby-force-restart.fm2"
        if stage == "pin":
            shutil.copyfile(movie, retained)
        assert coast.digest(retained) == coast.digest(movie)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("bound", "edge-bound", "adjacent", "native", "east", "neighbors", "pin", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    if stage in ("bound", "edge-bound", "adjacent"):
        save(OUT / f"{stage}.json", adjacent() if stage == "adjacent" else bound(stage == "edge-bound"))
    else:
        summary = {}
        if stage not in ("east", "neighbors"):
            summary["release"] = playback(stage)
        for label in ("bound", "edge-bound", "adjacent"):
            path = OUT / f"{label}.json"
            if path.is_file():
                summary[label] = load(path)
        if stage == "east" or stage in ("pin", "report") and (OUT / "east/run.json").is_file():
            summary["east"] = east_playback(stage)
        if stage == "neighbors" or stage in ("pin", "report") and (OUT / "neighbors/run.json").is_file():
            summary["neighbors"] = neighbor_playback(stage)
        print(json.dumps(summary, indent=2, sort_keys=True))
