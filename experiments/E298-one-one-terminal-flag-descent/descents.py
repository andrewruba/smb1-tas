#!/usr/bin/env python3
"""Check two early-floor terminal descents of stock NES Small Mario in 1-1."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E298"
spec = spec_from_file_location("e293", ROOT / "experiments/E293-one-one-direct-stair-low-descent/descents.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
e290, scout, stair, earlier = previous.e290, previous.scout, previous.stair, previous.earlier
physics = previous.physics
STOCK, STOCK_SHA = previous.STOCK, previous.STOCK_SHA
BRANCH, APPROACH, END = 1276, 1278, 1293
RB, LB, B, R, LA, N = "R.....B.", ".L....B.", "......B.", "R.......", ".L.....A", "........"
PADS = {"r": RB, "l": LB, "n": B}
CASES = {
    "y154": dict(height=154, fraction=32, branch=1230, x=3029.0625, y=2, state=1, expected_force=176,
                 movie="E293-one-one-direct-stair-low-descent/candidates/direct-grab-01.fm2",
                 movie_sha="1ff48460d0ae8bcc8b6d8c361a38e92760d52449eb20262e95f03922f7ca8740",
                 trace="E293/pinned-contact-01/trace.csv",
                 trace_sha="8aaf5872be23f2123a193908b6c2a2588e36de41e5eb510995b5eb8f7fca17a2",
                 witness="brake-rlr", saved="y154-two-corrections"),
    "y155": dict(height=155, fraction=48, branch=1219, x=3001.5625, y=48, state=0, expected_force=88,
                 movie="E258-one-one-right-facing-stairs/candidates/leading-contact.fm2",
                 movie_sha="95eafc3e41a7ba13d5d6c1b3877188ae5cebdfa6b1130cf96963412d541d1b1d",
                 trace="E258/fceux-leading-001/trace.csv",
                 trace_sha="0278369a269f5e7001d9bb082f9f8793eaf8cbf49f025052adebada2ce534c58",
                 witness="straight-rrr", saved="y155-first-foot"),
}


def load(path):
    return json.loads(path.read_text())


def archived(case):
    movie = ROOT / "experiments" / case["movie"]
    trace = ROOT / "local/experiments" / case["trace"]
    report = load(trace.parent / "validation.json")
    runtime = load(ROOT / "toolchain.json")
    assert report["status"] == "complete" and e290.sha(movie) == case["movie_sha"] == report["hashes"]["movie"]
    assert e290.sha(trace) == case["trace_sha"] == report["trace_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    first = case["branch"]
    frames = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in e290.rows(trace)
              if first <= int(r["frame"]) <= APPROACH}
    assert list(frames) == list(range(first, APPROACH+1))
    p = e290.pose(first, frames[first])
    assert (p["x"], p["y"], p["state"], p["speed"], p["cache"], p["facing"], p["moving"]) == (
        case["x"], case["y"], case["state"], 40, 40, 1, 1)
    return movie, frames


def fixed_job(first, last, trials):
    job = e290.config(first, last, trials, {"min": 154, "max": 155})
    job["milestones"] = [scout.event("terminal-height", first+1, last,
                                    {"0x000e": 8, "0x00b5": 1, "0x00ce": {"min": 154, "max": 155}})]
    return job


def preparation(case, movie):
    if case["height"] == 154:
        edits = dict.fromkeys(range(1231, 1279), RB)
    else:
        edits = dict.fromkeys(range(1220, 1279), RB)
        edits.update(dict.fromkeys(range(1221, 1229), "R.....BA"))
    return fixed_job(case["branch"], APPROACH, [scout.trial("terminal", edits, scout.movie_rows(movie))])


def contact_job(movie):
    rows = scout.movie_rows(movie)
    trials = []
    for (prefix, pad), choices in product((("straight", RB), ("brake", LB)), product(PADS, repeat=3)):
        edits = dict.fromkeys(range(1277, 1282), pad)
        edits.update({f: PADS[d] for f, d in enumerate(choices, 1282)})
        edits.update(dict.fromkeys(range(1285, END+1), N))
        edits.update({1285: LA, 1287: R})
        trials.append(scout.trial(f"{prefix}-{''.join(choices)}", edits, rows))
    return fixed_job(BRANCH, END, trials)


def run(tag, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{tag}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / tag), "--timeout", "180"],
                   cwd=ROOT, check=True)


def prepared(inputs):
    ready, report = {}, {}
    for name, case in CASES.items():
        parent, archive = inputs[name]
        folder = OUT / f"prepare-{name}"
        data, receipt = e290.read_run(folder, preparation(case, parent), parent)
        assert data["baseline"] == archive
        frames = data["terminal"]
        assert frames[case["branch"]] == archive[case["branch"]]
        p = e290.pose(APPROACH, frames[APPROACH])
        fields = "x y speed cache facing moving y_speed y_force y_fraction engine state last_a".split()
        expected = (3149.0625, case["height"], 40, 40, 1, 1, 4, 0, case["fraction"], 8, 1, False)
        qualifies = tuple(p[field] for field in fields) == expected
        movie = folder / "candidates/terminal.fm2"
        assert e290.sha(movie) == receipt["candidate_sha256"][movie.name]
        report[name] = dict(qualifies=qualifies, approach=p, expected_force=case["expected_force"],
                            native_updates=receipt["counters"]["emulated_frames"], movie_sha256=e290.sha(movie))
        if qualifies:
            ready[name] = movie, frames
    return ready, report


def deep_foot(previous_ram, pad):
    p = physics.airborne(physics.pose(previous_ram), pad, False)
    x = p.movement.x16 // 16
    foot = physics.tile(x+3, p.y+32) or physics.tile(x+12, p.y+32)
    if p.y_speed >= 0 and p.y % 16 >= 5 and foot == 0x61:
        return p.movement.x16 / 16, p.y
    return None


def scout_results(inputs):
    reports, founders, direct = {}, {}, []
    physics.motion = earlier.motion
    checked = earlier.validate_model()
    for name, (movie, frames) in inputs.items():
        folder = OUT / f"scout-{name}"
        data, receipt = e290.read_run(folder, contact_job(movie), movie)
        for raw in data.values():
            assert raw[BRANCH] == frames[BRANCH]
        assert all(data["baseline"][f] == frames[f] for f in range(BRANCH, APPROACH+1))
        counts, leaders, actual_matches = {}, [], 0
        for trial, trace in data.items():
            if trial == "baseline":
                continue
            for frame in range(BRANCH+1, END+1):
                before, after = trace[frame-1], trace[frame]
                if before[0x0E] != 8:
                    break
                model = physics.step(physics.pose(before), after[0x6FC])
                assert model == (physics.pose(after), after[0x0E]), (name, trial, frame)
                actual_matches += 1
            falls = {f: deep_foot(trace[f-1], trace[f][0x6FC]) for f in range(1281, 1284)
                     if trace[f-1][0x0E] == 8 and trace[f-1][0x1D] != 0}
            hits = {f: dict(pre_x=xy[0], pre_y=xy[1], post=e290.pose(f, trace[f]))
                    for f, xy in falls.items() if xy is not None}
            first = next(iter(hits), None)
            counts[str(first)] = counts.get(str(first), 0) + 1
            ground = e290.pose(1284, trace[1284])
            leaders.append((ground["x"], trial, ground))
            flag = next((e290.pose(f, trace[f]) for f in range(1277, 1290) if trace[f][0x0E] == 5), None)
            path = folder / "candidates" / f"{trial}.fm2"
            if flag is not None:
                direct.append(dict(name=name, trial=trial, frame=flag["frame"], y=flag["y"], x=flag["x"],
                                   movie=str(path), sha256=receipt["candidate_sha256"][path.name]))
            if trial == CASES[name]["witness"]:
                assert e290.sha(path) == receipt["candidate_sha256"][path.name]
                founders[name] = path, trace
                witness = dict(trial=trial, sha256=e290.sha(path), deep_hits=hits,
                               snapshots={f: e290.pose(f, trace[f]) for f in range(1276, 1290)})
        _, leader, ground = max(leaders, key=lambda row: (row[0], row[1]))
        reports[name] = dict(trials=len(data)-1, native_updates=receipt["counters"]["emulated_frames"],
                             model_compared=actual_matches, first_deep_hit=counts,
                             furthest_floor=dict(trial=leader, pose=ground), witness=witness)
    return reports, founders, checked, sorted(direct, key=lambda row: (row["frame"], row["y"] == 164, -row["x"]))[:2]


def verify(movie, expected, first, last, name, execute):
    folder = OUT / f"pinned-{name}"
    retained = HERE / "candidates" / f"{name}.fm2"
    if execute and not (folder / "validation.json").exists():
        retained.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(movie, retained)
        subprocess.run([sys.executable, "-B", "experiments/E105-eight-four-nearer-fish/verify.py",
                        "--movie", str(retained), "--out", str(folder), "--start", str(first), "--end", str(last)],
                       cwd=ROOT, check=True)
    assert e290.sha(retained) == e290.sha(movie)
    validation = load(folder / "validation.json")
    tc = load(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == e290.sha(trace)
    assert validation["hashes"]["movie"] == e290.sha(retained)
    assert validation["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    frames = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in e290.rows(trace)}
    assert list(frames) == list(range(first, last+1))
    assert all(frames[f] == ram for f, ram in expected.items())
    return dict(movie=str(retained.relative_to(HERE)), sha256=e290.sha(retained),
                trace_sha256=e290.sha(trace), matched_ram_frames=len(expected))


def timing_context(found):
    rows = scout.movie_rows(STOCK)
    job = scout.timing(rows, [])
    for index, choice in enumerate(found, 1):
        movie = Path(choice["movie"])
        assert e290.sha(movie) == choice["sha256"]
        other = scout.movie_rows(movie)
        assert rows[:scout.TIMING_BRANCH] == other[:scout.TIMING_BRANCH] and rows[END:] == other[END:]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(rows, other, strict=True))
        inputs = {frame: other[frame-1][1] for frame in range(scout.TIMING_BRANCH+1, END+1)}
        job["trials"].append(scout.trial(f"contact-{index:02d}", inputs, rows))
    job["milestones"].append(scout.event("direct-flag", 1277, 1289, scout.FLAG))
    count = len(job["trials"])
    job["limits"] = dict(max_episodes=count+1, max_emulated_frames=scout.TIMING_BRANCH +
                         (count+2)*(scout.TIMING_END-scout.TIMING_BRANCH))
    return job


def timed(found, action):
    if not found:
        return None
    job = timing_context(found)
    if action == "timing":
        run("timing", STOCK, job)
    folder = OUT / "timing"
    receipt = load(folder / "run.json")
    path = folder / "milestones.csv"
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["outputs_sha256"][path.name] == e290.sha(path)
    outcomes = {}
    for r in e290.rows(path):
        outcomes.setdefault(r["episode_id"], {})[r["milestone_id"]] = int(r["frame"]), bytes.fromhex(r["ram_hex"])
    assert outcomes["stock-repeat"] == outcomes["baseline"] and outcomes["baseline"]["one-two"][0] == 2486
    contenders = [name for name in outcomes if name.startswith("contact-")]
    leader = min(contenders, key=lambda name: (outcomes[name].get("one-two", (9999, ))[0],
                                               outcomes[name].get("timer-write", (9999, ))[0], name))
    summary = {trial: {mark: f for mark, (f, _) in values.items()} for trial, values in outcomes.items()}
    if action == "timing":
        return summary
    movie = folder / "candidates" / f"{leader}.fm2"
    assert e290.sha(movie) == receipt["candidate_sha256"][movie.name]
    pin = verify(movie, dict(outcomes[leader].values()), BRANCH, scout.TIMING_END, "timed-direct", action == "verify")
    return dict(observed=summary, pinned=pin)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("check", "prepare", "scout", "timing", "verify", "report"))
    stage = cli.parse_args().stage
    assert e290.sha(STOCK) == STOCK_SHA
    archive = {name: archived(case) for name, case in CASES.items()}
    if stage in ("check", "prepare"):
        counts = []
        for name, (movie, _) in archive.items():
            config = preparation(CASES[name], movie)
            stair.validate_config(config, stair.h.read_movie(movie)[3])
            counts.append(config["limits"]["max_emulated_frames"])
            if stage == "prepare":
                run(f"prepare-{name}", movie, config)
        assert sum(counts) == 2770
        if stage == "check":
            for movie, _ in archive.values():
                config = contact_job(movie)
                assert len(config["trials"]) == 54 and config["limits"]["max_emulated_frames"] == 2228
                stair.validate_config(config, stair.h.read_movie(movie)[3])
            print("Checked both pinned roots and both fixed input layouts without gameplay.")
        else:
            print(json.dumps(prepared(archive)[1], indent=2))
        return
    ready, preparation_observations = prepared(archive)
    if stage == "scout":
        for name, (movie, _) in ready.items():
            run(f"scout-{name}", movie, contact_job(movie))
    observations, founders, checked, found = scout_results(ready)
    if stage in ("scout", "timing"):
        result = timed(found, stage) if stage == "timing" else observations
        print(json.dumps(result, indent=2))
        return
    pinned = {}
    for name, (movie, frames) in founders.items():
        first = CASES[name]["branch"]
        samples = {first: archive[name][1][first], **frames}
        pinned[name] = verify(movie, samples, first, END, CASES[name]["saved"], stage == "verify")
    print(json.dumps(dict(preparation=preparation_observations, contact=observations, checked_controls=checked,
                          pinned=pinned, timed=timed(found, stage)), indent=2))


if __name__ == "__main__":
    main()
