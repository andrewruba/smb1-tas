#!/usr/bin/env python3
"""Replay bounded stock NES 4-2 roof relands and their renewed run-offs."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E253"
MOVIE = ROOT / "experiments/E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
PARENT_TRACE = ROOT / "local/experiments/E123/fceux-earlier-high-floor-001/trace.csv"
PARENT_HASH = "b99164e0af62427c6d02ec3a8b6f1145af6a8f111d83ff48f409f9d7e3229d75"
TRACE_HASH = "1e82c629d2edf8d0ea729db10881ef0a1ce522648eed08984cbca6e67df8a2ae"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
BRANCH, END = 7541, 7665
RIGHT, LEFT, A = 65, 66, 128
sys.path[:0] = [str(ROOT / "experiments/E131-four-two-interleaved-roof-turn"),
                str(ROOT / "scripts")]
import screen as roof  # noqa: E402
from try_inputs_v2 import h, validate_config  # noqa: E402


def read_json(path):
    return json.loads(path.read_text())


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def parent():
    report = read_json(PARENT_TRACE.with_name("validation.json"))
    pins = read_json(ROOT / "toolchain.json")
    assert report["status"] == "complete"
    assert roof.digest(MOVIE) == report["hashes"]["movie"] == PARENT_HASH
    assert roof.digest(PARENT_TRACE) == report["trace_sha256"] == TRACE_HASH
    assert report["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
    return {int(row["frame"]): row["ram_hex"] for row in read_csv(PARENT_TRACE)}


def changed_edits(pads, original):
    changes = [(frame, buttons) for frame, buttons in sorted(pads.items())
               if original[frame - 1] != buttons]
    output = []
    for _, group in groupby(enumerate(changes),
                            key=lambda item: (item[1][0] - item[0], item[1][1])):
        run = [pair for _, pair in group]
        frame, buttons = run[0]
        output.append(dict(frame=frame, length=len(run), buttons=buttons))
    return output


def job(branch, cases):
    def marker(name, start, end, **fields):
        return dict(id=name, kind="diagnostic", start_frame=max(branch + 1, start),
                    end_frame=end, when={**roof.AREA, **fields})

    near_lip = {"0x006d": 3, "0x0086": {"min": 186, "max": 189}}
    right_pipe = {"0x006d": 3, "0x0086": {"min": 148, "max": 188}}
    markers = [
        marker("runoff", 7626, 7640, **{"0x00ce": 32, "0x001d": 2}),
        marker("clearance", 7626, 7650, **{
            "0x00ce": {"min": 56, "max": 63}, "0x0057": {"min": 128, "max": 255}}),
        marker("support", 7644, END, **{**right_pipe, "0x00ce": 128, "0x001d": 0}),
        marker("west-miss", 7644, END, **{
            "0x006d": 3, "0x0086": {"min": 128, "max": 147},
            "0x00ce": {"min": 133, "max": 139}, "0x001d": {"min": 1, "max": 2}}),
        marker("end", END, END),
    ]
    if branch < 7596:
        markers += [
            marker("activation", 7596, 7610),
            marker("roof", 7626, 7634, **{"0x00ce": 32, "0x001d": 0}),
            marker("lip", 7626, 7634, **{**near_lip, "0x00ce": 32, "0x001d": 0}),
        ]
    return dict(schema_version=2, branch_frame=branch, end_frame=END,
                trials=cases, milestones=markers, references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=branch)],
                limits=dict(max_episodes=len(cases) + 1,
                            max_emulated_frames=branch + (len(cases) + 2) * (END - branch)))


def movie_rows(movie):
    return [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]


def scouts():
    original = movie_rows(MOVIE)
    cases = []
    for phase, launch, prep, hold, brake in product(
            range(2), range(7586, 7590), (RIGHT, LEFT), range(15, 21), range(7614, 7621)):
        pads = {frame: "R" + original[frame - 1][1:] for frame in (7542, 7543)} if phase else {}
        pads[launch - 1] = roof.mask(prep)
        for frame in range(launch, END + 1):
            pad = RIGHT if frame < brake else LEFT
            pads[frame] = roof.mask(pad | (A if frame < launch + hold else 0))
        name = f"p{phase}-j{launch}-d{prep & 3}-a{hold}-b{brake}"
        cases.append(dict(id=name, edits=changed_edits(pads, original)))
    assert len(cases) == 672
    return job(BRANCH, cases)


def run_batch(name, movie, config, check=False):
    validate_config(config, h.read_movie(movie)[3])
    if check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
    subprocess.run([sys.executable, str(HARNESS), "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{name}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


def episode_rows(name, initial):
    folder = OUT / f"{name}-001"
    run = read_json(folder / "run.json")
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for filename in ("milestones.csv", "trace.csv"):
        assert roof.digest(folder / filename) == run["outputs_sha256"][filename]
    assert all(row["ram_hex"] == initial for row in read_csv(folder / "trace.csv"))
    return run, read_csv(folder / "milestones.csv")


def pose(row):
    ram = bytes.fromhex(row["ram_hex"])
    return int(row["frame"]), roof.position(ram), roof.ram_state(ram), ram


def best_release(row):
    frame, x, motion, _ = pose(row)
    edge = 957 * 16
    states = {(x, motion)}
    for delay in range(1, 4):
        following, exits = set(), []
        for previous_x, before in states:
            for buttons in range(64, 68):
                after = roof.advance(before, roof.input_class(buttons, True, True))
                moved = previous_x + after[0]
                if moved >= edge:
                    exits.append((after[0], moved))
                else:
                    following.add((moved, after))
        if exits:
            return frame + delay, frame, *min(exits)
        states = following
    return frame + 30, frame, -motion[0], -x


def select_roots(rows):
    roots = {}
    for row in rows:
        if row["episode_id"] == "baseline" or row["milestone_id"] != "lip":
            continue
        frame, x, motion, ram = pose(row)
        if frame > 7632 or x >= 957 * 16:
            continue
        key = frame, x, motion, ram[0x416], ram[0x490], ram[0x0D], ram[0x70A]
        roots.setdefault(key, row)
    return sorted(roots.values(), key=best_release)[:6]


def continuation(row):
    seed = row["episode_id"]
    movie = OUT / "scout-001" / "candidates" / f"{seed}.fm2"
    frame = int(row["frame"])
    original = movie_rows(movie)
    cases = []
    for directions in product(range(4), repeat=3):
        pads = {index: roof.mask(LEFT) for index in range(frame + 1, END + 1)}
        pads.update({frame + offset: roof.mask(64 | direction)
                     for offset, direction in enumerate(directions, 1)})
        change = changed_edits(pads, original)
        if change:
            cases.append(dict(id="turn-" + "".join(map(str, directions)), edits=change))
    return movie, job(frame, cases)


def describe(row):
    frame, x, motion, ram = pose(row)
    return dict(trial=row["episode_id"], frame=frame, x=x / 16, y=ram[0xCE],
                raw_speed=motion[0], force=motion[1], facing=motion[3],
                moving=motion[4], y_fraction=ram[0x416], collision=ram[0x490],
                relaxed_deadline_x=roof.optimistic_x(frame, x, motion[0]) / 16)


def summarize(trace):
    scout, rows = episode_rows("scout", trace[BRANCH])
    baseline = next(row for row in rows if row["episode_id"] == "baseline"
                    and row["milestone_id"] == "end")
    assert baseline["ram_hex"] == trace[END]
    roots = select_roots(rows)
    scopes = [("scout", scout, rows, None)]
    for number, row in enumerate(roots, 1):
        name = f"reland-{number:02d}"
        result, observations = episode_rows(name, row["ram_hex"])
        scopes.append((name, result, observations, row["episode_id"]))
    report = dict(parent_movie_sha256=PARENT_HASH, parent_trace_sha256=TRACE_HASH,
                  batches={}, reland_roots=[describe(row) for row in roots])
    selections, supports, west = [], [], []
    if roots:
        selections.append(("early-reland", "scout", roots[0]["episode_id"]))
    for name, result, observations, seed in scopes:
        changed = [row for row in observations if row["episode_id"] != "baseline"]
        report["batches"][name] = dict(
            seed=seed, distinct_movies=result["distinct_movie_count"],
            restored_controls=result["counters"]["control_replays"],
            milestones_sha256=result["outputs_sha256"]["milestones.csv"],
            counts={tag: sum(row["milestone_id"] == tag for row in changed) for tag in
                    ("activation", "roof", "lip", "runoff", "clearance", "support", "west-miss")})
        supports.extend((name, row) for row in changed if row["milestone_id"] == "support")
        west.extend((name, row) for row in changed if row["milestone_id"] == "west-miss")
    supports.sort(key=lambda pair: describe(pair[1])["relaxed_deadline_x"])
    if supports:
        name, best = supports[0]
        selections.append(("best-support", name, best["episode_id"]))
        report["best_support"] = {"batch": name, **describe(best)}
    report["eligible_supports"] = sum(describe(row)["relaxed_deadline_x"] * 16 <= roof.MOUTH
                                      for _, row in supports)
    report["west_misses"] = len(west)
    report["selected"] = {}
    return report, selections


def bind_witnesses(trace, copy=False):
    report, selections = summarize(trace)
    for label, batch, trial in selections:
        original = OUT / f"{batch}-001" / "candidates" / f"{trial}.fm2"
        candidate = HERE / "candidates" / f"{label}.fm2"
        if copy:
            candidate.parent.mkdir(exist_ok=True)
            shutil.copyfile(original, candidate)
        assert roof.digest(candidate) == roof.digest(original)
        witness = dict(batch=batch, trial=trial, movie_sha256=roof.digest(candidate))
        records = OUT / f"fceux-{label}-001"
        if not copy:
            validation = read_json(records / "validation.json")
            pins = read_json(ROOT / "toolchain.json")
            assert validation["status"] == "complete"
            assert validation["start_frame"] <= BRANCH and validation["end_frame"] >= END
            assert validation["hashes"]["movie"] == witness["movie_sha256"]
            assert validation["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
            assert validation["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
            pinned = records / "trace.csv"
            assert validation["trace_sha256"] == roof.digest(pinned)
            samples = {int(row["frame"]): row["ram_hex"] for row in read_csv(pinned)}
            native = OUT / f"{batch}-001"
            checked = {}
            for filename in ("trace.csv", "milestones.csv"):
                for row in read_csv(native / filename):
                    if row["episode_id"] == trial:
                        frame = int(row["frame"])
                        assert row["ram_hex"] == samples[frame], (label, frame)
                        checked[row.get("milestone_id", "root")] = frame
            assert "root" in checked and checked.get("end") == END
            witness.update(pinned_trace_sha256=validation["trace_sha256"], matched_full_ram=checked)
        report["selected"][label] = witness
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "scout", "continue", "select", "report"))
    action = parser.parse_args().action
    trace = parent()
    if action in ("check", "scout"):
        run_batch("scout", MOVIE, scouts(), check=action == "check")
    elif action == "continue":
        _, rows = episode_rows("scout", trace[BRANCH])
        for number, root in enumerate(select_roots(rows), 1):
            movie, config = continuation(root)
            run_batch(f"reland-{number:02d}", movie, config)
    else:
        print(json.dumps(bind_witnesses(trace, copy=action == "select"), indent=2))


if __name__ == "__main__":
    main()
