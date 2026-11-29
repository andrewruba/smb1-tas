#!/usr/bin/env python3
"""Scout earlier stock 8-3 facing and brakes for a camera-safe shell fall."""

import argparse
from itertools import groupby, product
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OBSERVER = runpy.run_path(str(ROOT / "experiments/E282-eight-three-westbound-shell/scout.py"))
MOVIE = OBSERVER["MOVIE"]
OUT = ROOT / "local/experiments/E284"
PINNED = OUT / "fceux-visible-deep-001"
WITNESS = Path(__file__).resolve().parent / "candidates/visible-deep-shell.fm2"
WITNESS_TRIAL = "cross-1-j13982-1"
BRANCH = {"facing": 13898, "short": 13940}
END = 14125
CAMERA_LIMIT = 2062
DEPTHS = {"194": (194, 227), "196-202": (196, 202), "203": (203, 227), "210": (210, 227)}
LEFT, RUN_LEFT, JUMP_LEFT = ".L......", ".L....B.", ".L....BA"
FACE_START = {"opposed": {13899: "RL......"},
              "left-recover": {13899: LEFT, 13900: "R......A"},
              "left-coast": {13899: LEFT}}
CHECKPOINTS = {*BRANCH.values(), 13900, 13940, 13941, 13946, 13984, 13985, 14000, 14062}


def reference():
    trace = OBSERVER["ARCHIVE"] / "trace.csv"
    assert OBSERVER["digest"](MOVIE) == OBSERVER["MOVIE_SHA"]
    assert OBSERVER["digest"](trace) == OBSERVER["TRACE_SHA"]
    archive = {int(row["frame"]): row for row in OBSERVER["rows"](trace)
               if int(row["frame"]) in CHECKPOINTS}
    assert set(archive) == CHECKPOINTS
    for frame, x, fraction in ((13898, 146, 16), (13940, 251, 16)):
        row = archive[frame]
        assert tuple(int(row[key]) for key in ("x_page", "x", "x_sub", "y", "state", "speed", "facing")) == (
            7, x, fraction, 112, 0, 40, 1)
    return archive


def facing_masks():
    brakes = {"prep-only": {}}
    for onset in range(13972, 13986):
        brakes[f"turn-{onset}"] = dict.fromkeys(range(onset, END + 1), RUN_LEFT)
    for start, length, resume in product((13968, 13972, 13976), (2, 4), (13982, 13985)):
        brakes[f"p{start}-{length}-r{resume}"] = {
            **dict.fromkeys(range(start, start + length), LEFT),
            **dict.fromkeys(range(resume, END + 1), RUN_LEFT),
        }
    return {f"{face}-{turn}": {**facing, **brake}
            for (face, facing), (turn, brake) in product(FACE_START.items(), brakes.items())}


def short_masks(original):
    branches = {}
    for crossing, launch, hold in product(range(1, 5), range(13966, 13987, 4), (1, 3)):
        release = {frame: original[frame - 1][:7] + "." for frame in range(13941 + crossing, 13947)}
        branches[f"cross-{crossing}-j{launch}-{hold}"] = {
            **release,
            **dict.fromkeys(range(launch - 1, END + 1), RUN_LEFT),
            **dict.fromkeys(range(launch, launch + hold), JUMP_LEFT),
        }
    return branches


def schedules(arm):
    original = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    assert original[13898:13900] == ["R.......", ".......A"]
    assert original[13940:13946] == [".......A"] * 6
    variants = facing_masks() if arm == "facing" else short_masks(original)
    assert len(variants) == (81 if arm == "facing" else 48)
    trials = []
    for trial, edits in variants.items():
        changed = [(frame, pad) for frame, pad in sorted(edits.items()) if pad != original[frame - 1]]
        segments = []
        for frame, pad in changed:
            if segments and segments[-1]["frame"] + segments[-1]["length"] == frame and segments[-1]["buttons"] == pad:
                segments[-1]["length"] += 1
            else:
                segments.append(dict(frame=frame, length=1, buttons=pad))
        trials.append(dict(id=trial, edits=segments))
    return trials


def config(arm):
    branch = BRANCH[arm]
    trials = schedules(arm)
    kick = {"0x0010": 1, "0x0017": 0, "0x0059": 208, "0x0047": 2,
            "0x001f": {"min": 132, "max": 196}}
    milestones = [dict(id="west-shell", kind="diagnostic", start_frame=branch + 1,
                       end_frame=END, when=kick)]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def pose(frame, ram):
    return dict(**OBSERVER["pose"](frame, ram), facing=ram[0x33], moving=ram[0x45],
                cache=ram[0x700], force=ram[0x705], saved_pad=ram[0x6FC])


def separation(pose):
    return abs(pose["x"] - pose["shell_x"])


def observations(data):
    notes = OBSERVER["events"](data)
    kick = notes["kick"]
    fell = [p for p in data if kick and p["frame"] >= kick["frame"] and OBSERVER["is_koopa"](p) and
            p["shell_state"] & 0xC0 == 0xC0 and p["engine"] == 8 and p["y"] < 208]
    deep = {}
    for depth, (lower, upper) in DEPTHS.items():
        at_depth = [p for p in fell if 2048 <= p["shell_x"] < 2080 and lower <= p["shell_y"] <= upper]
        reachable = [p for p in at_depth if p["camera"] <= CAMERA_LIMIT and OBSERVER["within_camera"](p)
                     and not p["shell_offscreen"]]
        deep[depth] = dict(first=next(iter(at_depth), None),
                           min_camera=min(at_depth, key=lambda p: (p["camera"], separation(p)), default=None),
                           closest_any=min(at_depth, key=separation, default=None),
                           closest_accessible=min(reachable, key=separation, default=None),
                           strict_camera=any(p["camera"] <= int(p["shell_x"]) for p in reachable))
    extra_launch = next((p for previous, p in zip(data, data[1:]) if 13966 <= p["frame"] <= 13986 and
                         previous["state"] == 0 and p["state"] == 1 and p["vy"] < 0 and p["saved_pad"] & 128), None)
    return dict(**notes, deep=deep, gap_launch=next(p for p in data if p["frame"] == 13941),
                extra_launch=extra_launch)


def report(arm, definition, archive):
    run = OUT / arm / "native-001"
    receipt = json.loads((run / "run.json").read_text())
    trace = run / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == definition
    assert receipt["hashes_sha256"]["movie"] == OBSERVER["MOVIE_SHA"]
    assert receipt["outputs_sha256"][trace.name] == OBSERVER["digest"](trace)
    expected = ["baseline", *(trial["id"] for trial in definition["trials"])]
    results = []
    for (name, group), trial in zip(groupby(OBSERVER["rows"](trace), key=lambda r: r["episode_id"]), expected, strict=True):
        assert name == trial
        data = [pose(int(row["frame"]), bytes.fromhex(row["ram_hex"])) for row in group]
        assert [p["frame"] for p in data] == list(range(BRANCH[arm], END + 1))
        OBSERVER["original_matches"](data[0], archive[BRANCH[arm]])
        if name == "baseline":
            for p in data:
                if p["frame"] in archive:
                    OBSERVER["original_matches"](p, archive[p["frame"]])
                    assert p["facing"] == int(archive[p["frame"]]["facing"])
        results.append(dict(trial=name, **observations(data)))

    changed = results[1:]
    counts = {label: sum(row[label] is not None for row in changed)
              for label in ("stomp", "kick", "extra_launch", "first_fall", "catch", "first_failure")}
    depths = {}
    for depth in DEPTHS:
        entries = [(row["trial"], row["deep"][depth]) for row in changed]
        minimum_camera = [dict(trial=trial, **hit["min_camera"]) for trial, hit in entries if hit["min_camera"]]
        accessible = [dict(trial=trial, **hit["closest_accessible"]) for trial, hit in entries if hit["closest_accessible"]]
        active = [dict(trial=trial, **hit["closest_any"]) for trial, hit in entries if hit["closest_any"]]
        depths[depth] = dict(reached=len(active), accessible=len(accessible),
                             camera_at_or_west_of_shell=sum(hit["strict_camera"] for _, hit in entries),
                             camera_leader=min(minimum_camera, key=lambda p: (p["camera"], separation(p)), default=None),
                             closest=min(active, key=separation, default=None),
                             closest_accessible=min(accessible, key=separation, default=None))
    kicks = [dict(trial=row["trial"], **row["kick"]) for row in changed if row["kick"]]
    return dict(arm=arm, definition_commit=receipt["source"]["commit"], counters=receipt["counters"],
                counts=counts, min_camera_kick=min(kicks, key=lambda p: (p["camera"], p["frame"]), default=None),
                gap_launch_facings=sorted({r["gap_launch"]["facing"] for r in changed}),
                depth_screens=depths, catches=[r for r in changed if r["catch"]],
                trace_sha256=OBSERVER["digest"](trace))


def verified_witness():
    receipt = json.loads((PINNED / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    native = OUT / "short/native-001"
    exported = native / "candidates" / (WITNESS_TRIAL + ".fm2")
    trace = PINNED / "trace.csv"
    digest = OBSERVER["digest"]
    rows = OBSERVER["rows"]
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"]["movie"] == digest(WITNESS) == digest(exported)
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    expected = {int(r["frame"]): r["ram_hex"] for r in rows(native / "trace.csv") if r["episode_id"] == WITNESS_TRIAL}
    pinned = {int(r["frame"]): r["ram_hex"] for r in rows(trace)}
    assert list(pinned) == list(range(BRANCH["short"], END + 1)) and pinned == expected
    assert all(len(bytes.fromhex(ram)) == 2048 for ram in pinned.values())
    checkpoints = [pose(frame, bytes.fromhex(pinned[frame])) for frame in (13981, 13982, 14014, 14055, 14056, 14057, 14062)]
    keys = ("frame", "x", "y", "vy", "speed", "camera", "shell_x", "shell_y", "shell_state", "shell_offscreen")
    return dict(trial=WITNESS_TRIAL, movie_sha256=digest(WITNESS), trace_sha256=digest(trace),
                matched_ram_frames=len(pinned), checkpoints=[{k: p[k] for k in keys} for p in checkpoints])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=(*BRANCH, "all"))
    parser.add_argument("action", choices=("check", "run", "report"))
    args = parser.parse_args()
    archive = reference()
    if args.arm == "all":
        if args.action != "report":
            parser.error("Select an individual arm to check or run.")
        print(json.dumps(dict(arms=[report(arm, config(arm), archive) for arm in BRANCH],
                              witness=verified_witness()), indent=2))
        return
    definition = config(args.arm)
    text = json.dumps(definition, indent=2) + "\n"

    def harness(path, *options):
        subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--config", str(path),
                        "--movie", str(MOVIE), *options], cwd=ROOT, check=True)

    if args.action == "check":
        with TemporaryDirectory(prefix="e284-scout-") as directory:
            path = Path(directory) / "search.json"
            path.write_text(text)
            harness(path, "--check")
    elif args.action == "run":
        folder = OUT / args.arm
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "search.json"
        with path.open("x") as stream:
            stream.write(text)
        harness(path, "--out", str(folder / "native-001"))
    else:
        print(json.dumps(report(args.arm, definition, archive), indent=2))


if __name__ == "__main__":
    main()
