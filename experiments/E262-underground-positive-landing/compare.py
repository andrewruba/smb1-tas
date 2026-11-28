#!/usr/bin/env python3
"""Compare two fixed controller rows on each underground wall landing."""

import argparse
import csv
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E262"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
WORKER = ROOT / "experiments/E242-four-two-remake-clip-exit/replay.lua"
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
AREAS = {
    "1-2": dict(branch=3585, end=3643, floor=64, movie="early-crossing.fm2",
                experiment="E099-one-two-wall-contact-search", archive="E099/fceux-crossing-001",
                movie_hash="a9e1a9d05db96b900d6a2af962c68b4dc1ba02804c7efede72c08df10869d3c8",
                root_fields=(0, 1, 2686.3125, 62, 2563)),
    "4-2": dict(branch=6795, end=6843, floor=128, movie="late-phase-4.fm2",
                experiment="E254-four-two-compensated-clip-approach", archive="E254/late-phase-4-fceux",
                movie_hash="c934c4797c90de41ef278e6240d3c4125f2ca51fa7b2603b8ec8a922ca0e09f8",
                root_hash="ab7ab93f205796be472138ffa72bc78afc9f05646bdaac441e17f5a1a807d754",
                root_fields=(3, 1, 478.3125, 127, 361)),
}
CONTROL = "inherit-inherit"
RIGHT_B = b"R.....B."
RIGHT_B_A = b"R.....BA"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def saved_trace(folder, movie_hash):
    validation = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    pins = validation["hashes"]
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert pins["movie"] == movie_hash
    assert pins["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert pins["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    return {int(row["frame"]): row for row in read_csv(trace)}, validation["trace_sha256"]


def movie_policies(area):
    movie = ROOT / "experiments" / area["experiment"] / "candidates" / area["movie"]
    assert digest(movie) == area["movie_hash"]
    source = movie.read_bytes().splitlines(keepends=True)
    assert source[0].strip() == b"version 3"
    assert not any(row.startswith(b"savestate ") for row in source)
    indexes = [i for i, line in enumerate(source) if line.startswith(b"|")]
    assert len(indexes) >= area["end"]
    trials = {}
    for first, second in product(("inherit", "run"), ("inherit", "run", "jump")):
        rows = source.copy()
        for frame, policy in enumerate((first, second), area["branch"] + 1):
            index = indexes[frame - 1]
            fields = rows[index].split(b"|")
            if policy != "inherit":
                fields[2] = RIGHT_B if policy == "run" else RIGHT_B_A
            rows[index] = b"|".join(fields)
        pads = []
        for index in indexes[area["branch"]:area["end"]]:
            old, new = source[index].split(b"|"), rows[index].split(b"|")
            assert old[:2] == new[:2] and old[3:] == new[3:] and old[1] == b"0"
            for pad in new[2:4]:
                assert len(pad) == 8 and all(button in (ord("."), ord(" "), letter)
                                             for button, letter in zip(pad, b"RLDUTSBA", strict=True))
            pads.append(tuple(pad.decode("ascii") for pad in new[2:4]))
        trials[f"{first}-{second}"] = (b"".join(rows), pads)
    assert len({sha256(data).digest() for data, _ in trials.values()}) == 6
    assert trials[CONTROL][0] == movie.read_bytes() and trials[CONTROL][1][0][0] == "........"
    return movie, trials


def signed(byte):
    return (byte + 128) % 256 - 128


def pose(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86]
    camera = 256 * ram[0x71A] + ram[0x71C]
    return dict(frame=frame, x=x + ram[0x400] / 256, y=ram[0xCE], speed=signed(ram[0x57]),
                force=ram[0x705], facing=ram[0x33], moving=ram[0x45], side_timer=ram[0x785],
                collision=ram[0x490], camera=camera, separation=x - camera, state=ram[0x1D],
                engine=ram[0x0E])


def ram_samples(rows, first, last):
    ram = {frame: bytes.fromhex(rows[frame]["ram_hex"]) for frame in range(first, last + 1)}
    assert all(len(sample) == 2048 for sample in ram.values())
    return ram


def anchor_samples(name, area, folder):
    archive = ROOT / "local/experiments" / area["archive"]
    observed, archive_hash = saved_trace(archive, area["movie_hash"])
    first, last = area["branch"], area["end"]
    if name == "1-2":
        previous = observed
        observed, anchor_hash = saved_trace(folder / "anchor", area["movie_hash"])
        fields = {"x_speed": "speed", "x_force": "force", "x_absolute": "abs_speed",
                  "area_pointer": "pointer", "entrance_page": "entrance"}
        common = ("world", "level", "mode", "task", "engine", "state", "x_page", "x", "x_sub", "y",
                  "facing", "moving", "camera_page", "camera_x", "collision", "side_timer")
        for frame in range(first, min(max(previous), last) + 1):
            for old, new in (*fields.items(), *((key, key) for key in common)):
                assert previous[frame][old] == observed[frame][new], (frame, old)
    else:
        anchor_hash = archive_hash
    samples = ram_samples(observed, first, last)
    root = samples[first]
    start = pose(first, root)
    assert (root[0x75F], root[0x75C], start["x"], start["y"], start["camera"]) == area["root_fields"]
    assert tuple(start[k] for k in ("speed", "force", "facing", "moving", "collision", "side_timer")) == (
        0, 252, 2, 2, 253, 16)
    if "root_hash" in area:
        assert sha256(root).hexdigest() == area["root_hash"]
    return samples, anchor_hash


def fresh_movie(movie, out, area):
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(out),
                    "--start", str(area["branch"]), "--end", str(area["end"])], cwd=ROOT, check=True)


def batch_job(area, samples, trials, folder):
    lines = [f"return {{branch={area['branch']},root={json.dumps(samples[area['branch']].hex())},",
             f"out={json.dumps(str(folder))},trials={{"]
    for trial in (*trials, "restore"):
        _, pads = trials[CONTROL if trial == "restore" else trial]
        lines.append(f"{{name={json.dumps(trial)},pads={{")
        lines.extend(f"{{{json.dumps(p1)},{json.dumps(p2)}}}," for p1, p2 in pads)
        lines.append("}},")
    return "\n".join((*lines, "}}", ""))


def run_batch(area, movie, samples, trials, folder):
    rom = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
    emulator = Path(TOOLCHAIN["fceux"]["binary_path"])
    assert digest(rom) == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert digest(emulator) == TOOLCHAIN["fceux"]["binary_sha256"]
    config, qt = folder / "config", folder / "qt-config/TasEmulators.org"
    config.mkdir(parents=True)
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = folder / "job.lua"
    job.write_text(batch_job(area, samples, trials, folder))
    env = dict(os.environ, E242_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    with (folder / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=100)
    assert (folder / "complete.txt").read_text() == "ok\n"


def report(name, area, samples, anchor_hash, trials, folder):
    batch = folder / "batch"
    assert (batch / "complete.txt").read_text() == "ok\n"
    assert (batch / "job.lua").read_text() == batch_job(area, samples, trials, batch)
    observed = {}
    for row in read_csv(batch / "batch.csv"):
        ram = observed.setdefault(row["trial"], {})
        frame = int(row["frame"])
        assert frame not in ram
        ram[frame] = bytes.fromhex(row["ram_hex"])
    assert list(observed) == [*trials, "restore"]
    assert observed.pop("restore") == observed[CONTROL] == samples
    first, last = area["branch"], area["end"]
    result = []
    for trial, ram in observed.items():
        assert list(ram) == list(samples) and all(len(sample) == 2048 for sample in ram.values())
        assert ram[first] == samples[first]
        data, pads = trials[trial]
        movie_hash = sha256(data).hexdigest()
        landing = pose(first + 1, ram[first + 1])
        entry = dict(trial=trial, movie_sha256=movie_hash, controller_1=[p1 for p1, _ in pads[:2]],
                     landing=landing, next=pose(first + 2, ram[first + 2]), end=pose(last, ram[last]),
                     positive_landing=landing["state"] == 0 and landing["y"] == area["floor"] and
                     landing["speed"] > 0, first_raw_40=next(
                         (f for f in ram if ram[f][0x57] == 40), None))
        if name == "4-2":
            entry["first_upper_support"] = next((pose(f, state) for f, state in ram.items()
                                                 if (state[0x0E], state[0x1D], state[0xCE]) == (8, 0, 112)),
                                                None)
        direct = folder / trial / "direct"
        if (direct / "validation.json").exists():
            cold, cold_hash = saved_trace(direct, movie_hash)
            assert ram_samples(cold, first, last) == ram
            entry["direct_trace_sha256"] = cold_hash
        result.append(entry)
    return dict(area=name, parent_sha256=area["movie_hash"], root_sha256=sha256(samples[first]).hexdigest(),
                anchor_trace_sha256=anchor_hash, batch_sha256=digest(batch / "batch.csv"),
                restored_control_frames=len(samples), root=pose(first, samples[first]), trials=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", choices=(*AREAS, "all"))
    parser.add_argument("stage", choices=("check", "anchor", "batch", "direct", "report"))
    parser.add_argument("trial", nargs="?")
    args = parser.parse_args()
    if args.area == "all":
        if args.stage != "report":
            parser.error("Use a single area for replay.")
        evidence = dict(worker_sha256=digest(WORKER),
                        emulator_sha256=TOOLCHAIN["fceux"]["binary_sha256"],
                        rom_sha256=TOOLCHAIN["baseline"]["rom_file_sha256"], areas=[])
        for name, area in AREAS.items():
            folder = OUT / name
            _, trials = movie_policies(area)
            samples, anchor_hash = anchor_samples(name, area, folder)
            evidence["areas"].append(report(name, area, samples, anchor_hash, trials, folder))
        print(json.dumps(evidence, indent=2))
        return
    area = AREAS[args.area]
    folder = OUT / args.area
    movie, trials = movie_policies(area)
    if args.stage == "check":
        saved_trace(ROOT / "local/experiments" / area["archive"], area["movie_hash"])
        print(f"{args.area}: {len(trials)} controller policies and archived replay verified.")
        return
    if args.stage == "anchor":
        assert args.area == "1-2"
        fresh_movie(movie, folder / "anchor", area)
        anchor_samples(args.area, area, folder)
        return
    samples, anchor_hash = anchor_samples(args.area, area, folder)
    if args.stage == "batch":
        run_batch(area, movie, samples, trials, folder / "batch")
    elif args.stage == "direct":
        if args.trial not in trials or args.trial == CONTROL:
            parser.error("Choose a changed controller policy for the direct cold replay.")
        trial = folder / args.trial
        trial.mkdir(parents=True, exist_ok=True)
        changed = trial / "trial.fm2"
        changed.write_bytes(trials[args.trial][0])
        fresh_movie(changed, trial / "direct", area)
    else:
        print(json.dumps(report(args.area, area, samples, anchor_hash, trials, folder), indent=2))


if __name__ == "__main__":
    main()
