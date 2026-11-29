#!/usr/bin/env python3
"""Check the delayed stock NES 1-2 jump over the middle-pipe plant."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E302"
sys.path.insert(0, str(ROOT / "experiments/E231-one-two-middle-pipe-plant"))
import clear
from landing import config, edits, event, harness, movie_masks, window


PARENT = clear.ROOF
ARCHIVE = clear.E227 / "fceux-lower-roof-001"
PARENT_SHA = clear.PINS[PARENT]
TRACE_SHA = clear.REPLAYS[PARENT][1]
FIRST, SCOUT_END, TURN_END, DEADLINE, END = 3657, 3702, 3718, 3758, 4010
MOUTH = 2860.9375
RB, LB, LR, DOWN = clear.RB, clear.LB, clear.LR, clear.DOWN
RBA, LBA, N = "R.....BA", ".L....BA", "........"
ROOM = clear.ROOM
SUPPORT = {**ROOM, "0x001d": 0, "0x00ce": 128, "0x006d": 11, "0x0086": {"min": 83, "max": 124}}


def load(path):
    return json.loads(path.read_text())


def diagnostic(frame, b):
    x, y, raw, state, engine, camera, warp = clear.pose(b)
    plant = None
    for slot in range(5):
        ex = 256*b[0x6E+slot] + b[0x87+slot]
        if b[0x0F+slot] and b[0x16+slot] == 13 and ex == 2920:
            py = b[0xCF+slot]
            plant = dict(slot=slot, x=ex, y=py, speed=(b[0x58+slot]+128)%256-128,
                         timer=b[0x78A+slot], top=py+14, box_top=b[0x4B1+4*slot])
            break
    return dict(frame=frame, x=x, y=y, speed=(raw+128)%256-128, cache=b[0x700], force=b[0x705],
                facing=b[0x33], moving=b[0x45], y_speed=(b[0x9F]+128)%256-128, state=state, engine=engine,
                camera=camera, separation=int(x)-camera, warp_control=warp, counter=b[0x09],
                enemy_check_even=b[0x09]%2 == 0, side_mask=b[0x490], player_bottom=y+32,
                player_box_bottom=b[0x4AF], plant=plant, saved_pad=b[0x6FC])


def archive():
    receipt = load(ARCHIVE / "validation.json")
    trace = ARCHIVE / "trace.csv"
    tc = load(ROOT / "toolchain.json")
    assert clear.digest(PARENT) == PARENT_SHA == receipt["hashes"]["movie"]
    assert receipt["status"] == "complete" and clear.digest(trace) == TRACE_SHA == receipt["trace_sha256"]
    assert receipt["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    frames = {f: b for _, f, b in clear.rows(trace)}
    p = diagnostic(FIRST, frames[FIRST])
    assert (p["x"], p["y"], p["speed"], p["cache"], p["force"], p["camera"], p["side_mask"]) == (
        2821.6875, 64, 40, 40, 244, 2691, 253)
    return frames


def trial(name, first, last, overlay, movie):
    parent = movie_masks(movie)
    masks = (overlay.get(f, parent[f-1]) for f in range(first+1, last+1))
    return dict(id=name, edits=list(edits(first+1, masks)))


def scout_job():
    trials = []
    for (name, prepare), launch, (face, before), hold in product(
            (("run", RB), ("coast", N)), (3661, 3662), (("left", LB), ("neutral", N)), (1, 2, 3)):
        if launch == 3661 and (face != "left" or hold != 2):
            continue
        pads = dict.fromkeys(range(FIRST+1, SCOUT_END+1), RB)
        pads.update({3658: prepare, 3659: LR, 3661: before})
        pads.update(dict.fromkeys(range(launch, launch+hold), RBA))
        trials.append(trial(f"{name}-j{launch}-h{hold}-{face}", FIRST, SCOUT_END, pads, PARENT))
    return config(FIRST, SCOUT_END, trials, [event("middle-support", 3693, SCOUT_END, SUPPORT)],
                  [window(FIRST, SCOUT_END)])


def turn_job(movie):
    trials = []
    for first, clamp in product(range(3703, 3707), (False, True)):
        pads = {f: RB if f < first else LB for f in range(SCOUT_END+1, TURN_END+1)}
        if clamp:
            pads[first] = LR
        trials.append(trial(f"turn-{first}-{'clamp' if clamp else 'left'}", SCOUT_END, TURN_END, pads, movie))
    return config(SCOUT_END, TURN_END, trials,
                  [event("warp-four", SCOUT_END+1, TURN_END, {**ROOM, "0x06d6": 4})],
                  [window(SCOUT_END, TURN_END)])


def timing_job(movie):
    trials = []
    for hop in (False, True):
        pads = dict.fromkeys(range(TURN_END+1, DEADLINE), LB)
        if hop:
            pads[3734] = LBA
        pads[DEADLINE] = DOWN
        trials.append(trial("short-hop" if hop else "walk", TURN_END, END, pads, movie))
    milestones = [event("world-four-pipe", DEADLINE, 3778,
                        {**clear.WORLD_FOUR, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
                  event("world-four-playable", 3920, END,
                        {**clear.WORLD_FOUR, "0x000e": 8, "0x0750": 194, "0x0751": 6}, "section")]
    return config(TURN_END, END, trials, milestones, [window(TURN_END, END)])


def run(name, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "-B", str(clear.HARNESS), "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / name), "--timeout", "180"],
                   cwd=ROOT, check=True)


def read_result(name, movie, job):
    folder = OUT / name
    receipt = load(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["hashes_sha256"]["movie"] == clear.digest(movie)
    path = folder / "trace.csv"
    assert receipt["outputs_sha256"][path.name] == clear.digest(path)
    samples = {}
    for trial_name, frame, ram in clear.rows(path):
        samples.setdefault(trial_name, {})[frame] = ram
    assert list(samples) == ["baseline", *(t["id"] for t in job["trials"])]
    assert all(list(frames) == list(range(job["branch_frame"], job["end_frame"]+1)) for frames in samples.values())
    assert receipt["counters"]["control_replays"] == 1
    return samples, receipt


def candidate(batch, name, receipt):
    path = OUT / batch / "candidates" / f"{name}.fm2"
    assert clear.digest(path) == receipt["candidate_sha256"][path.name]
    return path


def support(p):
    return p["engine"] == 8 and p["state"] == 0 and p["y"] == 128 and 2900 <= p["x"] <= 2940.9375


def scout_result(archived):
    data, receipt = read_result("scout", PARENT, scout_job())
    common = set(archived).intersection(data["baseline"])
    assert all(data["baseline"][f] == archived[f] for f in common)
    seeds, outcomes = {}, {}
    horizons = (3657,3659,3660,3661,3662,3670,3697,3698,3699,3700,3701,3702)
    for name, frames in list(data.items())[1:]:
        observed = {f: diagnostic(f, frames[f]) for f in horizons}
        p = observed[SCOUT_END]
        first_support = next((f for f in range(3693, 3702) if support(diagnostic(f, frames[f]))), None)
        active = first_support is not None and support(p) and min(p["speed"],p["cache"]) >= 38 and p["camera"] >= 2792
        reason = dict(support_frame=first_support, survivor=active, observations=observed)
        outcomes[name] = reason
        if active:
            seeds[name] = (candidate("scout", name, receipt), frames)
    ordered, distinct = {}, set()
    for name in sorted(seeds, key=lambda s: (-outcomes[s]["observations"][SCOUT_END]["x"], s)):
        p = outcomes[name]["observations"][SCOUT_END]
        key = tuple(p[k] for k in ("x", "camera", "speed", "cache", "force", "facing", "moving"))
        if key not in distinct:
            ordered[name] = seeds[name]
            distinct.add(key)
        if len(ordered) == 2:
            break
    return ordered, dict(native=receipt["counters"], matches=len(common), all_qualifying=len(seeds), selected=list(ordered),
                         movie_sha256=receipt["hashes_sha256"]["movie"],
                         trace_sha256=receipt["outputs_sha256"]["trace.csv"], outcomes=outcomes)


def expected_return(p):
    retained = -p["speed"]
    travel = sum(min(40, retained+2*step) for step in range(1, DEADLINE-p["frame"]+1)) / 16
    return p["x"]-travel


def turn_results(scout_seeds):
    full, qualified, mapped = {}, [], []
    for root, (movie, scout_frames) in scout_seeds.items():
        tag = f"turn-{root}"
        observed, receipt = read_result(tag, movie, turn_job(movie))
        assert all(frames[SCOUT_END] == scout_frames[SCOUT_END] for frames in observed.values())
        arms = {}
        for name, frames in list(observed.items())[1:]:
            states = [diagnostic(f, b) for f, b in frames.items()]
            mapping = next((p for p in states if p["warp_control"] == 4), None)
            west = [p for p in states if p["speed"] < 0 and p["warp_control"] == 4 and p["engine"] == 8]
            if west and expected_return(west[0]) <= MOUTH:
                qualified.append((expected_return(west[0]), f"{root}-{name}", candidate(tag, name, receipt)))
            final = states[-1]
            if final["warp_control"] == 4 and final["engine"] == 8:
                mapped.append((final["x"], root, name, candidate(tag, name, receipt), frames, final))
            arms[name] = dict(mapping=mapping, west=west[0] if west else None,
                              optimistic_x3758=expected_return(west[0]) if west else None,
                              final=states[-1])
        full[root] = dict(arms=arms, native=receipt["counters"], movie_sha256=receipt["hashes_sha256"]["movie"],
                          trace_sha256=receipt["outputs_sha256"]["trace.csv"])
    bound, witness = None, None
    if mapped and all(row[-1]["speed"] >= 0 for row in mapped):
        # Grant a zero-speed reset and one pixel of correction whenever it beats ordinary acceleration.
        grant = sum(max(16, min(40, 2*step)) for step in range(1, DEADLINE-TURN_END+1)) / 16
        x, root, trial_name, movie, frames, final = min(mapped)
        bound = dict(live_mapped=len(mapped), trial=trial_name, scout=root, observed=final,
                     max_westward_travel=grant, optimistic_x3758=x-grant, east_of_mouth=x-grant-MOUTH)
        witness = root, trial_name, movie, frames
    return sorted(qualified)[:2], full, bound, witness


def verify(name, movie, expected, last, replay):
    retained = HERE / "candidates" / f"{name}.fm2"
    path = OUT / f"pinned-{name}"
    first = min(expected)
    if replay and not (path / "validation.json").exists():
        retained.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(movie, retained)
        subprocess.run([sys.executable, "-B", "experiments/E105-eight-four-nearer-fish/verify.py",
                        "--movie", str(retained), "--out", str(path), "--start", str(first), "--end", str(last)],
                       cwd=ROOT, check=True)
    validation = load(path / "validation.json")
    tc = load(ROOT / "toolchain.json")
    trace = path / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == clear.digest(trace)
    assert validation["hashes"]["movie"] == clear.digest(movie) == clear.digest(retained)
    assert validation["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    pins = {f: b for _, f, b in clear.rows(trace)}
    assert list(pins) == list(range(first, last+1)) and all(pins[f] == b for f, b in expected.items())
    return dict(movie=str(retained.relative_to(HERE)), sha256=clear.digest(retained),
                trace_sha256=clear.digest(trace), matched_ram_frames=len(expected))


def timing_results(prefixes):
    reports, best = {}, []
    for _, name, movie in prefixes:
        tag = f"timing-{name}"
        samples, receipt = read_result(tag, movie, timing_job(movie))
        path = OUT / tag / "milestones.csv"
        assert receipt["outputs_sha256"][path.name] == clear.digest(path)
        marks = {}
        with path.open() as stream:
            for row in csv.DictReader(stream):
                marks.setdefault(row["episode_id"], {})[row["milestone_id"]] = int(row["frame"])
        reports[name] = dict(events=marks, native=receipt["counters"])
        for key, events in marks.items():
            if key != "baseline" and "world-four-playable" in events:
                best.append((events["world-four-playable"], f"{name}-{key}", candidate(tag, key, receipt), samples[key]))
    return reports, min(best, default=None)


def compact_scout(report):
    rows = report["outcomes"]
    support_histogram = Counter(str(row["support_frame"]) for row in rows.values())
    final_engines = Counter(str(row["observations"][SCOUT_END]["engine"]) for row in rows.values())
    early_injuries = {name: next((f for f, pose in row["observations"].items() if pose["engine"] == 11), None)
                      for name, row in rows.items() if "j3661" in name}
    return dict((key, value) for key, value in report.items() if key != "outcomes") | dict(
        middle_support_frames=dict(support_histogram), final_engines=dict(final_engines),
        earlier_control_first_observed_injury=early_injuries,
        survivor_ids=[name for name, row in rows.items() if row["survivor"]])


def compact_turns(turns):
    fields = "frame x y speed cache state engine camera separation warp_control".split()
    for report in turns.values():
        for arm in report["arms"].values():
            for label in ("mapping", "west", "final"):
                pose = arm[label]
                if pose is not None:
                    arm[label] = {key: pose[key] for key in fields}
    return turns


def pinned_observations(frames):
    key_frames = (3657, 3659, 3660, 3661, 3662, 3670, 3697, 3698, 3699, 3700, 3701,
                  3702, 3710, 3714, 3715, 3716, 3718, DEADLINE)
    return {f: diagnostic(f, frames[f]) for f in key_frames if f in frames}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("check", "scout", "turn", "timing", "verify", "report"))
    stage = cli.parse_args().stage
    saved = archive()
    if stage == "check":
        layouts = [(scout_job(), 4377), (turn_job(PARENT), 3862), (timing_job(PARENT), 4886)]
        for job, budget in layouts:
            harness.validate_config(job, harness.h.read_movie(PARENT)[3])
            assert job["limits"]["max_emulated_frames"] == budget
        print("Checked the exact E227 parent and all fixed controller configurations without gameplay.")
        return
    if stage == "scout":
        run("scout", PARENT, scout_job())
    seeds, local = scout_result(saved)
    if stage == "scout":
        print(json.dumps(local, indent=2))
        return
    if stage == "turn":
        for name, (movie, _) in seeds.items():
            run(f"turn-{name}", movie, turn_job(movie))
    qualified, turns, bound, witness = turn_results(seeds)
    if stage == "turn":
        print(json.dumps(dict(turns=turns, return_bound=bound, qualifiers=[(x, n) for x, n, _ in qualified]), indent=2))
        return
    if stage == "timing":
        for _, name, movie in qualified:
            run(f"timing-{name}", movie, timing_job(movie))
    timings, leader = timing_results(qualified)
    if stage == "timing":
        print(json.dumps(timings, indent=2))
        return
    pinned = None
    if leader:
        _, name, movie, samples = leader
        pinned = dict(**verify("timed-return", movie, samples, END, stage == "verify"),
                      observations=pinned_observations(samples))
    elif witness:
        root, name, movie, frames = witness
        scout_frames = seeds[root][1]
        expected = {**scout_frames, **frames}
        pinned = dict(scout=root, trial=name,
                      **verify("delayed-middle-landing", movie, expected, TURN_END, stage == "verify"),
                      observations=pinned_observations(expected))
    elif seeds:
        name, (movie, frames) = next(iter(seeds.items()))
        pinned = dict(trial=name, **verify("delayed-middle-landing", movie, frames, SCOUT_END, stage == "verify"),
                      observations=pinned_observations(frames))
    print(json.dumps(dict(scout=compact_scout(local), turns=compact_turns(turns), return_bound=bound,
                          timing=timings, pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
