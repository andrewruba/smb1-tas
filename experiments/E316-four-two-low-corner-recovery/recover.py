#!/usr/bin/env python3
"""Carry verified stock NES 4-2 corner inputs through the lower wall and shelf."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E316"
sys.path.insert(0, str(ROOT / "experiments/E314-four-two-phased-corner-prep"))
import phases as earlier  # noqa: E402


CORNER = earlier.corner
H = earlier.H
PARENT, BRANCH, CONTACT = earlier.PARENT, earlier.BRANCH, earlier.CONTACT
FLOOR, SHELF_END, END = 6796, 6818, 6843
FORCES = (32, 36, 44, 48, 52)
RB, LB, B, BOTH, R, A = 65, 66, 64, 3, 1, 128
STOCK_X, TIMING_X = 563.5, 564.125
LIMITS = {"floors": 8764, "launches": 96284, "carries": 17182}


def load(path):
    return json.loads(path.read_text())


def encode(edits):
    return [dict(frame=f, length=1, buttons=buttons) for f, buttons in sorted(edits.items())]


def point(frame, b):
    p, c = CORNER.state(b)
    return dict(frame=frame, x=p.x16/16, y=b[0xCE], camera=c, separation=p.x16//16-c,
                speed=p.speed, cache=p.cache, force=p.force, facing=p.facing, moving=p.moving,
                mask=p.collision, state=p.state, side_timer=b[0x785], running_flag=b[0x703],
                running_timer=p.timer, engine=b[0x0E])


def prepare_paths(play):
    archived, _, tiles, vertical, _ = earlier.archived_controls()
    config = earlier.root_config(archived)
    phases, observed = earlier.observed_roots(archived, config)
    previous = load(earlier.HERE / "evidence.json")
    assert observed == previous["native"]
    path = OUT / "paths.json"
    if not play:
        return load(path)

    active, _ = earlier.preparations(phases)
    count, layers, hits = 0, [], {}
    for frame in range(CORNER.LAUNCH, CONTACT+1):
        next_states = {}
        y, raw_y = vertical[frame]
        buttons = B | (A if frame <= CORNER.A_END else 0)
        for prior, (force, n, left, right, moves) in active.items():
            for direction in range(4):
                count += 1
                current = CORNER.move(prior, buttons | direction, frame)
                p, camera = current
                if p.speed <= 0 or camera > CORNER.MAX_CAMERA:
                    continue
                hit = CORNER.probes(tiles, p.x16, y, raw_y)
                if frame < CONTACT and hit in ("clear", "left"):
                    state = replace(p, collision=253 if hit == "left" else 255), camera
                    next_states.setdefault(state, (force, n, left, right, moves+bytes((direction,))))
                elif frame == CONTACT and hit == "foot" and y % 16 >= 5:
                    hits.setdefault(current, (force, n, left, right, moves+bytes((direction,))))
        layers.append((frame, len(next_states), len(hits), count))
        active = next_states

    old = previous["search"]["screen"]
    assert layers == [(d["frame"], d["live"], d["contacts"], d["advances"]) for d in old["layers"]]
    retained = {}
    for (p, c), entry in hits.items():
        if (p.x16, c) == (7579, 361) and p.force in FORCES:
            assert p.force not in retained and p.facing == 2 and p.moving == 1 and p.cache >= 25
            retained[p.force] = earlier.description((p, c), entry)
    assert set(retained) == set(FORCES)
    assert retained[32] == old["leading_by_facing"]["2"]
    document = dict(checked_advances=count, paths=[retained[force] for force in FORCES])
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2)+"\n")
    return document


def instructions(paths, saved):
    archive, _, _, _, _ = earlier.archived_controls()
    phase_edits = {row["id"]: row["edits"] for row in earlier.root_config(archive)["trials"]}
    jobs = {}
    for row in paths["paths"]:
        force = row["force"]
        inherited = phase_edits.get(earlier.phase_label(row["phase"]), ())
        moves = {e["frame"]: e["buttons"] for e in inherited}
        moves.update((f, earlier.pad(mask)) for f, mask in zip((6771, 6772), row["prep"], strict=True))
        moves.update((f, earlier.pad(d | B | (A if f <= CORNER.A_END else 0)))
                     for f, d in enumerate(row["air"], CORNER.LAUNCH))
        assert len(row["air"]) == CONTACT-CORNER.LAUNCH+1 and saved[6790][0x6FC] == BOTH
        jobs[f"f{force}-neutral"] = moves
        jobs[f"f{force}-last"] = {**moves, FLOOR: earlier.pad(R)}
    jobs["e311-last"] = {FLOOR: earlier.pad(R)}
    return jobs


def batch(name, edits, end, windows, saved, play):
    trials = [dict(id=identifier, edits=encode(moves)) for identifier, moves in edits.items()]
    if not trials:
        return {}, {}, None
    limit = BRANCH+(len(trials)+2)*(end-BRANCH)
    assert limit <= LIMITS[name]
    milestone = dict(id="normal-control", kind="diagnostic", start_frame=end, end_frame=end,
                     when={"0x000e": 8, "0x075f": 3, "0x075c": 1})
    job = dict(schema_version=2, branch_frame=BRANCH, end_frame=end, trials=trials, references={},
               continuations=[], milestones=[milestone], limits=dict(max_episodes=len(trials)+1, max_emulated_frames=limit),
               trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows])
    folder = OUT / name
    config = OUT / f"{name}.json"
    earlier.validate_config(job, H.h.read_movie(PARENT)[3])
    if play and not (folder / "run.json").exists():
        OUT.mkdir(parents=True, exist_ok=True)
        with config.open("x") as stream:
            stream.write(json.dumps(job, indent=2)+"\n")
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"),
                        "--movie", str(PARENT), "--config", str(config), "--out", str(folder),
                        "--timeout", "180"], cwd=ROOT, check=True)
    run = load(folder / "run.json")
    trace = folder / "trace.csv"
    assert run["status"] == "complete" and run["config"] == job and run["counters"]["control_replays"] == 1
    assert run["hashes_sha256"]["movie"] == earlier.PARENT_SHA
    assert run["outputs_sha256"][trace.name] == H.digest(trace)
    observations = defaultdict(dict)
    for row in H.rows(trace):
        observations[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    control = observations.pop("baseline")
    assert list(observations) == list(edits) and all(saved[f] == b for f, b in control.items())
    assert all(list(frames) == list(control) and frames[BRANCH] == control[BRANCH] for frames in observations.values())
    report = dict(counters=run["counters"], control_samples=len(control), trace_sha256=H.digest(trace))
    return observations, report, run["candidate_sha256"]


def floors(paths, saved, play):
    edits = instructions(paths, saved)
    native, summary, _ = batch("floors", edits, FLOOR, ((BRANCH, BRANCH), (6770, 6770), (CONTACT, FLOOR)), saved, play)
    selected = {"e311-stock": ({}, saved[FLOOR])}
    reports = {}
    for name, frames in native.items():
        contact, second, floor = (point(f, frames[f]) for f in (CONTACT, 6790, FLOOR))
        force = 40 if name == "e311-last" else int(name.split("-")[0][1:])
        first_ok = tuple(contact[k] for k in ("x", "y", "speed", "force", "camera", "mask", "side_timer")) == (
            472.6875, 118, 0, force, 361, 254, 16)
        second_ok = tuple(second[k] for k in ("x", "y", "speed", "cache", "force", "camera", "mask", "side_timer")) == (
            473.5625, 118, 0, 2, force+56, 361, 253, 16)
        eligible = first_ok and second_ok and (floor["y"], floor["state"], floor["engine"]) == (128, 0, 8)
        if eligible:
            selected[name] = edits[name], frames[FLOOR]
        reports[name] = dict(first_ok=first_ok, second_ok=second_ok, continued=eligible,
                             contact=contact, second=second, floor=floor)
    return selected, dict(**summary, observations=reports)


def launch_edits(selected):
    schedules = {}
    for name, (prefix, _) in selected.items():
        first_rows = [(6797, None, action) for action in (B, RB)]
        first_rows += [(6798, prep, action) for prep, action in product((0, LB, RB, BOTH), (B, RB))]
        for (frame, prep, action), hold, following in product(first_rows, (1, 2), (B, RB)):
            pads = dict.fromkeys(range(FLOOR+1, SHELF_END+1), RB)
            if prep is not None:
                pads[6797] = prep
            pads[frame] = action
            pads[frame+1] = following
            for f in range(frame, frame+hold):
                pads[f] |= A
            identifier = f"{name}-j{frame}-p{prep}-a{action}-{hold}-{following}"
            schedules[identifier] = {**prefix, **{f: earlier.pad(mask) for f, mask in pads.items()}}
    assert len(schedules) == 40*len(selected)
    return schedules


def relaxed(raw, updates):
    return sum(min(40, max(0, raw)+2*i) for i in range(1, updates+1)) / 16


def launches(selected, saved, play):
    edits = launch_edits(selected)
    native, summary, _ = batch("launches", edits, SHELF_END, ((BRANCH, BRANCH), (FLOOR, 6801), (6810, SHELF_END)), saved, play)
    shelves, anchors = {}, {}
    phases = Counter()
    samples = {}
    for label, frames in native.items():
        parent = label.split("-j", 1)[0]
        assert frames[FLOOR] == selected[parent][1]
        launch = point(6798, frames[6798])
        if "-j6798-p66-a65-" in label and parent.endswith("-neutral"):
            phases[(parent, launch["speed"], launch["side_timer"])] += 1
            samples.setdefault(parent, {f: point(f, frames[f]) for f in (FLOOR, 6797, 6798, 6799)})
        for frame in range(6811, SHELF_END+1):
            b = frames[frame]
            p = point(frame, b)
            if (p["y"], p["state"], p["engine"], p["mask"], b[0x704]) != (112, 0, 8, 255, 0):
                continue
            expected_x = p["x"] + relaxed(p["speed"], END-frame)
            expected_w = int(p["x"] + relaxed(p["speed"], max(0, p["side_timer"]-1))) - p["camera"]
            key = (frame, CORNER.state(b), p["side_timer"], b[0x703], b[0x0D])
            row = dict(trial=label, observed=p, projected_x=expected_x, projected_separation=expected_w)
            if key not in shelves:
                shelves[key] = row
                anchors[label] = frames
            break
    ordered = sorted(shelves.values(), key=lambda v: (-v["projected_x"], -v["projected_separation"],
                                                       v["observed"]["frame"], v["trial"]))
    good = [v for v in ordered if v["projected_x"] > STOCK_X and v["projected_separation"] >= 132]
    rest = [v for v in ordered if not v["trial"].startswith("e311-stock-")]
    scheduled = good[:12] if good else sorted(rest, key=lambda v: (v["projected_separation"] < 132,
                                                                  -v["projected_x"], v["trial"]))[:2]
    requests = []
    for row in good[:12]:
        name, p = row["trial"], row["observed"]
        requests.append(dict(id=name, frame=p["frame"], x16=int(p["x"]*16), motion=[p[k] for k in (
            "speed", "force", "cache", "facing", "moving", "running_flag", "running_timer")]))
        requests[-1]["motion"][5] = bool(requests[-1]["motion"][5])
    result = subprocess.run([sys.executable, "-B", str(HERE / "pace.py")], input=json.dumps(requests),
                            capture_output=True, text=True, check=True, cwd=ROOT)
    checked = json.loads(result.stdout)
    return edits, anchors, scheduled, dict(**summary, distinct_shelves=len(shelves), projected_candidates=len(good),
                                           selected=scheduled, best_relaxed=ordered[:5], pace=checked,
                                           phase_launches=[dict(floor=k[0], raw=k[1], timer=k[2], count=n) for k, n in sorted(phases.items())],
                                           phase_samples=samples)


def carries(launches, anchors, selected, saved, play):
    edits, options = {}, {}
    for index, choice in enumerate(selected, 1):
        label, first = choice["trial"], choice["observed"]["frame"]
        pre = point(first-1, anchors[label][first-1])
        landing_coast = (pre["speed"], pre["cache"], pre["state"]) in ((24, 24, 1), (24, 24, 2))
        dates = tuple(sorted({6815, first+1})) if first <= 6814 else (first+1,)
        for release, coast in product(dates, (False, True) if landing_coast else (False,)):
            moves = dict(launches[label])
            if coast:
                last = anchors[label][first][0x6FC]
                moves[first] = earlier.pad(B | (last & A))
            for f, mask in enumerate((RB, LB, RB | A), release):
                moves[f] = earlier.pad(mask)
            name = f"s{index:02d}-r{release}-coast{int(coast)}"
            if moves not in edits.values():
                edits[name] = moves
                options[name] = (label, first, coast)
    native, summary, sha = batch("carries", edits, END, ((BRANCH, BRANCH), (CONTACT, 6799), (6810, END)), saved, play)
    result, witnesses = {}, {}
    for name, frames in native.items():
        label, first, coast = options[name]
        for f in range(6810, first if coast else first+1):
            assert frames[f] == anchors[label][f]
        p = point(END, frames[END])
        held = p["engine"] == 8 and p["speed"] == 40 and p["separation"] >= 132
        observations = {f: point(f, frames[f]) for f in (CONTACT, FLOOR, 6797, 6798, first, END)}
        result[name] = dict(launch=label, stock_pace_gain=held and p["x"] > STOCK_X,
                            source_screen=held and p["x"] >= TIMING_X, observed=observations)
        location = OUT / "carries" / "candidates" / (name+".fm2")
        assert sha[location.name] == H.digest(location)
        witnesses[name] = (location, frames)
    return witnesses, dict(native=summary, observations=result)


def pin(label, movie, expected, play):
    folder = OUT / f"pinned-{label}"
    retained = HERE / "candidates" / f"{label}.fm2"
    if play and not (folder / "validation.json").exists():
        retained.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(movie, retained)
        subprocess.run([sys.executable, "-B", str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
                        "--movie", str(retained), "--out", str(folder), "--start", str(CONTACT), "--end", str(END)],
                       cwd=ROOT, check=True)
    observed = CORNER.pinned(folder, retained, CONTACT, END)
    matched = {f: ram for f, ram in expected.items() if CONTACT <= f <= END}
    assert H.digest(movie) == H.digest(retained) and all(observed[f] == raw for f, raw in matched.items())
    return dict(movie=str(retained.relative_to(HERE)), sha256=H.digest(retained), matched=len(matched),
                trace_sha256=H.digest(folder / "trace.csv"),
                observations={f: point(f, observed[f]) for f in (CONTACT, 6790, FLOOR, 6797, 6798, 6799, 6813, 6814, END)})


def phase_witnesses():
    choices = {f"f{force}-neutral-j6798-p66-a65-1-64": force for force in (44, 48)}
    preview = OUT / "launches"
    floor = OUT / "floors"
    observed = defaultdict(dict)
    for directory in (floor, preview):
        archive = load(directory / "run.json")
        trace = directory / "trace.csv"
        assert archive["outputs_sha256"][trace.name] == H.digest(trace)
        for row in H.rows(trace):
            name, f = row["episode_id"], int(row["frame"])
            if directory == floor and name in ("f44-neutral", "f48-neutral") and CONTACT <= f < FLOOR:
                observed[int(name[1:3])][f] = bytes.fromhex(row["ram_hex"])
            elif directory == preview and name in choices and f >= FLOOR:
                observed[choices[name]][f] = bytes.fromhex(row["ram_hex"])
    receipt = load(preview / "run.json")
    selected = {}
    for name, force in choices.items():
        movie = preview / "candidates" / f"{name}.fm2"
        assert H.digest(movie) == receipt["candidate_sha256"][movie.name]
        sample = point(6798, observed[force][6798])
        assert (sample["speed"], sample["side_timer"]) == ((0, 16) if force == 44 else (1, 15))
        selected[f"corner-force-{force}"] = movie, observed[force]
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "paths", "floors", "launches", "carries", "verify", "report"))
    stage = parser.parse_args().stage
    saved = CORNER.pinned(earlier.LOCAL / "E311/fceux-transfer-001", PARENT, BRANCH, END)
    if stage == "check":
        _, phase3, tiles, _, _ = earlier.archived_controls()
        earlier.check_ground_recurrence(phase3, tiles)
        print(json.dumps(dict(parent_sha256=earlier.PARENT_SHA, limits=LIMITS), indent=2))
        return
    paths = prepare_paths(stage == "paths")
    if stage == "paths":
        print(json.dumps(paths, indent=2))
        return
    selected, floor_report = floors(paths, saved, stage == "floors")
    if stage == "floors":
        print(json.dumps(floor_report, indent=2))
        return
    schedules, anchors, shelf, launch_report = launches(selected, saved, stage == "launches")
    if stage == "launches":
        print(json.dumps(launch_report, indent=2))
        return
    witnesses, carry = carries(schedules, anchors, shelf, saved, stage == "carries")
    if stage == "carries":
        print(json.dumps(carry, indent=2))
        return
    observations = carry["observations"]
    order = sorted(observations, key=lambda key: (not observations[key]["stock_pace_gain"],
                  observations[key]["observed"][END]["separation"] < 132,
                  -observations[key]["observed"][END]["x"], key))
    pinned = {}
    if order and observations[order[0]]["stock_pace_gain"]:
        first = order[0]
        pinned[first] = pin("best-shelf-recovery", *witnesses[first], stage == "verify")
    for name, witness in list(phase_witnesses().items())[:2-len(pinned)]:
        pinned[name] = pin(name, *witness, stage == "verify")
    print(json.dumps(dict(paths=paths, floors=floor_report, launches=launch_report, carries=carry, pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
