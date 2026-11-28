#!/usr/bin/env python3
"""Replay the twelve nearer 4-2 clip remainder phases in pinned FCEUX."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

from remainder import (BRANCH, CHECKPOINT, DEEP, MOVIE, MOVIE_SHA, OUT, ROOT, SUPPORT, TARGET,
                       camera, course, digest, h, movie_and_archive, pinned, position,
                       preparation, rows)


PRECLIP = 6771
FORCES = tuple(range(208, 253, 4))
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
PHYSICAL = (0x0e, 0x1d, 0xce, 0x9f, 0x416, 0x433, 0x33, 0x45, 0x490, 0x57, 0x700, 0x785)


def movies():
    _, brief = movie_and_archive()
    original = pinned(brief)
    raw, lines, indexes, inputs = h.read_movie(MOVIE)
    assert digest(MOVIE) == MOVIE_SHA and original[PRECLIP][0x705] == 192
    choices = {(192 + 28 * units) % 256: preparation(units) for units in range(64)}
    trials = {}
    for target in FORCES:
        frames = tuple(frame for frame, _, _ in choices[target])
        edits = []
        for frame in frames:
            buttons = lines[indexes[frame - 1]].decode("ascii").split("|")[2]
            assert buttons[:2] == "R."
            edits.append(dict(frame=frame, length=1, buttons="." + buttons[1:]))
        result = h.edited_movie(lines, indexes, dict(edits=edits))
        updated = result.splitlines(keepends=True)
        changed = {i for i, (a, b) in enumerate(zip(lines, updated, strict=True)) if a != b}
        assert changed == {indexes[frame - 1] for frame in frames}
        for frame in frames:
            index = indexes[frame - 1]
            assert inputs[frame - 1][0] == inputs[frame - 1][2] == 0
            assert updated[index] == lines[index][:3] + b"." + lines[index][4:]
        assert len(result) == len(raw)
        trials[target] = (choices[target], result)
    return original, trials


def observation(target, planned, original, evidence_path):
    report = json.loads((evidence_path / "validation.json").read_text())
    trace = evidence_path / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    movie = OUT / f"fallback-force-{target}.fm2"
    assert report["status"] == "complete" and report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["trace_sha256"] == digest(trace)
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(ram) == list(range(BRANCH, CHECKPOINT + 1)) and ram[BRANCH] == original[BRANCH]
    changed = {frame: gain for frame, _, gain in planned}
    running_gain, first_mismatch = 0, None
    for frame in range(BRANCH + 1, PRECLIP + 1):
        running_gain += changed.get(frame, 0)
        before, after = original[frame], ram[frame]
        if (position(before), camera(before), tuple(before[k] for k in PHYSICAL),
            (before[0x705] + running_gain) % 256) != (
                position(after), camera(after), tuple(after[k] for k in PHYSICAL), after[0x705]):
            first_mismatch = frame
            break
    x, y, speed, force, cam = course(ram[CHECKPOINT])
    preclip_force = ram[PRECLIP][0x705]
    return dict(target=target, changed_rows=len(changed), first_prefix_mismatch=first_mismatch,
                actual_preclip_force=preclip_force, after_brake=course(ram[6772]),
                deep=course(ram[DEEP]), deep_state=ram[DEEP][0x1d], deep_mask=ram[DEEP][0x490],
                upper=course(ram[SUPPORT]), upper_state=ram[SUPPORT][0x1d],
                checkpoint=course(ram[CHECKPOINT]), checkpoint_engine=ram[CHECKPOINT][0x0e],
                separation=x // 16 - cam,
                qualifies=(first_mismatch is None and preclip_force == target and
                           ram[CHECKPOINT][0x0e] == 8 and x >= TARGET and x // 16 - cam >= 132),
                movie_sha256=digest(movie), trace_sha256=digest(trace))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "report"))
    parser.add_argument("force", type=int, nargs="?", choices=FORCES)
    args = parser.parse_args()
    if args.stage == "run" and args.force is None:
        parser.error("choose one force for each serial pinned FCEUX replay")
    original, trials = movies()
    targets = FORCES if args.force is None else (args.force,)
    findings = []
    for target in targets:
        plan, data = trials[target]
        movie = OUT / f"fallback-force-{target}.fm2"
        directory = OUT / f"fceux-force-{target}-001"
        if args.stage == "check":
            findings.append(dict(target=target, controlled_rows=[frame for frame, _, _ in plan]))
            continue
        if args.stage == "run":
            with movie.open("xb") as stream:
                stream.write(data)
            subprocess.run([sys.executable, str(VERIFY), "--movie", str(movie), "--out", str(directory),
                            "--start", str(BRANCH), "--end", str(CHECKPOINT)], cwd=ROOT, check=True)
        assert movie.read_bytes() == data
        findings.append(observation(target, plan, original, directory))
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
