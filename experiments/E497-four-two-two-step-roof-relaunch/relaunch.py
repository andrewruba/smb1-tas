#!/usr/bin/env python3
"""Check the stock 4-2 handoff and two new A8 roof relaunch dates."""

import argparse
import csv
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E497"
E122 = HERE.parent / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
E435 = HERE.parent / "E435-four-two-wider-source-latch/candidates/wider-latch.fm2"
A8 = HERE.parent / "E429-four-two-7579-a31-roof-drop/candidates/left-a8-coast.fm2"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"

spec = importlib.util.spec_from_file_location("earlier_delayed_drop", HERE.parent / "E469-four-two-delayed-roof-drop/drop.py")
drop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drop)
stairs, jump, prior = drop.stairs, drop.jump, drop.prior


def source_handoff():
    checkpoints = (7161, 7208, 7209, 7210, 7211, 7235, 7236, 7711, 7761, 7766, 7767, 7788, 7933)
    e122, base_sha = stairs.pinned(LOCAL / "E122/fceux-retimed-roof-001", E122, 7161, 7933)
    wide, wide_sha = stairs.pinned(LOCAL / "E435/fceux-wider", E435, 7161, 7933)
    compared_fields = (0x0e, 0x1d, 0xce, 0x06de, 0x0747, 0x0750, 0x0751, 0x0752, 0x0772, 0x077f)
    for frame in range(7161, 7237):
        assert all(e122[frame][i] == wide[frame][i] for i in compared_fields), frame
        if frame <= 7209:
            for rows, expected_x in ((e122, 1348 * 16 + 15), (wide, 1349 * 16 + 15)):
                raw = rows[frame]
                assert raw[0x750:0x752] == bytes((47, 0)) and raw[0x6ff] == 0
                assert stairs.pose(raw).x == expected_x
                assert (raw[0x6de], raw[0xce]) == (7209 - frame, 128 + frame - 7161)
    assert stairs.pose(e122[7236]) == stairs.pose(wide[7236])
    assert (stairs.pose(e122[7236]).x, e122[7236][0xce], e122[7236][0x0e]) == (384, 176, 8)
    cadence = LOCAL / "E299/e122/trace.csv"
    receipt = drop.floor.load(HERE.parent / "E299-warps-frame-cadence/evidence.json")["e122"]
    assert drop.floor.digest(cadence) == receipt["trace_sha256"]
    assert drop.floor.digest(E122) == receipt["hashes"]["movie"]
    with cadence.open(newline="") as stream:
        events = {int(row["frame"]): {name: int(value) for name, value in row.items()}
                  for row in csv.DictReader(stream) if 7161 <= int(row["frame"]) <= 7933}
    assert [f for f, row in events.items() if not row["polls"]] == [7211, 7761]
    assert [f for f, row in events.items() if not row["ticks"]] == [7211, 7761]
    assert [f for f, row in events.items() if row["area_init"]] == [7210, 7760]
    assert all(row["paused"] & 1 == row["timer_control"] == 0 for row in events.values())
    fields = dict(engine=0x0e, interval=0x77f, task=0x772, screen_timer=0x7a0, world=0x75f)
    for f in checkpoints:
        assert all(wide[f][address] == e122[f][address] == events[f][name] for name, address in fields.items())
    return dict(source_trace_sha256=[base_sha, wide_sha], cadence_trace_sha256=receipt["trace_sha256"],
                retained_source_x=[stairs.pose(rows[7209]).x / 16 for rows in (e122, wide)],
                equal_timing_frames=76, equal_fields=len(compared_fields),
                checkpoints={f: {key: events[f][key] for key in (*fields, "lag", "area_init")}
                             for f in checkpoints})


def comparison():
    poses, tiles, controls = drop.sources()
    root = poses[100]
    holds = {date: range(1, 33) for date in (7581, 7582)}
    cells, relaxed = drop.hypotheses(root, tiles, holds)
    phases = {pose.motion: pose.x for pose in poses.values()}
    work = prior.Budget(8_000_000, 150_000, 120)
    work.stage = "ground_preparation"
    launches = {}
    for date in range(7579, max(holds)):
        following = {}
        for motion, x in phases.items():
            for moved in jump.ground_moves(motion):
                work.move()
                following[moved] = max(following.get(moved, 0), x + moved[0])
        work.layer(following)
        phases = following
        if date + 1 in holds:
            launches[date + 1] = phases
    evidence, spent, incomplete = drop.compare(cells, launches, tiles, work, relaxed["advances"])
    assert spent <= 8_000_000
    return dict(
        controls=controls, phases=sorted(poses), launch_counts={date: len(states) for date, states in launches.items()},
        relaxed_profiles=relaxed["profiles"], relaxed_cohorts=relaxed["qualifying_cohorts"],
        screened_running_cohorts=sum(len(cell) for cell in cells.values()),
        backward_plus_relaxed_checks=spent, exact=work.receipt(), comparisons=evidence, incomplete=incomplete)


def diagnostics():
    start, end = 7578, 7659
    a8, proof = drop.coasts.baseline()
    assert proof["movie_sha256"] == drop.floor.digest(A8)
    stairs.setup_terrain()
    results = {}
    for label, second in (("right", b"R.....B."), ("left", b".L....B.")):
        lines = A8.read_bytes().splitlines(keepends=True)
        indexes = [i for i, row in enumerate(lines) if row.startswith(b"|")]
        edits = {7579: b"R.....B.", 7580: second, **{f: b"R.....BA" for f in range(7581, 7610)}}
        for frame, pad in edits.items():
            i = indexes[frame - 1]
            fields = lines[i].split(b"|")
            assert fields[1] == b"0"
            fields[2] = pad
            lines[i] = b"|".join(fields)
        movie = OUT / f"{label}-a29.fm2"
        movie.write_bytes(b"".join(lines))
        observations = None
        for platform in ("minimal", "offscreen"):
            folder = OUT / f"{label}-{platform}"
            if not folder.exists():
                subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                                "--out", str(folder), "--start", str(start), "--end", str(end)],
                               env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                               cwd=ROOT, check=False, stdout=sys.stderr)
            if (folder / "complete.txt").is_file():
                observations, pin = stairs.pinned(folder, movie, start, end)
                break
        assert observations is not None and observations[start] == a8[start]
        poses = {f: stairs.pose(raw) for f, raw in observations.items()}
        assert observations[7581][0x6fc] & 128 and not observations[7610][0x6fc] & 128
        assert observations[7596][0x6d6] == 6
        changed = [f for f in range(start + 1, end + 1)
                   if stairs.wall.step(poses[f - 1], observations[f][0x6fc]) != poses[f]]
        controls = (7578, 7579, 7580, 7581, 7596, 7610, 7634, 7635, 7636, 7637, 7659)
        samples = {f: dict(x=poses[f].x / 16, y=poses[f].y, state=poses[f].state,
                           motion=poses[f].motion, fraction=poses[f].fraction,
                           side_timer=observations[f][0x785]) for f in controls}
        results[label] = dict(movie_sha256=drop.floor.digest(movie), trace_sha256=pin,
                              mismatch_frames=changed, samples=samples)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    result = dict(handoff=source_handoff(), roof=comparison())
    if args.pin:
        result.update(diagnostics=diagnostics())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
