#!/usr/bin/env python3
"""Compare earlier stock NES steering across twelve saved clip phases."""

import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E254"
sys.path.insert(0, str(ROOT / "experiments/E237-four-two-remake-clip-phases"))
import fallback
import rescue


axis = importlib.util.spec_from_file_location("clip_axis", ROOT / "experiments/E145-four-two-roof-corner-contact/corner.py")
corner = importlib.util.module_from_spec(axis)
axis.loader.exec_module(corner)

FIRST, EDIT_END, DEEP, SUPPORT, END = 6772, 6781, 6796, 6813, 6843
WORK, STATES = 10_000_000, 200_000
BRANCH_WORKER = ROOT / "experiments/E242-four-two-remake-clip-exit/replay.lua"


def snapshot(folder, movie, first, last):
    report = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    tools = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["hashes"]["movie"] == fallback.digest(movie)
    assert report["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert fallback.digest(trace) == report["trace_sha256"]
    result = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in fallback.rows(trace)
              if first <= int(row["frame"]) <= last}
    assert list(result) == list(range(first, last + 1))
    return result


def roots():
    _, generated = fallback.movies()
    states = {}
    for force, (omissions, expected) in generated.items():
        movie = fallback.OUT / f"fallback-force-{force}.fm2"
        assert movie.read_bytes() == expected and omissions
        folder = fallback.OUT / f"fceux-force-{force}-001"
        state = snapshot(folder, movie, FIRST, FIRST)[FIRST]
        assert fallback.course(state) == (7009, 176, 40, force - 208, 326)
        states[force] = movie, observed(state)
    return states


def observed(ram):
    return fallback.position(ram), corner.roof.ram_state(ram), ram[0x490]


def tile(ram, x, y):
    column = (x // 16) % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + (y & 240) - 32]


def step(state, raw, ram):
    x, motion, sides = state
    move = corner.lateral(motion, raw & 3, sides)
    x += move[0]
    integer, y = x // 16, ram[0xCE]
    vy = int.from_bytes(ram[0x9F:0xA0], signed=True)
    if vy < 0 and y % 16 >= 4 and tile(ram, integer + 8, y + 18):
        return None
    foot = vy >= 0 and any(tile(ram, integer + offset, y + 32) for offset in (3, 12))
    if foot and y % 16 >= 5:
        return corner.impede(x, move, move[4])
    for offset, side in ((2, 2), (13, 1)):
        if tile(ram, integer + offset, y + 24):
            return corner.impede(x, move, side)
    return x, move, 255


def reference():
    control = snapshot(rescue.REPLAY, rescue.MOVIE, FIRST, DEEP)
    saved = observed(control[FIRST])
    for frame in range(FIRST + 1, DEEP + 1):
        ram = control[frame]
        saved = step(saved, ram[0x6FC], ram)
        assert saved == observed(ram), (frame, saved, observed(ram))
    return control


def rank(control, anchors, edit_end, already_seen):
    active = {state: (force, b"") for force, (_, state) in anchors.items()}
    advances, layers = 0, []
    for frame in range(FIRST + 1, DEEP + 1):
        ram = control[frame]
        x, _, sides = observed(ram)
        following = {}
        for state, (force, path) in active.items():
            edits = range(4) if frame <= edit_end else (ram[0x6FC] & 3,)
            for raw in edits:
                advances += 1
                next_state = step(state, raw, ram)
                if next_state is None or next_state[0] // 16 != x // 16 or next_state[2] != sides:
                    continue
                if frame < 6789 and next_state[1][0] <= 0:
                    continue
                followed = path + bytes((raw,)) if frame <= edit_end else path
                following.setdefault(next_state, (force, followed))
        assert advances <= WORK and len(following) <= STATES, (frame, advances, len(following))
        active = following
        layers.append(dict(frame=frame, retained=len(active), advances=advances))
    leading = {}
    diagnostic = {}
    for (x, motion, sides), (phase, masks) in sorted(active.items(), key=lambda row: (-row[0][0], -row[0][1][1])):
        force = motion[1]
        key = x, motion, sides
        if motion[0] != 0 or key in already_seen:
            continue
        row = dict(x=x / 16, force=force, cache=motion[2], sides=sides,
                   phase=phase, directions=list(masks), motion=list(motion))
        if x >= 479.5 * 16:
            leading.setdefault(force, row)
        if edit_end > EDIT_END and 479.3125 * 16 <= x < 479.5 * 16 and force >= 144:
            diagnostic.setdefault(x, {}).setdefault(force, row)
    candidates = sorted(leading.values(), key=lambda row: (row["force"] < 144, -row["x"], -row["force"]))[:6]
    if not candidates:
        for position in sorted(diagnostic, reverse=True)[:2]:
            candidates.extend(list(diagnostic[position].values())[:3])
    return dict(checked_updates=DEEP - FIRST, edit_end=edit_end, advances=advances, layers=layers, terminal=len(active),
                equivalent=sum(state in already_seen for state in active), gate_states=sum(
                    x >= 479.5 * 16 and motion[0] == 0 and motion[1] >= 144 for x, motion, _ in active),
                leaders=candidates), active.keys()


def movie_for(spec, anchors):
    original = rescue.MOVIE.read_bytes()
    parent, _ = anchors[spec["phase"]]
    _, lines, indexes, _ = fallback.h.read_movie(parent)
    rescued = original.splitlines(keepends=True)
    pads = {frame: (rescued[indexes[frame - 1]].split(b"|")[2]) for frame in range(FIRST + 1, DEEP + 1)}
    for frame, raw in enumerate(spec["directions"], FIRST + 1):
        chars = (b"R" if raw & 1 else b".") + (b"L" if raw & 2 else b".")
        pads[frame] = chars + pads[frame][2:]
    pads[6797] = b"......BA"
    pads[6798] = b"......B."
    pads.update(dict.fromkeys(range(6799, 6821), b"R.....B."))
    edits = [dict(frame=frame, length=1, buttons=mask.decode("ascii")) for frame, mask in sorted(pads.items())]
    return fallback.h.edited_movie(lines, indexes, dict(edits=edits))


def point(frame, ram):
    x, y, speed, force, camera = fallback.course(ram)
    return dict(frame=frame, x=x / 16, y=y, speed=speed, force=force, camera=camera,
                separation=x // 16 - camera, side_timer=ram[0x785], engine=ram[0x0E], state=ram[0x1D])


def recovered_replay(label, *, run=False):
    folder = OUT / f"{label}-branch-replay"
    target, parent = OUT / f"{label}.fm2", OUT / "phase-3.fm2"
    control = snapshot(OUT / "phase-3-fceux", parent, FIRST, END)
    prefix, original = {}, {}
    for name, movie in (("control", parent), ("target", target)):
        _, lines, indices, parsed = fallback.h.read_movie(movie)
        prefix[name] = parsed[:FIRST]
        raw = [lines[index].split(b"|") for index in indices[FIRST:END]]
        assert all(fields[1] == b"0" for fields in raw)
        original[name] = [[field.decode("ascii") for field in fields[2:4]] for fields in raw]
    assert prefix["control"] == prefix["target"]
    job = dict(branch=FIRST, root=control[FIRST].hex(), out=str(folder), trials=[
        dict(name=name, pads=original["control" if name == "repeat" else name])
        for name in ("control", "target", "repeat")])
    serialized = "return " + fallback.h.lua_value(job) + "\n"
    tools = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / tools["baseline"]["local_rom_path"]
    binary = Path(tools["fceux"]["binary_path"])
    assert fallback.digest(rom) == tools["baseline"]["rom_file_sha256"]
    assert fallback.digest(binary) == tools["fceux"]["binary_sha256"]
    if run:
        folder.mkdir()
        config = folder / "config"
        config.mkdir()
        (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
        qt = folder / "qt-config/TasEmulators.org"
        qt.mkdir(parents=True)
        (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
        (folder / "job.lua").write_text(serialized)
        command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
                   "--playmov", str(parent), "--loadlua", str(BRANCH_WORKER), str(rom)]
        env = dict(os.environ, E242_REPLAY_JOB=str(folder / "job.lua"), FCEUX_CONFIG_DIR=str(config),
                   XDG_CONFIG_HOME=str(qt.parent))
        with (folder / "run.log").open("w") as log:
            subprocess.run(command, cwd=ROOT, env=env, check=True, timeout=60, stdout=log, stderr=subprocess.STDOUT)
    assert (folder / "complete.txt").read_text() == "ok\n"
    assert (folder / "job.lua").read_text() == serialized
    grouped = {}
    trace = folder / "batch.csv"
    for row in fallback.rows(trace):
        grouped.setdefault(row["trial"], {})[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert grouped["control"] == control == grouped["repeat"]
    assert list(grouped["target"]) == list(control) and grouped["target"][FIRST] == control[FIRST]
    return grouped["target"], fallback.digest(trace)


def playback(spec, anchors, label, *, run):
    movie, folder = OUT / f"{label}.fm2", OUT / f"{label}-fceux"
    recovered = (OUT / f"{label}-branch-replay/complete.txt").exists()
    data = movie_for(spec, anchors)
    if run and not movie.exists():
        with movie.open("xb") as stream:
            stream.write(data)
    assert movie.read_bytes() == data
    if run and not folder.exists() and not recovered:
        subprocess.run([sys.executable, "-B", str(fallback.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True)
    retained = HERE / "candidates" / movie.name
    if retained.exists():
        assert retained.read_bytes() == data
    if recovered:
        captured, trace_hash = recovered_replay(label)
        method = "pinned_fceux_from_verified_original_start_prefix"
    else:
        captured = snapshot(folder, movie, FIRST, END)
        trace_hash = fallback.digest(folder / "trace.csv")
        method = "pinned_fceux_cold_movie"
    assert observed(captured[FIRST]) == anchors[spec["phase"]][1]
    deep = point(DEEP, captured[DEEP])
    floor = point(SUPPORT, captured[SUPPORT])
    pace = point(END, captured[END])
    support = next((frame for frame in range(6808, 6821) if captured[frame][0xCE] == 112
                    and captured[frame][0x1D] == 0 and captured[frame][0x0E] == 8), None)
    score = None
    if support is not None:
        landing = captured[support]
        peak, transitions = rescue.search(support, fallback.position(landing), rescue.movement(landing), 1_000_000)
        score = dict(motion_bound=peak / 16, transitions=transitions)
    return dict(id=label, movie_sha256=sha256(data).hexdigest(), trace_sha256=trace_hash, method=method,
                deep=deep, floor=floor, pace=pace, first_upper_support=point(support, captured[support]) if support else None,
                model=score,
                deep_matches=(deep["x"], deep["force"], deep["y"], deep["speed"], captured[DEEP][0x490]) ==
                (spec["x"], spec["force"], 128, 0, spec["sides"]))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("action", choices=("screen", "replay", "report", "recover-last"))
    args.add_argument("--late", action="store_true")
    args = args.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    anchors, control = roots(), reference()
    model, earlier = rank(control, anchors, EDIT_END, set())
    prefix = "phase"
    if args.late:
        model, _ = rank(control, anchors, 6790, earlier)
        prefix = "late-phase"
    if args.action == "recover-last":
        assert args.late and len(model["leaders"]) == 6
        recovered_replay("late-phase-6", run=True)
        return
    if args.action == "screen":
        print(json.dumps(model, indent=2))
        return
    witnesses = [playback(spec, anchors, f"{prefix}-{index}", run=args.action == "replay")
                 for index, spec in enumerate(model["leaders"], 1)]
    if args.action == "report":
        print(json.dumps(dict(model, witnesses=witnesses), indent=2))


if __name__ == "__main__":
    main()
