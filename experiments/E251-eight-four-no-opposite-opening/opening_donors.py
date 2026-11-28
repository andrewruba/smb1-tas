#!/usr/bin/env python3
"""Compare two archived SMB1 8-4 first rooms against R000."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E182-public-warps-comparison"),
                str(ROOT / "experiments/E245-eight-four-early-return-floor")]
from prepare import adapt
import return_floor as scout


OUT = ROOT / "local/experiments/E251"
STOCK = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
ANTONY = OUT / "antony.fm2"
MARU = ROOT / "local/reference/maru-rtarules-e063-neutral-p2.fm2"
BASELINE = ROOT / "local/experiments/E001/calibration-001/baseline-a"
BRANCH, END = 15223, 15935
JOINS = (4, 8, 16, 24, 32, 40, 52, 80, 180)
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
ROOM_TWO = {**ACTIVE, "0x0750": 229, "0x0751": 7}


def prepare_sources():
    archive = OUT / "6456S.download"
    assert scout.digest(archive) == "80bcfb5e41ae0ec92c9986ebadcfa2edfe555cadc85a21c27921d236bf68501a"
    with ZipFile(archive) as source:
        original = source.read("NoL+R.fm2")
    assert sha256(original).hexdigest() == "fc5fde2e256b3a6c3765d317a648099537ff860bdd890160efd61104f11dcff4"
    if not ANTONY.exists():
        with ANTONY.open("xb") as target:
            target.write(adapt(original, 17882))
    assert scout.digest(ANTONY) == "2c29a4504606faf61d37c9b43a7eef23e7cb8b99dcb6efdc1bd33f7dd4d9d921"
    assert scout.digest(MARU) == "fba0330e1912715ed6b2eacadd829b70559d6ea2b759927a891340575a194cdb"


def milestone(rows, **conditions):
    return next(row for row in rows if all(int(row[key]) == value for key, value in conditions.items()))


def point(row):
    return dict(frame=int(row["frame"]), x=int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256,
                y=int(row["y"]), speed=int(row["x_speed"]), interval=int(row["interval"]), pad=int(row["saved_pad"]))


def donor_result(folder, movie):
    report = json.loads((folder / "measurement.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["hashes"]["movie"] == scout.digest(movie)
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["settings"] == {"PAL": 0, "NewPPU": 0} and report["trace_sha256"] == scout.digest(trace)
    rows = {int(row["frame"]): row for row in scout.read_rows(trace)}
    assert max(rows) >= 19000
    castle = dict(world=7, level=3, mode=1, task=3, area_type=3)
    first = point(milestone(rows.values(), **castle, engine=8, x_page=0, x=40, y=80))
    pipe = point(milestone(rows.values(), **castle, area_pointer=229, entrance_page=7, engine=3))
    second = point(milestone(rows.values(), **castle, area_pointer=229, entrance_page=7, engine=8, x_page=7, x=56))
    world8 = point(milestone(rows.values(), world=7, level=0, mode=1, task=3, engine=3, area_pointer=48,
                             entrance_page=0))
    return dict(entrance=first, opening=point(rows[first["frame"] + 40]), pipe=pipe, room_two=second,
                descent=second["frame"] - pipe["frame"], world8_warp=world8["frame"],
                displayed_axe=report["published_convention_frame"], full_completion=report["full_completion"],
                underwater=report["underwater_ready_frame"], movie_sha256=scout.digest(movie),
                trace_sha256=scout.digest(trace), deadline=point(rows[first["frame"] + 523]),
                ending=report["events"].get("late_ending"))


def inputs(path):
    # Convert the harness parser's bit order to the NES controller bit order.
    return tuple(int(f"{pad:08b}"[::-1], 2) for _, pad, _ in scout.h.read_movie(path)[3])


def transfer(donors, *, pulse=False):
    stock = inputs(STOCK)
    paths, seen = [], set()
    for name, movie in (("antony", ANTONY), ("maru", MARU)):
        row = donors[name]
        start, stop = row["entrance"]["frame"], row["pipe"]["frame"]
        source = inputs(movie)[start:stop]
        base = stock[BRANCH:BRANCH + len(source)]
        options = [("all", source)] + [choice for cut in JOINS for choice in (
            (f"first-{cut}", source[:cut] + base[cut:]), (f"last-{cut}", base[:cut] + source[cut:]))]
        for label, pads in options:
            changed = tuple((frame, pad) for frame, (pad, old) in enumerate(zip(pads, base, strict=True), BRANCH + 1)
                            if pad != old)
            if changed and changed not in seen:
                seen.add(changed)
                paths.append((f"{name}-{label}", dict(enumerate(pads, BRANCH + 1))))
    if not pulse:
        return paths
    pulses = []
    for name, path in [("stock", {}), *paths]:
        for frame in (15746, 15747):
            for label, pad in (("down", 4), ("right-down", 69)):
                edits = path | {frame: pad}
                key = tuple((at, raw) for at, raw in sorted(edits.items()) if raw != stock[at - 1])
                if key and key not in seen:
                    seen.add(key)
                    pulses.append((f"{name}-{label}-{frame % 100}", edits))
    return pulses


def replay(donors, *, pulse):
    label = "down" if pulse else "native"
    paths = transfer(donors, pulse=pulse)
    markers = [scout.marker("first-pipe", 15738, 15780, {**ROOM_TWO, "0x000e": 3}),
               scout.marker("room-two", 15900, END, {**ROOM_TWO, "0x000e": 8, "0x006d": 7,
                                                     "0x0086": 56}, "section")]
    trials = [dict(id=name, edits=list(scout.edits(pads))) for name, pads in paths]
    job = dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=markers,
               references={}, continuations=[], trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                                                              ((15224, 15264), (15739, 15750), (15912, 15923))],
               limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    config = OUT / f"{label}.json"
    with config.open("x") as handle:
        json.dump(job, handle, indent=2)
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(STOCK), "--config", str(config),
                    "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def native_result(donors, *, pulse):
    native = OUT / ("down-001" if pulse else "native-001")
    run = json.loads((native / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for filename in ("milestones.csv", "trace.csv"):
        assert run["outputs_sha256"][filename] == scout.digest(native / filename)
    scores = {key: {} for key in ["baseline", *(name for name, _ in transfer(donors, pulse=pulse))]}
    for row in scout.read_rows(native / "milestones.csv"):
        scores[row["episode_id"]][row["milestone_id"]] = int(row["frame"])
    for row in scout.read_rows(native / "trace.csv"):
        frame = int(row["frame"])
        if frame in (BRANCH + 40, 15746):
            label = "opening" if frame == BRANCH + 40 else "deadline"
            summary = scout.point(row)
            scores[row["episode_id"]][label] = {key: summary[key] for key in ("x", "speed", "y", "effective_down", "engine")}
    assert scores["baseline"]["room-two"] == 15917
    assert all("opening" in row for row in scores.values())
    return scores


def compact_batch(scores):
    changed = {name: row for name, row in scores.items() if name != "baseline"}
    timings = Counter((row.get("first-pipe"), row.get("room-two")) for row in changed.values())
    diag = [(row["deadline"]["x"] % 1024, name) for name, row in changed.items()
            if row["deadline"]["engine"] == 8 and row["deadline"]["effective_down"]
            and 200 <= row["deadline"]["x"] % 1024 <= 284]
    diag.sort(key=lambda entry: (-entry[0], entry[1]))
    return dict(changed=len(changed), timings=[dict(entry=pipe, room_two=arrival, histories=count)
                 for (pipe, arrival), count in timings.items()],
                closest_down=[dict(id=name, **scores[name]["deadline"]) for _, name in diag[:6]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("measure", "replay", "replay-down", "verify", "report"))
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "scripts"))
    from measure_timing import measure

    prepare_sources()
    sources = {"antony": ANTONY, "maru": MARU}
    if args.action == "measure":
        for name, movie in sources.items():
            measure(movie, OUT / f"{name}-timing-001", 19000)
        return
    donors = {name: donor_result(OUT / f"{name}-timing-001", movie) for name, movie in sources.items()}
    stock = donor_result(BASELINE, STOCK)
    if args.action.startswith("replay"):
        replay(donors, pulse=args.action == "replay-down")
        return
    batches = {label: native_result(donors, pulse=label == "down") for label in ("native", "down")}
    timing = ("room-two", "first-pipe")
    candidates = [(batch, name, score) for batch, scores in batches.items() for name, score in scores.items()
                  if name != "baseline" and not name.startswith("stock-")]
    batch, name, lead = min(candidates, key=lambda row: (*(row[2].get(metric, END) for metric in timing),
                                                        -row[2]["opening"]["x"], row[1]))
    witness = OUT / f"{batch}-001" / "candidates" / f"{name}.fm2"
    folder = OUT / "combined-witness-001"
    if args.action == "verify":
        measure(witness, folder, 19000)
    else:
        verified = donor_result(folder, witness)
        assert verified["room_two"]["frame"] == lead["room-two"]
        assert verified["pipe"]["frame"] == lead["first-pipe"]
        early_control = OUT / "down-001/candidates/stock-down-46.fm2"
        control_folder = OUT / "early-down-control-001"
        control = donor_result(control_folder, early_control)
        assert control["deadline"]["pad"] == 4
        shown = control["displayed_axe"]
        images = [f"frame-{frame}.png" for frame in (shown - 1, shown, shown + 1)]
        assert all(scout.digest(control_folder / image) == scout.digest(BASELINE / image) for image in images)
        selected = Path(__file__).with_name("candidates")
        for filename, data in (("donor-transfer.fm2", verified), ("early-down-control.fm2", control)):
            path = selected / filename
            if path.exists():
                assert scout.digest(path) == data["movie_sha256"]
        print(json.dumps(dict(stock=stock, donors=donors,
                              transfers={label: compact_batch(scores) for label, scores in batches.items()},
                              verified=dict(id=name, batch=batch, **verified), early_down_control=control), indent=2))


if __name__ == "__main__":
    main()
