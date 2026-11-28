#!/usr/bin/env python3
"""Compare controller exits from the two measured E254 SMB1 wall positions."""

import argparse
import json
import os
from itertools import product
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E255"
E254 = ROOT / "experiments/E254-four-two-compensated-clip-approach"
sys.path.insert(0, str(E254))
import compensate as reference
import remainder as motion
from scout import config as stock_exit_config


h = reference.fallback.h
files = reference.fallback
digest = files.digest
WORKER = reference.BRANCH_WORKER
VERIFY = files.VERIFY
FIRST, LAST = 6796, 6843
NEUTRAL, B, RIGHT, BOTH = "........", "......B.", "R.....B.", "RL....B."
DIRECTIONS = (B, ".L....B.", RIGHT, BOTH)
SEEDS = {
    "force196": ("late-phase-1", "136b5f1c6e242cd7205e05c4eeb91cb2cdc41f33da2552cb6f022fc4ea4d74ce",
                 "44e38a823652592e23306b47003ca5b5e0f396395002babce13ecc4da1d15daf"),
    "force252": ("late-phase-4", "c934c4797c90de41ef278e6240d3c4125f2ca51fa7b2603b8ec8a922ca0e09f8",
                 "610ed28a1a4cdc0899fb247b4710a55499c91e901bf94b7fc188c9134bf6e5b7"),
}


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def seed(label):
    name, movie_hash, root_hash = SEEDS[label]
    movie = E254 / "candidates" / f"{name}.fm2"
    archive = reference.OUT / f"{name}-fceux"
    assert digest(movie) == movie_hash
    capture = reference.snapshot(archive, movie, FIRST, LAST)
    assert reference.sha256(capture[FIRST]).hexdigest() == root_hash
    return movie, capture


def changed(schedule, first, replacements):
    return schedule[:first - FIRST - 1] + tuple(replacements) + schedule[first - FIRST - 1 + len(replacements):]


def schedules(original):
    seen, paths = {original}, {}

    def keep(name, pads):
        if pads not in seen:
            paths[name] = pads
            seen.add(pads)

    for launch in (6797, 6798, 6799):
        for entry in stock_exit_config(launch)["trials"]:
            pads = original
            for edit in entry["edits"]:
                pads = changed(pads, edit["frame"], (edit["buttons"],) * edit["length"])
            keep(f"standard-{launch}-{entry['id']}", pads)
    approaches = ((NEUTRAL,), (NEUTRAL, NEUTRAL), (NEUTRAL, B), (B, NEUTRAL),
                  (NEUTRAL, BOTH), (BOTH, NEUTRAL))
    for index, prepare in enumerate(approaches):
        for first, second, hold in product(range(4), range(4), (1, 2, 3)):
            pads = [*prepare, DIRECTIONS[first], DIRECTIONS[second]]
            pads.extend([RIGHT] * (6820 - FIRST - len(pads)))
            for step in range(len(prepare), len(prepare) + hold):
                pads[step] = pads[step][:7] + "A"
            keep(f"neutral-{index}-{first}{second}-a{hold}", changed(original, FIRST + 1, pads))
    for frame, raw in product(range(6799, 6811), range(8)):
        mask = ["."] * 8
        for bit, column in ((1, 0), (2, 1), (4, 6)):
            if raw & bit:
                mask[column] = h.BUTTONS[column]
        keep(f"pulse-{frame}-{raw}", changed(original, frame, ("".join(mask),)))
    assert len(paths) <= 1380
    return paths


def setup(label):
    movie, capture = seed(label)
    _, lines, indices, _ = h.read_movie(movie)
    pads = [lines[index].decode("ascii").split("|") for index in indices[FIRST:LAST]]
    assert all(row[1] == "0" for row in pads)
    original = tuple(row[2] for row in pads)
    paths = schedules(original)
    outcomes = {"control": original, **paths, "restored": original}
    folder = OUT / label
    job = dict(branch=FIRST, root=capture[FIRST].hex(), out=str(folder), trials=[
        dict(name=name, pads=[[first, src[3]] for first, src in zip(plan, pads, strict=True)])
        for name, plan in outcomes.items()])
    return movie, capture, paths, folder, "return " + h.lua_value(job) + "\n"


def run(label):
    movie, _, paths, folder, job = setup(label)
    tools = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / tools["baseline"]["local_rom_path"]
    binary = Path(tools["fceux"]["binary_path"])
    assert digest(rom) == tools["baseline"]["rom_file_sha256"]
    assert digest(binary) == tools["fceux"]["binary_sha256"]
    folder.mkdir(parents=True)
    config, qt = folder / "config", folder / "qt-config/TasEmulators.org"
    config.mkdir()
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job_file = folder / "job.lua"
    job_file.write_text(job)
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    settings = dict(os.environ, E242_REPLAY_JOB=str(job_file), FCEUX_CONFIG_DIR=str(config),
                    XDG_CONFIG_HOME=str(qt.parent))
    print(f"{label}: {len(paths)} distinct changed input histories", flush=True)
    with (folder / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=settings, stdout=log, stderr=subprocess.STDOUT, timeout=240, check=True)
    assert (folder / "complete.txt").read_text() == "ok\n"
    save(folder / "validation.json", {key: digest(path) for key, path in dict(
        job=job_file, worker=WORKER, movie=movie, emulator=binary, rom=rom, trace=folder / "batch.csv").items()})


def trial_rows(folder, record, paths):
    trace = folder / "batch.csv"
    groups = iter(files.rows(trace))
    for name in ("control", *paths, "restored"):
        upper, held, previous, end = None, None, None, None
        for frame in range(FIRST, LAST + 1):
            row = next(groups)
            assert name == row["trial"] and frame == int(row["frame"])
            ram = bytes.fromhex(row["ram_hex"])
            if name in ("control", "restored") or frame == FIRST:
                assert ram == record[frame]
            if upper is None and frame >= 6806 and ram[0x1D] == 0 and ram[0xCE] == 112 and ram[0x0E] == 8:
                upper = frame, ram
            if previous is not None and previous[0x785] and not ram[0x785] and frame <= 6822:
                held = frame - 1, previous
            if frame == LAST:
                end = ram
            previous = ram
        yield name, upper, held, end
    assert next(groups, None) is None


def evaluate(label, budget):
    movie, record, paths, folder, job = setup(label)
    validation = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert validation["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["job"] == reference.sha256(job.encode()).hexdigest()
    assert validation["worker"] == digest(WORKER) and validation["movie"] == digest(movie)
    assert validation["trace"] == digest(folder / "batch.csv")
    supports, fastest, timed_now = {}, None, []
    count, possible_camera, modeled, spent = 0, 0, [], 0
    for name, landing, last_held, end in trial_rows(folder, record, paths):
        if name not in paths:
            continue
        pace = reference.point(LAST, end)
        if pace["engine"] == 8 and pace["separation"] >= 132:
            if fastest is None or pace["x"] > fastest["x"]:
                fastest = dict(trial=name, **pace)
            if pace["x"] * 16 >= motion.TARGET:
                timed_now.append(name)
        if landing is None:
            continue
        count += 1
        frame, ram = landing
        if ram[0x490] != 255 or ram[0x704]:
            continue
        x, _, speed, _, camera = files.course(ram)
        timer = ram[0x785]
        if (x + motion.relaxed_motion(speed, max(0, timer - 1))) // 16 - camera < 132:
            continue
        possible_camera += 1
        state = (frame, x, camera, motion.movement(ram), timer)
        coarse = x + motion.relaxed_motion(speed, LAST - frame)
        choice = dict(trial=name, support=reference.point(frame, ram),
                      last_camera_hold=reference.point(*last_held) if last_held else None, pace=pace, coarse=coarse)
        if state not in supports or pace["x"] > supports[state]["pace"]["x"]:
            supports[state] = choice
    retained = sorted(supports.items(), key=lambda pair: (-pair[1]["coarse"], -pair[1]["pace"]["x"], pair[0]))
    for (frame, x, _, velocity, _), choice in retained[:24]:
        if spent >= budget:
            break
        try:
            cap, cost = motion.search(frame, x, velocity, budget - spent)
        except AssertionError:
            spent = budget
            break
        spent += cost
        modeled.append(dict(**choice, exact_bound=cap, advances=cost))
    modeled.sort(key=lambda row: (-row["exact_bound"], -row["pace"]["x"], row["trial"]))
    strongest = modeled[0] if modeled else (retained[0][1] if retained else fastest)
    assert strongest is not None
    return dict(root_movie_sha256=digest(movie), trace_sha256=validation["trace"], changed=len(paths),
                upper_supports=count, camera_usable=possible_camera, distinct_open=len(retained),
                best_coarse_x=retained[0][1]["coarse"] / 16 if retained else None,
                exact_crossers=[row["trial"] for row in modeled if row["exact_bound"] >= motion.TARGET],
                unmodeled_coarse_gate=sum(row["coarse"] >= motion.TARGET for _, row in retained) -
                    sum(row["coarse"] >= motion.TARGET for row in modeled),
                actual_gate=timed_now, modeled_advances=spent, ranked_exact=modeled,
                witness=strongest, fastest=fastest)


def witness(label, result, *, run_it):
    parent, _, paths, branch, _ = setup(label)
    name = result["witness"]["trial"]
    _, lines, indices, _ = h.read_movie(parent)
    data = h.edited_movie(lines, indices, {"edits": [dict(frame=frame, length=1, buttons=pad)
                                                   for frame, pad in enumerate(paths[name], FIRST + 1)]})
    movie, folder = OUT / f"{label}-best.fm2", OUT / f"{label}-best-fceux"
    if run_it and not movie.exists():
        movie.write_bytes(data)
    assert movie.read_bytes() == data
    if run_it and not folder.exists():
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT, check=True)
    capture = reference.snapshot(folder, movie, FIRST, LAST)
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in files.rows(branch / "batch.csv")
                if row["trial"] == name}
    assert capture == observed and len(capture) == LAST - FIRST + 1
    retained = HERE / "candidates" / movie.name
    if retained.exists():
        assert retained.read_bytes() == data
    return dict(trial=name, movie_sha256=digest(movie), trace_sha256=digest(folder / "trace.csv"), frames=len(capture))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "summarize", "verify", "report"))
    parser.add_argument("--seed", choices=SEEDS)
    args = parser.parse_args()
    labels = [args.seed] if args.seed else list(SEEDS)
    result, budget = {}, 5_000_000
    for label in labels:
        if args.stage == "check":
            print(label, len(setup(label)[2]))
        elif args.stage == "run":
            run(label)
        else:
            item = evaluate(label, budget)
            budget -= item["modeled_advances"]
            if args.stage in ("verify", "report"):
                item["pinned"] = witness(label, item, run_it=args.stage == "verify")
            result[label] = item
    if result and args.stage in ("summarize", "report"):
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
