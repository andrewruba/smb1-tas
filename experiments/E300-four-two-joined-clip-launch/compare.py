#!/usr/bin/env python3
"""Compose measured 4-2 wall falls with bounded fresh-jump inputs."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E300"
FALL = ROOT / "experiments/E279-four-two-falling-clip-steering/steer.py"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
FIRST, FLOOR, END = 6790, 6796, 6843
SHELF = tuple(range(6811, 6819))
DIRECTIONS = ("..", ".L", "R.", "RL")
PADS = tuple(direction + "...." + b + "." for direction, b in product(DIRECTIONS, ".B"))
TARGET, SEPARATION = 9026, 132
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
ROM = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
FCEUX = Path(TOOLCHAIN["fceux"]["binary_path"])

spec = spec_from_file_location("fall_e279", FALL)
fall = module_from_spec(spec)
spec.loader.exec_module(fall)
MOVIE, WORKER = fall.MOVIE, fall.WORKER
sys.path.insert(0, str(ROOT / "experiments/E200-four-two-clip-jump-edge"))
import bound  # noqa: E402


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def movie_rows():
    lines = MOVIE.read_bytes().splitlines(keepends=True)
    indices = [i for i, line in enumerate(lines) if line.startswith(b"|")]
    part = [lines[i].split(b"|") for i in indices[FIRST:END]]
    assert len(part) == END - FIRST and all(row[1] == b"0" for row in part)
    pads = [tuple(value.decode("ascii") for value in row[2:4]) for row in part]
    assert all(len(mask) == 8 for pair in pads for mask in pair)
    return lines, indices, pads


def starts(archived):
    receipt = json.loads((fall.PINNED / "validation.json").read_text())
    trace = fall.PINNED / "batch.csv"
    assert receipt["trace"] == digest(trace)
    assert receipt["movie"] == digest(MOVIE) == fall.MOVIE_SHA
    assert receipt["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"] == digest(ROM)
    assert receipt["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"] == digest(FCEUX)
    assert receipt["worker"] == digest(WORKER)
    labels = dict(zip("nlrb", DIRECTIONS, strict=True))
    seeds = {}
    for row in fall.rows(trace):
        if row["frame"] != "6793" or row["trial"] == "restore":
            continue
        name = row["trial"]
        ram = bytes.fromhex(row["ram_hex"])
        if name == "baseline":
            assert ram == archived[6793]
        keys = "nnn" if name == "baseline" else name.removeprefix("steer-")
        assert len(keys) == 3
        seeds.setdefault(ram, (keys, tuple(labels[key] + "......" for key in keys)))
    assert len(seeds) == 18
    return {keys: (prefix, ram) for ram, (keys, prefix) in seeds.items()}, receipt["trace"]


def definition(name, schedules, checkpoints, horizon, archived):
    def table(items):
        return "{" + ",".join(json.dumps(item) for item in items) + "}"

    assert "control" not in schedules and "restore" not in schedules
    trials = {"control": (), **schedules, "restore": ()}
    folder = OUT / name
    _, _, pads = movie_rows()
    lines = [f"return {{branch={FIRST},root={json.dumps(archived[FIRST].hex())},out={json.dumps(str(folder))},",
             "checkpoints={" + ",".join(f"[{frame}]=true" for frame in checkpoints) + "},pads={"]
    lines.extend(table(pad) + "," for pad in pads[:horizon - FIRST])
    lines.append("},trials={")
    for key, edits in trials.items():
        control = "true" if key in ("control", "restore") else "false"
        lines.append(f"{{name={json.dumps(key)},control={control},edits={table(edits)}}},")
    return "\n".join((*lines, "}}", "")), trials


def batch(name, schedules, checkpoints, horizon, archived, play):
    job, trials = definition(name, schedules, checkpoints, horizon, archived)
    directory = OUT / name
    job_path = directory / "job.lua"
    trace = directory / "batch.csv"
    if play:
        config, qt = directory / "config", directory / "qt-config/TasEmulators.org"
        config.mkdir(parents=True, exist_ok=False)
        qt.mkdir(parents=True)
        (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
        (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
        job_path.write_text(job)
        env = dict(os.environ, E265_REPLAY_JOB=str(job_path), FCEUX_CONFIG_DIR=str(config),
                   XDG_CONFIG_HOME=str(qt.parent), SDL_VIDEODRIVER="dummy")
        env.setdefault("QT_QPA_PLATFORM", "minimal")
        command = [str(FCEUX), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
                   "--playmov", str(MOVIE), "--loadlua", str(WORKER), str(ROM)]
        with (directory / "run.log").open("w") as log:
            subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=480)
    assert (directory / "complete.txt").read_text() == "ok\n"
    assert job_path.read_text() == job
    states = {}
    for key, samples in groupby(fall.rows(trace), key=lambda row: row["trial"]):
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in samples}
        if key in ("control", "restore"):
            assert frames == {frame: archived[frame] for frame in range(FIRST + 1, horizon + 1)}
        else:
            assert tuple(frames) == checkpoints and all(len(ram) == 2048 for ram in frames.values())
        states[key] = frames
    assert list(states) == list(trials)
    return states, digest(trace)


def floors(seeds, archived, play=False):
    schedules = {f"{key}-{index:03}": prefix + (p1 + "......", p2 + "......", p3)
                 for key, (prefix, _) in seeds.items()
                 for index, (p1, p2, p3) in enumerate(product(DIRECTIONS, DIRECTIONS, PADS))}
    data, trace = batch("floors", schedules, (6793, FLOOR), FLOOR, archived, play)
    assert len(schedules) == 2304
    assert all(data[key][6793] == seeds[key.split("-")[0]][1] for key in schedules)
    stock = archived[FLOOR]
    _, _, pads = movie_rows()
    stock_pad = tuple(pad[0] for pad in pads[:FLOOR - FIRST])
    distinct = {}
    for name in schedules:
        ram = data[name][FLOOR]
        x, camera, state = bound.position(ram), bound.camera(ram), bound.movement(ram)
        if (ram[0x0E], ram[0x1D], ram[0xCE]) != (8, 0, 128) or x < 7640 or camera > 363:
            continue
        key = (x, camera, state, ram[0x785], ram[0x490])
        distinct.setdefault(key, name)
    ordered = sorted(distinct, key=lambda key: (-key[0], key[1], -key[3], -key[2][0], -key[2][1], distinct[key]))
    selected = {"stock": (stock_pad, stock)}
    pools, retained = Counter(), Counter()
    stock_key = (bound.position(stock), bound.camera(stock), bound.movement(stock), stock[0x785], stock[0x490])
    for key in ordered:
        speed = key[2][0]
        group = "zero" if speed == 0 else "positive" if speed > 0 else "negative"
        pools[group] += 1
        if key == stock_key or retained[group] >= 6:
            continue
        name = distinct[key]
        retained[group] += 1
        selected[name] = schedules[name], data[name][FLOOR]
    return selected, dict(trace_sha256=trace, schedules=len(schedules), pools=dict(pools),
                          retained=dict(retained), selected={name: pose(FLOOR, ram) for name, (_, ram) in selected.items()})


def launch_set(selected):
    return {f"{name}-j{first}-{hold}-{index:02}": prefix + tuple(
                pad[:-1] + ("A" if first <= frame < first + hold else ".")
                for frame, pad in enumerate((*pair, *("R.....B.",) * 22), 6797))
            for name, (prefix, _) in selected.items()
            for first, hold in product((6797, 6798), (1, 2, 3))
            for index, pair in enumerate(product(PADS, repeat=2))}


def pose(frame, ram):
    data = fall.pose(frame, ram)
    data["x"] = data.pop("x256") / 256
    return data


def launch(selected, archived, play=False):
    schedules = launch_set(selected)
    data, trace = batch("launch", schedules, (FLOOR, *SHELF), SHELF[-1], archived, play)
    assert len(schedules) == len(selected) * 384 <= 7296
    supports = {}
    for name, frames in data.items():
        if name in ("control", "restore"):
            continue
        source = name.split("-j", 1)[0]
        assert frames[FLOOR] == selected[source][1]
        for frame in SHELF:
            ram = frames[frame]
            if tuple(ram[i] for i in (0x0E, 0x1D, 0xCE, 0x490, 0x704)) != (8, 0, 112, 255, 0):
                continue
            x, camera, state, timer = bound.position(ram), bound.camera(ram), bound.movement(ram), ram[0x785]
            key = (frame, x, camera, state, timer)
            offset = max(x // 16 - camera,
                         (x + bound.relaxed_motion(state[0], max(0, timer - 1))) // 16 - camera)
            pace = x + bound.relaxed_motion(state[0], END - frame)
            supports.setdefault(key, (name, pace, offset))

    ordered = sorted(supports.items(), key=lambda item: (-item[1][1], -item[1][2], item[0][0], item[1][0]))
    qualifying = [(key, value) for key, value in ordered if value[1] >= TARGET and value[2] >= SEPARATION]
    modeled, transitions = [], 0
    for (frame, x, camera, state, timer), (name, pace, offset) in qualifying:
        ceiling, used = bound.search(frame, x, state, 2_000_000 - transitions)
        transitions += used
        modeled.append(dict(trial=name, frame=frame, x=x / 16, camera=camera, raw=state[0],
                            force=state[1], timer=timer, separation=offset, relaxed_x=pace / 16,
                            modeled_x=ceiling / 16))
    qualify_names = tuple(dict.fromkeys(value[0] for _, value in qualifying))
    carries = dict.fromkeys(qualify_names[:64])
    for desired, limit in ((True, 32), (False, 64), (True, 64)):
        for _, (name, _, offset) in ordered:
            if len(carries) >= limit:
                break
            if (offset >= SEPARATION) == desired:
                carries.setdefault(name)
    carried = {name: schedules[name] for name in carries}
    report = dict(trace_sha256=trace, schedules=len(schedules), distinct_supports=len(supports),
                  relaxed_qualifying_supports=len(qualifying), qualifying_paths=len(qualify_names),
                  ordinary_model_advances=transitions, modeled_supports=modeled,
                  carried=len(carried), omitted_qualifying_paths=sorted(set(qualify_names) - set(carried)),
                  best_relaxed=[dict(trial=value[0], frame=key[0], pace=value[1] / 16, separation=value[2])
                                for key, value in ordered[:5]])
    return carried, {key: data[key] for key in carried}, report


def carry(schedules, prior, archived, play=False):
    data, trace = batch("carry", schedules, (FLOOR, *SHELF, END), END, archived, play)
    for name in schedules:
        assert all(data[name][frame] == ram for frame, ram in prior[name].items())
    points = {name: pose(END, data[name][END]) for name in schedules}
    viable = {name: point for name, point in points.items() if point["engine"] == 8 and point["speed"] == 40}
    held = {name: point for name, point in viable.items() if point["separation"] >= SEPARATION}
    report = dict(trace_sha256=trace, stock=pose(END, archived[END]), live_at_cap=len(viable),
                  held_at_cap=len(held), qualifiers=[name for name, point in held.items() if point["x"] >= TARGET / 16])
    witnesses = {}
    for label, pool in (("held-camera", held), ("fastest-recovery", viable)):
        changed = {name: point for name, point in pool.items()
                   if any(ram != archived[frame] for frame, ram in data[name].items())}
        if changed:
            best = max(changed, key=lambda name: (changed[name]["x"], changed[name]["separation"], name))
            report[label] = dict(trial=best, **changed[best])
            if best not in witnesses.values():
                witnesses[label] = best
    return witnesses, {name: data[name] for name in witnesses.values()}, report


def verify(witnesses, schedules, prior, archived, play):
    output = {}
    lines, indices, _ = movie_rows()
    for label, name in witnesses.items():
        movie = HERE / "candidates" / (label + ".fm2")
        folder = OUT / ("pinned-" + label)
        changed = lines.copy()
        for index, pad in zip(indices[FIRST:], schedules[name]):
            fields = changed[index].split(b"|")
            fields[2] = pad.encode("ascii")
            changed[index] = b"|".join(fields)
        payload = b"".join(changed)
        if play:
            movie.parent.mkdir(exist_ok=True)
            movie.write_bytes(payload)
            env = dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy")
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(FIRST), "--end", str(END)], env=env, cwd=ROOT, check=True,
                           stdout=sys.stderr)
        assert movie.read_bytes() == payload
        recorded = json.loads((folder / "validation.json").read_text())
        trace = folder / "trace.csv"
        assert recorded["status"] == "complete" and recorded["trace_sha256"] == digest(trace)
        assert recorded["hashes"]["movie"] == digest(movie)
        assert recorded["hashes"]["rom"] == digest(ROM) and recorded["hashes"]["emulator"] == digest(FCEUX)
        frames = fall.samples(fall.rows(trace))
        assert frames[FIRST] == archived[FIRST]
        assert all(frames[frame] == ram for frame, ram in prior[name].items())
        output[label] = dict(trial=name, movie_sha256=digest(movie), trace_sha256=digest(trace),
                             matched_samples=len(prior[name]) + 1)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "floors", "launch", "carry", "verify", "report"))
    stage = parser.parse_args().stage
    archived, archive = fall.reference()
    seeds, seed_trace = starts(archived)
    if stage == "check":
        assert FIRST * 3 + 2306 * 6 + 7298 * 28 + 66 * 53 < 250_000
        print(f"Checked {len(seeds)} archived states and a 250,000-update maximum.")
        return
    report = dict(archive_sha256=archive, seeds_sha256=seed_trace, exact_prefix_states=len(seeds))
    selected, report["floors"] = floors(seeds, archived, stage == "floors")
    if stage != "floors":
        schedules, prior, report["launch"] = launch(selected, archived, stage == "launch")
        if stage != "launch":
            witnesses, observations, report["carry"] = carry(schedules, prior, archived, stage == "carry")
            if stage in ("verify", "report"):
                report["pinned"] = verify(witnesses, schedules, observations, archived, stage == "verify")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
