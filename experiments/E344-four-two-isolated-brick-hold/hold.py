#!/usr/bin/env python3
"""Try an isolated brick contact before the usual 4-2 camera hold."""

import argparse
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry

OUT = ROOT / "local/experiments/E344"
carry.OUT = OUT
SOURCE = ROOT / "experiments/E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
SOURCE_TRACE = ROOT / "local/experiments/E311/fceux-transfer-001"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
BRANCH, SCOUT_END, END = 6756, 6800, 6843
TARGET, CAMERA = 564 * 16 + 2, 132
LEFT = ".L....B."


def tile(ram, x, y):
    column = x // 16 % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + y - 32]


def pinned_control():
    trace, checksum = carry.pin_samples(SOURCE, SOURCE_TRACE)
    initial = trace[BRANCH]
    assert carry.live(initial)
    assert (carry.x16(initial), initial[0xCE], initial[0x57], carry.camera(initial)) == (6369, 173, 40, 286)
    assert [tile(initial, x, 144) for x in (448, 464, 480)] == [0x5A, 0, 0x52]
    return trace, dict(movie_sha256=carry.digest(SOURCE), trace_sha256=checksum,
                       branch=carry.pose(BRANCH, initial),
                       top_row={x: tile(initial, x, 144) for x in (448, 464, 480)})


def approach_schedules():
    for launch, hold, prepare, turn in product(range(6757, 6773), (1, 4, 7, 9, 11, 14, 18, 24),
                                               (False, True), (None, 4, 7, 10, 13, 16, 19)):
        edits = []
        if prepare and launch - 1 > BRANCH:
            edits.append((launch - 1, launch - 1, LEFT))
        if turn is not None:
            start = launch + turn
            edits.extend(((start, start + 1, LEFT), (start + 2, start + 5, carry.NEUTRAL)))
        label = f"launch-{launch}-hold-{hold:02}-prep-{int(prepare)}-turn-{turn or 0:02}"
        yield label, carry.route(BRANCH, SCOUT_END, ((launch, hold),), edits)


@cache
def motion_bound(speed, updates):
    return sum(max(16, min(40, max(0, speed) + 2 * elapsed))
               for elapsed in range(1, updates + 1))


def describe(frame, ram):
    pose = carry.pose(frame, ram)
    speed = pose["speed"]
    optimistic_x = carry.x16(ram) + motion_bound(speed, END - frame)
    last_gap = (carry.x16(ram) + motion_bound(speed, max(0, pose["timer"] - 1))) // 16 - pose["camera"]
    return dict(pose, brick=tile(ram, 448, 144), optimistic_x=optimistic_x / 16,
                current_hold_bound=last_gap)


def isolated_contact_kind(previous, current):
    x = carry.x16(current)
    speed = carry.signed(current[0x57])
    if current[0x785] != 16 or speed != 0 or not carry.live(current):
        return None
    if not 434 * 16 <= x < 464 * 16 or not 117 <= current[0xCE] <= 135:
        return None
    if (x > carry.x16(previous) and current[0x45] == 2 and not current[0x490] & 2):
        return "east-correction"
    if not current[0x490] & 1 and x < 448 * 16:
        return "west-stop"
    return None


def support_kind(frame, current):
    if not carry.live(current) or current[0x1D] != 0:
        return None
    x = carry.x16(current)
    if current[0xCE] == 112 and 436 * 16 <= x < 464 * 16 and current[0x785] > 0:
        return "isolated-support"
    if frame < 6796 and current[0xCE] == 128 and x >= 478 * 16 and current[0x785] > 0:
        return "early-deep-support"
    return None


def state_key(frame, ram):
    # Keep movement, vertical and camera bytes. Block and enemy state can
    # differ because some arcs bump the isolated item brick.
    indexes = (0x1D, 0x45, 0x33, 0x57, 0x86, 0x9F, 0xCE, 0x400, 0x416,
               0x433, 0x490, 0x700, 0x703, 0x705, 0x708, 0x709, 0x70A, 0x71A,
               0x71C, 0x752, 0x783, 0x785)
    return (frame, tuple(ram[index] for index in indexes), tile(ram, 448, 144), ram[0x0F:0x1C])


def scout(control, play):
    unique = {}
    for name, masks in approach_schedules():
        unique.setdefault(masks, name)
    assert len(unique) <= 1792
    jobs = [(name, masks) for masks, name in unique.items()]
    reports, counts, roots, best_by_kind = [], Counter(), {}, {}
    for index, first in enumerate(range(0, len(jobs), 512), 1):
        batch_name = f"scout-{index:02}"
        job = carry.job_for(SOURCE, BRANCH, SCOUT_END, jobs[first:first + 512], ((BRANCH, SCOUT_END),))
        observed, report = carry.batch(batch_name, SOURCE, job, play)
        assert observed.pop("baseline") == {frame: control[frame] for frame in range(BRANCH, SCOUT_END + 1)}
        reports.append({key: value for key, value in report.items() if key != "candidates"})
        for name, samples in observed.items():
            witnessed = set()
            for frame in range(BRANCH + 1, SCOUT_END + 1):
                current = samples[frame]
                kinds = (isolated_contact_kind(samples[frame - 1], current), support_kind(frame, current))
                for kind in kinds:
                    if kind is None:
                        continue
                    witnessed.add(kind)
                    info = describe(frame, current)
                    if frame >= 6796 and kind != "east-correction":
                        continue
                    ranking = (info["optimistic_x"], info["current_hold_bound"], info["separation"], info["x"])
                    existing = best_by_kind.get(kind)
                    if existing is None or ranking > existing[0]:
                        best_by_kind[kind] = ranking, carry.keep_movie(report, name, {"kind": kind, "pose": info})
                    if kind in ("east-correction", "isolated-support", "early-deep-support") and info["optimistic_x"] * 16 >= TARGET:
                        roots.setdefault(state_key(frame, current), (ranking, report, name, kind, info))
            for kind in witnessed:
                counts[kind] += 1
    assert sum(row["advances"] for row in reports) <= 110000
    ordered = sorted(roots.values(), key=lambda row: row[0], reverse=True)
    selected = []
    for _, report, name, kind, info in ordered:
        if len(selected) == 4:
            break
        selected.append(carry.keep_movie(report, name, {"kind": kind, "pose": info}))
    return dict(batches=reports, counts=dict(counts), distinct_eligible=len(roots),
                witnesses={kind: row[1] for kind, row in sorted(best_by_kind.items())},
                selected=selected)


def follow_schedules(branch):
    yield "run-right", carry.route(branch, END)
    for delay, hold, steer in product(range(1, 5), (1, 4, 7, 11), ("right", "neutral", "both")):
        launch = branch + delay
        masked = [] if steer == "right" else [(launch, launch, carry.NEUTRAL if steer == "neutral" else carry.BOTH)]
        yield f"j{delay}-h{hold:02}-{steer}", carry.route(branch, END, ((launch, hold),), masked)


def continuation(scouting, play):
    outcomes, receipts = [], []
    for index, entry in enumerate(scouting["selected"], 1):
        movie = ROOT / entry["path"]
        branch = entry["pose"]["frame"]
        assert carry.digest(movie) == entry["sha256"]
        job = carry.job_for(movie, branch, END, follow_schedules(branch), ((branch, END),))
        observations, report = carry.batch(f"follow-{index:02}", movie, job, play)
        earlier_trace = OUT / movie.parent.parent.name
        archived = next(ram for name, frame, ram in carry.observed(earlier_trace)
                        if (name, frame) == (movie.stem, branch))
        assert observations["baseline"][branch] == archived
        receipts.append({key: value for key, value in report.items() if key != "candidates"})
        for name, samples in observations.items():
            ram = samples[END]
            if not carry.live(ram):
                continue
            pose = carry.pose(END, ram)
            outcomes.append((pose, report, name, entry["kind"]))
    assert sum(row["trials"] for row in receipts) <= 200
    assert sum(row["advances"] for row in receipts) <= 65000
    ranks = lambda row: (-row[0]["separation"], -row[0]["x"], -row[0]["speed"], row[2])
    outcomes.sort(key=ranks)
    leaders = [carry.keep_movie(report, name, {"kind": kind, "pose": pose})
               for pose, report, name, kind in outcomes[:4]]
    qualifies = [carry.keep_movie(report, name, {"kind": kind, "pose": pose})
                 for pose, report, name, kind in outcomes
                 if pose["separation"] >= CAMERA and pose["x"] * 16 >= TARGET and pose["speed"] == 40]
    return dict(batches=receipts, live_endpoints=len(outcomes), leaders=leaders, qualifies=qualifies)


def pin(scouting, followed, play):
    witnesses = scouting["witnesses"]
    choice = (next(iter(followed["qualifies"]), None) or witnesses.get("east-correction")
              or witnesses.get("isolated-support") or witnesses.get("west-stop"))
    if choice is None:
        return None
    source = ROOT / choice["path"]
    assert carry.digest(source) == choice["sha256"]
    stage, episode = source.parent.parent.name, source.stem
    folder = OUT / "pinned-contact"
    samples = {frame: ram for name, frame, ram in carry.observed(OUT / stage) if name == episode}
    movie = HERE / "candidates" / "isolated-contact.fm2"
    if play and not folder.exists():
        movie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, movie)
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(min(samples)), "--end", str(max(samples))],
                       cwd=ROOT, check=True, stdout=sys.stderr)
    saved, trace_hash = carry.pin_samples(movie, folder)
    assert carry.digest(movie) == choice["sha256"] and saved == samples
    return dict(movie=str(movie.relative_to(HERE)), samples_matched=len(saved), trace_sha256=trace_hash, **choice)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "follow", "pin", "report"))
    args = parser.parse_args()
    control, evidence = pinned_control()
    scouting = scout(control, args.stage == "scout")
    if args.stage == "scout":
        print(json.dumps(scouting, indent=2))
        return
    followed = continuation(scouting, args.stage == "follow")
    if args.stage == "follow":
        print(json.dumps(followed, indent=2))
        return
    witness = pin(scouting, followed, args.stage == "pin")
    print(json.dumps(dict(control=evidence, scout=scouting, continuation=followed, pin=witness), indent=2))


if __name__ == "__main__":
    main()
