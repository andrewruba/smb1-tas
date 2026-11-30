#!/usr/bin/env python3
"""Compare four controller jump dates from the pinned NES fast-shore movie."""

import argparse
from collections import defaultdict
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E446"
E441 = HERE.parent / "E441-four-two-west-lift-contact"
MOVE = E441 / "candidates/lift-fast-shore.fm2"
REFERENCE = ROOT / "local/experiments/E441/fceux-earlier-thin-strip-a6-on-6970-left-prep"
spec = importlib.util.spec_from_file_location("lift_replay_helpers", E441 / "lift_contacts.py")
lift = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lift)
helper, stairs = lift.helper, lift.stairs
FIRST, LAST, BRIDGE = 7006, 7085, 7044
CAP_X16 = 17164
COMPOSE = 7056
A = 128
DATES, HOLDS = range(7007, 7011), (1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32)
ROOT_POSES = {7004: (15564, 153, 40, 841, True, 3), 7006: (15644, 154, 40, 846, True, 3)}
BUDGETS = {7004: 10_000, 7006: 12_000}


def schedules():
    original = stairs.movie_pads(MOVE)
    for start, length in product(DATES, HOLDS):
        changed = range(start, start + length)
        assert all(FIRST < f < BRIDGE and original[f - 1] == "R.....B." for f in changed)
        pads = {f: lift.decode(original[f - 1]) | A for f in changed}
        yield stairs.edited_trial(f"a{length}-on-{start}", pads, original)


def replay(pinned):
    trials = list(schedules())
    original = helper.load(E441 / "evidence.json")["pinned"][1]
    assert original["movie_sha256"] == helper.digest(MOVE) and original["retained_movie"] == "candidates/lift-fast-shore.fm2"
    assert original["trace_sha256"] == helper.digest(REFERENCE / "trace.csv")
    root = lift.observe(FIRST, pinned[FIRST])
    assert (root["x16"], root["y"], root["raw"], root["camera"], root["grounded"], root["lift_flag"]) == ROOT_POSES[FIRST]
    config = dict(schema_version=2, branch_frame=FIRST, end_frame=LAST, trials=trials,
                  milestones=[dict(id="vine-active", kind="diagnostic", start_frame=7019, end_frame=7050,
                                   when={"0x0398": 1, "0x001b": 47})],
                  references={}, continuations=[], trace_windows=[dict(start_frame=FIRST, end_frame=LAST)],
                  limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=BUDGETS[FIRST]))
    stairs.validate_config(config, stairs.h.read_movie(MOVE)[3])
    config_path, folder = OUT / "vine.json", OUT / "vine"
    if not folder.exists():
        helper.report(config_path, config)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(MOVE),
                        "--config", str(config_path), "--out", str(folder), "--timeout", "90"],
                       check=True, cwd=ROOT, stdout=sys.stderr)
    settings = helper.load(ROOT / "toolchain.json")
    manifest = helper.load(folder / "run.json")
    assert manifest["status"] == "complete" and manifest["config"] == config
    hashes, counters = manifest["hashes_sha256"], manifest["counters"]
    assert hashes["movie"] == helper.digest(MOVE) and hashes["rom"] == settings["baseline"]["rom_file_sha256"]
    assert hashes["runner"] == helper.digest(ROOT / settings["nesl"]["executable_path"])
    assert counters["episodes"] == len(trials) + 1 and counters["emulated_frames"] <= BUDGETS[FIRST]
    assert counters["control_replays"] == 1 and counters["comparison_frames"] == LAST - FIRST
    path = folder / "trace.csv"
    assert manifest["outputs_sha256"][path.name] == helper.digest(path)
    frames = defaultdict(dict)
    for row in stairs.rows(path):
        frames[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert set(frames) == {"baseline"} | {trial["id"] for trial in trials}
    assert all(list(samples) == list(range(FIRST, LAST + 1)) and samples[FIRST] == pinned[FIRST]
               for samples in frames.values())
    assert frames["baseline"] == pinned
    return frames, manifest


def actors(ram):
    return [(i, ram[0x16 + i], ram[0x6E + i] * 256 + ram[0x87 + i], ram[0xCF + i])
            for i in range(6) if ram[0x0F + i]]


def note(f, ram):
    return dict(lift.observe(f, ram), vine_count=ram[0x398], vine_height=ram[0x399], actors=actors(ram),
                pointer=ram[0x750], entrance=ram[0x751], enemy_offset=ram[0x739], parser_task=ram[0x71F],
                ordinary_occupied=sum(bool(x) for x in ram[0x0F:0x14]))


def tile(ram, x, y):
    column = x // 16 % 32
    return ram[(0x500 if column < 16 else 0x5D0) + column % 16 + y - 32]


def summarize(frames):
    observations = {f: note(f, ram) for f, ram in frames.items()}
    vine = [o for o in observations.values() if o["vine_count"] and any(i == 5 and kind == 47 for i, kind, x, y in o["actors"])]
    plants = [o for o in observations.values() if any(kind == 13 and x == 1352 for _, kind, x, y in o["actors"])]
    shore = next((o for o in observations.values() if o["live"] and o["grounded"] and o["x16"] >= 996 * 16
                  and o["y"] == 176 and o["lift_flag"] in (None, 255)), None)
    end = observations[BRIDGE]
    nearest_head = min((o for o in observations.values() if o["live"] and 1016 <= o["x16"] // 16 <= 1031),
                       key=lambda o: o["y"], default=None)
    retained_line = all(o["x16"] == CAP_X16 + 40 * (f - BRIDGE) and o["raw"] == 40
                        for f, o in observations.items() if f <= BRIDGE)
    compose_line = all(o["x16"] == CAP_X16 + 40 * (f - BRIDGE) and o["raw"] == 40 and o["gap"] == 131 and o["live"]
                       for f, o in observations.items() if f <= COMPOSE)
    obstacle = {f: dict(observations[f], coin_brick=tile(frames[f], 1008, 128), vine_block=tile(frames[f], 1024, 80))
                for f in (7015, 7016)}
    return dict(bridge=end, shore=shore, retained_line=retained_line, first_vine=vine[0] if vine else None,
                final_vine=vine[-1] if vine else None, max_vine_height=max((o["vine_height"] for o in vine), default=0),
                first_source_plant=plants[0] if plants else None, nearest_head=nearest_head,
                late=observations[LAST], compose_line=compose_line, obstacles=obstacle,
                compose=observations[COMPOSE], plant_allocation_comparison=observations[7065])


def pin(case, frames, manifest):
    movie = OUT / "vine" / "candidates" / f"{case}.fm2"
    assert manifest["candidate_sha256"][movie.name] == helper.digest(movie)
    before, after = (path.read_text().splitlines() for path in (MOVE, movie))
    date, changes = 0, []
    for old, new in zip(before, after, strict=True):
        if not old.startswith("|"):
            assert old == new
            continue
        date += 1
        old, new = old.split("|"), new.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            assert FIRST < date < BRIDGE and old[2] == "R.....B." and new[2] == "R.....BA"
            changes.append(date)
    for suffix, driver in (("", "minimal"), ("-retry", "offscreen")):
        folder = OUT / f"fceux-{case}{suffix}"
        validation = folder / "validation.json"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(helper.VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=driver, SDL_VIDEODRIVER="dummy"), check=False,
                           stdout=sys.stderr)
        if validation.exists() and helper.load(validation)["status"] == "complete":
            break
        trace = folder / "trace.csv"
        if trace.exists() and trace.stat().st_size:
            raise RuntimeError(f"Partial FCEUX replay at {folder}")
    else:
        raise RuntimeError(f"No completed FCEUX replay for {case}")
    rows, trace_hash = stairs.pinned(folder, movie, FIRST, LAST)
    assert rows == frames
    retained = HERE / "candidates" / "fast-shore-vine.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, retained)
    return dict(case=case, edits=changes, movie_sha256=helper.digest(movie), fceux_trace_sha256=trace_hash,
                matching_frames=len(rows), movie=retained.relative_to(HERE).as_posix())


def main():
    global FIRST, DATES, HOLDS, OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--early", action="store_true", help="run the 7005–7006 coin-brick clearance comparison")
    if parser.parse_args().early:
        FIRST, DATES, HOLDS = 7004, (7005, 7006), (1, 4, 8, 12, 16, 20, 24, 28, 32)
        OUT = OUT / "early"
    OUT.mkdir(parents=True, exist_ok=True)
    pinned, sha = stairs.pinned(REFERENCE, MOVE, FIRST, LAST)
    frames, manifest = replay(pinned)
    results = {name: summarize(rows) for name, rows in frames.items()}
    helper.report(OUT / "all-schedules.json", results)
    baseline = results.pop("baseline")
    vine = {k: v for k, v in results.items() if v["first_vine"]}
    eligible = {k: v for k, v in vine.items() if v["retained_line"] and v["bridge"]["live"]
                and v["bridge"]["grounded"] and v["bridge"]["y"] == 176 and v["bridge"]["gap"] >= 131}
    composes = {k: v for k, v in vine.items() if v["compose_line"] and v["compose"]["grounded"]
                and v["compose"]["y"] == 176 and v["first_source_plant"] is None
                and v["plant_allocation_comparison"]["camera"] == baseline["plant_allocation_comparison"]["camera"]}
    keep = eligible or composes
    leader = min(keep, key=lambda k: (keep[k]["first_source_plant"] is not None,
                                     keep[k]["shore"]["frame"], int(k.split("-")[0][1:]))) if keep else None
    nearest_head = {f: min((k for k in results if k.endswith(f"-on-{f}")), key=lambda k: results[k]["nearest_head"]["y"])
                    for f in DATES}
    output = dict(parent_trace_sha256=sha, movie_sha256=helper.digest(MOVE), counters=manifest["counters"],
                  native_trace_sha256=manifest["outputs_sha256"]["trace.csv"], baseline=baseline,
                  trial_count=len(results), vine_count=len(vine), eligible_count=len(eligible),
                  composes_count=len(composes), exact_line_count=sum(r["retained_line"] for r in results.values()),
                  plant_count=sum(r["first_source_plant"] is not None for r in results.values()),
                  leading_by_date={f: dict(trial=k, **results[k]) for f, k in nearest_head.items()},
                  longer_reference=dict(trial=f"a32-on-{min(DATES)}", obstacles=results[f"a32-on-{min(DATES)}"]["obstacles"]),
                  witness=dict(pin=pin(leader, frames[leader], manifest), result=keep[leader]) if leader else None)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
