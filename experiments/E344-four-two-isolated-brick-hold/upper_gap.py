#!/usr/bin/env python3
"""Compare brake and release inputs in the 4-2 upper-shelf gap."""

import argparse
from collections import Counter
from itertools import product
import json
import shutil
import subprocess
import sys

import hold

carry = hold.carry
BRANCH, END = 6775, 6805
MOVIE = hold.ROOT / "experiments/E128-four-two-clip-steering/candidates/upper-shelf-run.fm2"
ARCHIVE = hold.ROOT / "local/experiments/E128/fceux-upper-shelf-001"


def controls():
    trace, checksum = carry.pin_samples(MOVIE, ARCHIVE)
    observations = {}
    for frame, expected in ((6775, (445.5625, 112, 0)), (6781, (460.5625, 112, 0)),
                            (6782, (463.0625, 112, 2)), (6784, (468.0625, 112, 0))):
        pose = carry.pose(frame, trace[frame])
        assert (pose["x"], pose["y"], pose["state"]) == expected and pose["speed"] == 40
        observations[frame] = pose
    baseline, _ = hold.pinned_control()
    return trace, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=checksum, observed=observations,
                       ordinary_x480_floor=carry.pose(6796, baseline[6796]))


def schedules():
    unique = {}
    for start, mask, duration, further_left, release in product(range(6776, 6783), (hold.LEFT, carry.BOTH),
                                                              range(1, 7), range(5), (0, 4)):
        follow = start + duration
        changes = [(start, follow - 1, mask)]
        if further_left:
            changes.append((follow, follow + further_left - 1, hold.LEFT))
        coast = follow + further_left
        if release:
            changes.append((coast, coast + release - 1, carry.NEUTRAL))
        name = f"b{start}-{('left' if mask == hold.LEFT else 'both')}-{duration}-l{further_left}-c{release}"
        unique.setdefault(carry.route(BRANCH, END, changes=changes), name)
    return [(name, masks) for masks, name in unique.items()]


def dry_contact(ram):
    if not carry.live(ram) or ram[0x57] != 0 or ram[0x785] != 16:
        return None
    y = ram[0xCE]
    direction = ram[0x45]
    if not 117 <= y <= 127 or direction not in (1, 2) or ram[0x9F] >= 128:
        return None
    if ram[0x490] & direction:
        return None
    x = carry.x16(ram) // 16 + (1 if direction == 1 else -1)
    # Descending deep feet act before the side probes. Require a real
    # background sample in the X480 row to count the corresponding stop.
    if not any(x + offset >= 480 and hold.tile(ram, x + offset, y + 32) == 0x52 for offset in (3, 12)):
        return None
    return "east" if direction == 2 else "west"


def scout(control, play):
    jobs = schedules()
    assert len(jobs) <= 840
    counts, roots, receipts, best = Counter(), {}, [], {}
    for i, start in enumerate(range(0, len(jobs), 420), 1):
        job = carry.job_for(MOVIE, BRANCH, END, jobs[start:start + 420], ((BRANCH, END),))
        observations, report = carry.batch(f"gap-{i:02}", MOVIE, job, play)
        assert observations.pop("baseline") == {f: control[f] for f in range(BRANCH, END + 1)}
        receipts.append({key: value for key, value in report.items() if key != "candidates"})
        for name, samples in observations.items():
            seen = set()
            for frame, ram in samples.items():
                if frame == BRANCH or not carry.live(ram):
                    continue
                kind = dry_contact(ram)
                if kind:
                    kind = f"{kind}-deep-foot"
                elif ram[0x1D] == 0 and ram[0xCE] == 128 and carry.x16(ram) >= 468 * 16 and ram[0x785]:
                    kind = "deep-floor"
                else:
                    continue
                seen.add(kind)
                info = hold.describe(frame, ram)
                ranking = (info["optimistic_x"], info["current_hold_bound"], info["separation"], info["x"])
                if kind not in best or ranking > best[kind][0]:
                    best[kind] = ranking, carry.keep_movie(report, name, {"kind": kind, "pose": info})
                if info["optimistic_x"] * 16 >= hold.TARGET:
                    roots.setdefault(hold.state_key(frame, ram), (ranking, report, name, kind, info))
                if kind == "deep-floor" and frame < 6796:
                    seen.add("earlier-deep-floor")
            counts.update(seen)
    assert sum(row["advances"] for row in receipts) <= 46000
    ordered = sorted(roots.values(), key=lambda row: row[0], reverse=True)
    chosen = [carry.keep_movie(report, name, {"kind": kind, "pose": info})
              for _, report, name, kind, info in ordered[:4]]
    return dict(batches=receipts, counts=dict(counts), witnesses={kind: row[1] for kind, row in sorted(best.items())},
                distinct_eligible=len(roots), selected=chosen)


def pin(scouted, followed, play):
    witnesses = scouted["witnesses"]
    choice = (next(iter(followed["qualifies"]), None) or witnesses.get("east-deep-foot")
              or witnesses.get("west-deep-foot") or witnesses.get("deep-floor"))
    if choice is None:
        return None
    source = hold.ROOT / choice["path"]
    assert carry.digest(source) == choice["sha256"]
    folder = hold.OUT / "pinned-gap"
    samples = {frame: ram for name, frame, ram in carry.observed(hold.OUT / source.parent.parent.name)
               if name == source.stem}
    movie = hold.HERE / "candidates/upper-gap-contact.fm2"
    if play and not folder.exists():
        movie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, movie)
        subprocess.run([sys.executable, "-B", str(hold.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(min(samples)), "--end", str(max(samples))],
                       cwd=hold.ROOT, check=True, stdout=sys.stderr)
    saved, trace_hash = carry.pin_samples(movie, folder)
    assert carry.digest(movie) == choice["sha256"] and saved == samples
    return dict(movie=str(movie.relative_to(hold.HERE)), samples_matched=len(saved), trace_sha256=trace_hash, **choice)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "follow", "pin", "report"))
    args = parser.parse_args()
    control, evidence = controls()
    scouted = scout(control, args.stage == "scout")
    if args.stage == "scout":
        print(json.dumps(scouted, indent=2))
        return
    followed = hold.continuation(scouted, args.stage == "follow")
    if args.stage == "follow":
        print(json.dumps(followed, indent=2))
        return
    pinned = pin(scouted, followed, args.stage == "pin")
    print(json.dumps(dict(control=evidence, scout=scouted, continuation=followed, pin=pinned), indent=2))


if __name__ == "__main__":
    main()
