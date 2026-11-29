#!/usr/bin/env python3
"""Scout a westbound 8-3 shell and same-slot catch using stock inputs."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
ARCHIVE = LOCAL / "E025/fresh-r000-001"
OUT = LOCAL / "E282"
WITNESS = Path(__file__).resolve().parent / "candidates/early-west-kick.fm2"
PINNED = OUT / "fceux-early-west-kick-001"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
TRACE_SHA = "558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c"
BRANCH = {"post": 13985, "prior": 13959}
END = 14125
SLOT = 1
GAP = range(2048, 2080)
ONSET = (13986, 13987, 13988, 13990, 13992, 13994, 13996, 13998, 14000, 14001, 14002, 14004)
LEFT, RUN_LEFT = ".L......", ".L....B."


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def signed(value):
    return (value + 128) % 256 - 128


def pose(frame, ram):
    i = SLOT
    player_x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    shell_x = 256 * ram[0x6E + i] + ram[0x87 + i] + ram[0x401 + i] / 256
    return dict(frame=frame, x=player_x, y=ram[0xCE], vy=signed(ram[0x9F]),
                speed=signed(ram[0x57]), camera=256 * ram[0x71A] + ram[0x71C],
                engine=ram[0x0E], state=ram[0x1D], shell_x=shell_x, shell_y=ram[0xCF + i],
                shell_y_high=ram[0xB6 + i], shell_vy=signed(ram[0xA0 + i]),
                shell_speed=signed(ram[0x58 + i]), shell_state=ram[0x1E + i],
                shell_id=ram[0x16 + i], shell_live=bool(ram[0x0F + i]),
                shell_dir=ram[0x46 + i], shell_timer=ram[0x796 + i],
                shell_offscreen=ram[0x3D8 + i], shell_touch=ram[0x491 + i] & 1,
                player_box=list(ram[0x4AC:0x4B0]), shell_box=list(ram[0x4B0 + 4 * i:0x4B4 + 4 * i]))


def archive_rows():
    receipt = json.loads((ARCHIVE / "validation.json").read_text())
    trace = ARCHIVE / "trace.csv"
    assert receipt["status"] == "complete" and receipt["input_interventions"] == 0
    assert digest(trace) == receipt["output_sha256"][trace.name] == TRACE_SHA
    assert digest(MOVIE) == receipt["hashes"]["movie"] == MOVIE_SHA
    selected = {int(row["frame"]): row for row in rows(trace)
                if int(row["frame"]) in {*BRANCH.values(), 14000, 14062}}
    initial = selected[BRANCH["post"]]
    assert tuple(int(initial[key]) for key in ("x_page", "x", "x_sub", "y", "y_speed", "speed",
                                               "enemy_state1", "enemy_x1", "enemy_y1")) == (
                                                   8, 107, 144, 170, 252, 40, 4, 115, 184)
    return selected


def schedules(arm):
    original = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]

    def continuous(start, delay=0):
        return {frame: LEFT if frame < start + delay else RUN_LEFT for frame in range(start, END + 1)}

    if arm == "post":
        variants = {f"turn-{start}-b{delay}": continuous(start, delay)
                    for start, delay in product(ONSET, (0, 12, 24))}
    else:
        variants = {f"early-{start}": continuous(start) for start in range(13960, 13986)}
        for start, hold in product(range(13963, 13982, 3), (2, 4, 6)):
            if start + hold <= 13986:
                variants[f"pulse-{start}-{hold}"] = {
                    **dict.fromkeys(range(start, start + hold), LEFT), **continuous(13986)}

    trials = []
    for name, changes in variants.items():
        pads = [changes.get(frame, original[frame - 1]) for frame in range(BRANCH[arm] + 1, END + 1)]
        for frame in range(BRANCH[arm] + 1, min(END, 13985) + 1):
            index = frame - BRANCH[arm] - 1
            pads[index] = pads[index][:7] + original[frame - 1][7]
        edits = []
        frame = BRANCH[arm] + 1
        for pad, group in groupby(pads):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=pad))
            frame += length
        trials.append(dict(id=name, edits=edits))
    return trials


def config(arm):
    branch = BRANCH[arm]
    trials = schedules(arm)
    assert len(trials) == (36 if arm == "post" else 46)
    koopa = {"0x0010": 1, "0x0017": 0}
    kick = {**koopa, "0x0059": 208, "0x0047": 2, "0x001f": {"min": 132, "max": 196}}
    low = {**kick, "0x00b7": 1, "0x006f": 8, "0x0088": {"min": 0, "max": 31},
           "0x00d0": {"min": 194, "max": 255}}
    events = [dict(id=name, kind="diagnostic", start_frame=branch + 1, end_frame=END, when=when)
              for name, when in (("west-shell", kick), ("low-shell", low))]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=END)],
                limits=dict(max_episodes=len(trials)+1, max_emulated_frames=branch+(len(trials)+2)*(END-branch)))


def original_matches(observed, expected):
    assert observed["x"] == 256 * int(expected["x_page"]) + int(expected["x"]) + int(expected["x_sub"]) / 256
    assert observed["camera"] == 256 * int(expected["camera_page"]) + int(expected["camera_x"])
    fields = {"y": "y", "vy": "y_speed", "speed": "speed", "engine": "engine", "state": "state",
              "shell_y": "enemy_y1", "shell_state": "enemy_state1", "shell_id": "enemy_id1",
              "shell_speed": "enemy_speed1", "shell_dir": "enemy_dir1", "shell_live": "enemy_flag1"}
    assert all(observed[k] == signed(int(expected[v])) for k, v in fields.items()
               if k in ("vy", "speed", "shell_speed"))
    assert all(observed[k] == int(expected[v]) for k, v in fields.items() if k not in ("vy", "speed", "shell_speed"))
    assert int(observed["shell_x"]) == 256 * int(expected["enemy_page1"]) + int(expected["enemy_x1"])


def is_koopa(p):
    return p["shell_live"] and p["shell_id"] == 0 and p["shell_y_high"] == 1


def box_gap(one, two):
    return max(0, max(one[0], two[0]) - min(one[2], two[2])) + max(
        0, max(one[1], two[1]) - min(one[3], two[3]))


def within_camera(p):
    shell_x = int(p["shell_x"])
    return shell_x in GAP and p["camera"] <= min(GAP.stop - 1, shell_x + 11)


def events(data):
    stomp = kick = first_fall = first_low = accessible = closest = catch = failure = None
    previous = data[0]
    for p in data:
        if stomp is None and is_koopa(p) and p["shell_state"] == 4:
            stomp = p
        if p["engine"] in (6, 11) and failure is None:
            failure = p
        if stomp is not None and kick is None and is_koopa(p) and p["shell_state"] & 128 and (
                previous["shell_state"], p["shell_dir"], p["shell_speed"]) == (4, 2, -48):
            kick = p
        falling = kick is not None and is_koopa(p) and p["shell_state"] & 0xC0 == 0xC0
        if first_fall is None and falling:
            first_fall = p
        if falling and p["shell_y"] >= 194:
            if first_low is None:
                first_low = p
            if within_camera(p) and not p["shell_offscreen"]:
                if accessible is None:
                    accessible = p
                if p["engine"] == 8 and p["y"] < 208:
                    distance = box_gap(p["player_box"], p["shell_box"])
                    if closest is None or distance < closest["box_gap"]:
                        closest = {**p, "box_gap": distance}
        if catch is None and kick is not None and is_koopa(p) and p["shell_state"] == 4 and (
                p["engine"], p["vy"], p["shell_touch"]) == (8, -4, 1) and previous["shell_state"] & 0xC0 == 0xC0 and (
                p["shell_y"] >= 194 and within_camera(p)):
            catch = p
        previous = p
    return dict(stomp=stomp, kick=kick, first_fall=first_fall, first_low=first_low, accessible=accessible,
                closest=closest, catch=catch, first_failure=failure)


def report(arm, definition, archive):
    run = OUT / arm / "native-001"
    receipt = json.loads((run / "run.json").read_text())
    trace = run / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == definition
    assert receipt["hashes_sha256"]["movie"] == MOVIE_SHA
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    expected = ["baseline", *(trial["id"] for trial in definition["trials"])]
    results = []
    for (name, group), trial in zip(groupby(rows(trace), key=lambda row: row["episode_id"]), expected, strict=True):
        assert name == trial
        data = [pose(int(row["frame"]), bytes.fromhex(row["ram_hex"])) for row in group]
        assert [p["frame"] for p in data] == list(range(BRANCH[arm], END + 1))
        original_matches(data[0], archive[BRANCH[arm]])
        if name == "baseline":
            for p in data:
                if p["frame"] in archive:
                    original_matches(p, archive[p["frame"]])
        results.append(dict(trial=name, **events(data)))

    changed = results[1:]
    counts = {key: sum(row[key] is not None for row in changed)
              for key in ("stomp", "kick", "first_low", "accessible", "catch", "first_failure")}
    kicks = sorted((row for row in changed if row["kick"]), key=lambda row: (row["kick"]["camera"], row["kick"]["frame"]))
    close = sorted((row for row in changed if row["closest"]), key=lambda row: row["closest"]["box_gap"])
    low = [row for row in changed if row["first_low"]]
    west_chases = [row for row in low if row["kick"]["speed"] < 0 and
                   row["first_low"]["camera"] <= GAP.stop - 1]
    return dict(arm=arm, definition_commit=receipt["source"]["commit"], changed=len(changed),
                counters=receipt["counters"], counts=counts, baseline=results[0],
                minimum_camera_kick=kicks[0] if kicks else None,
                earliest_low_trial=min(low, key=lambda row: row["first_low"]["frame"])["trial"] if low else None,
                minimum_low_camera=min((row["first_low"]["camera"] for row in low), default=None),
                timely_camera_at_low=sum(row["first_low"]["camera"] <= GAP.stop - 1 for row in low),
                continuous_west_chase=next((row for row in west_chases if row["trial"] == "early-13981"), None),
                west_chase_closest_at_low=min(west_chases, key=lambda row:
                    row["first_low"]["x"] - row["first_low"]["shell_x"], default=None),
                closest=close[0] if close else None, catches=[row for row in changed if row["catch"]],
                trace_sha256=digest(trace))


def verified_witness():
    receipt = json.loads((PINNED / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    trace = PINNED / "trace.csv"
    native_dir = OUT / "prior/native-001"
    trial = "early-13980"
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"]["movie"] == digest(WITNESS) == digest(native_dir / "candidates" / (trial + ".fm2"))
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    native = {int(r["frame"]): r["ram_hex"] for r in rows(native_dir / "trace.csv") if r["episode_id"] == trial}
    pinned = {int(r["frame"]): r["ram_hex"] for r in rows(trace)}
    assert list(native) == list(range(BRANCH["prior"], END + 1)) and native == pinned
    assert all(len(bytes.fromhex(ram)) == 2048 for ram in pinned.values())
    return dict(trial=trial, movie_sha256=digest(WITNESS), first=BRANCH["prior"], last=END,
                matched_ram_frames=len(pinned), trace_sha256=digest(trace))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=(*BRANCH, "all"))
    parser.add_argument("action", choices=("check", "run", "report"))
    args = parser.parse_args()
    archive = archive_rows()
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
        with TemporaryDirectory(prefix="e282-scout-") as directory:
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
