#!/usr/bin/env python3
"""Measure a middle-free return from the three verified NES 4-2 right-pipe supports."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E530"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
SOURCE = EXP / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
PARENTS = {
    "early": (7657, EXP / "E442-four-two-right-pipe-phase-restart/candidates/early-right-pipe-return.fm2",
              LOCAL / "E442/fceux-early-carry-001"),
    "middle": (7658, EXP / "E471-four-two-conditional-world-eight-return/candidates/earlier-supported-return.fm2",
               LOCAL / "E471/pin-e278-coast-2"),
    "fast": (7659, EXP / "E518-four-two-early-high-pipe-chain/candidates/third-high-pipe-repaired-suffix.fm2",
             LOCAL / "E518/fceux-repaired-minimal"),
}
DEADLINE, END, PLAYABLE_END = 7710, 7714, 7940
LEFT, A, DOWN = 66, 128, 4
sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry

carry.OUT = OUT
spec = spec_from_file_location("right_return", EXP / "E471-four-two-conditional-world-eight-return/return_path.py")
return_path = module_from_spec(spec)
spec.loader.exec_module(return_path)
stairs = return_path.stairs


def mask(raw):
    return "".join(letter if raw & 1 << bit else "." for bit, letter in enumerate("RLDUTSBA"))


def point(frame, pose):
    return dict(frame=frame, x=pose.x/16, y=pose.y, raw=pose.motion[0], state=pose.state,
                y_speed=pose.vy, sides=pose.sides)


def same_room(ram):
    return (carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
            and ram[0x723] == 1 and ram[0x754] == 1 and not any(ram[0x0f:0x15]))


def authenticate(parent, tiles):
    start, movie, folder = parent
    pinned, sha = carry.pin_samples(movie, folder)
    rows = list(range(start, END+1))
    actual_latch = next(f for f in rows if pinned[f][0x0e] == 3)
    assert all(same_room(pinned[f]) for f in range(start, actual_latch))
    assert return_path.trim.world_eight(pinned[actual_latch]) and pinned[actual_latch][0x6fc] == DOWN
    assert carry.fm2.read_movie(movie)[3][:7161] == carry.fm2.read_movie(SOURCE)[3][:7161]
    assert (stairs.pose(pinned[start]).state, pinned[start][0xce], carry.signed(pinned[start][0x57])) == (0, 128, -24)
    for f in range(start+1, actual_latch+1):
        assert stairs.wall.step(stairs.pose(pinned[f-1]), pinned[f][0x6fc]) == stairs.pose(pinned[f])
    assert return_path.mouth(stairs.pose(pinned[actual_latch]), tiles)
    return {f: pinned[f] for f in rows}, dict(movie_sha256=carry.digest(movie), trace_sha256=sha,
                    actual_latch=actual_latch, matched_movement_updates=actual_latch-start,
                    support=point(start, stairs.pose(pinned[start])),
                    checkpoint=point(DEADLINE, stairs.pose(pinned[DEADLINE])))


def on_pipe(pose, left):
    x = pose.x//16
    return pose.state == 0 and pose.y == 128 and any(left <= x+d < left+32 for d in (3, 12))


def hit_head(before, after, raw, jump, tile):
    if jump:
        vy, force, gravity = (-5, 0, 40) if before.motion[2] >= 25 else (
            (-4, 0, 30 if before.motion[2] >= 16 else 32))
    elif before.state == 1 and before.vy < 0:
        vy, force = before.vy, before.force
        gravity = before.gravity if before.previous_a and raw & A else before.fall
    else:
        return False
    return (vy+(force+gravity)//256 < 0 and after.vy == 1 and after.y % 16 >= 4
            and tile(after.x//16+8, after.y+18) == 0x61)


def walk(samples, first, hold, tile, tap=None):
    start = min(samples)
    pose = stairs.pose(samples[start])
    path, steps = {}, 0
    first_ground = None
    head, passed, left_support, latch, snapshot = None, None, None, None, None
    early_down = None
    last = point(start, pose)
    for f in range(start+1, END+1):
        raw = (samples[f][0x6fc] if f <= start+2 and f < first else LEFT)
        if tap and f == tap[0] and f < first:
            raw = tap[1]
        if first <= f < first+hold:
            raw |= A
        path[f] = raw
        if f == first and (not on_pipe(pose, 928) or pose.previous_a):
            break
        if f >= DEADLINE and first_ground is None:
            contact = stairs.wall.step(pose, DOWN)
            steps += 1
            if f == 7712:
                early_down = point(f, contact)
            if return_path.mouth(contact, tile):
                latch = point(f, contact)
                left_support = left_support or latch
                break
        after = stairs.wall.step(pose, raw)
        steps += 1
        last = point(f, after)
        if f >= first:
            if head is None and hit_head(pose, after, raw, f == first, tile):
                head = point(f, after)
            if on_pipe(after, 800):
                left_support = left_support or point(f, after)
            elif after.state == 0:
                first_ground = point(f, after)
                break
        if f == DEADLINE:
            snapshot = point(f, after)
        if not passed and after.x < 852*16 and after.y <= 128:
            passed = point(f, after)
        if after.y > 192:
            break
        pose = after
    result = dict(launch=first, hold=hold, head=head, middle_pass=passed, left_support=left_support,
                  intervening_ground=first_ground, latch=latch, deadline=snapshot,
                  down_7712=early_down, last_sample=last)
    if tap:
        result["ground_tap"] = dict(frame=tap[0], pad=mask(tap[1]))
    return result, path, steps


def rank(result):
    latch, passed, support, head = (result[key] for key in ("latch", "middle_pass", "left_support", "head"))
    return (bool(latch), -latch["frame"] if latch else 0,
            bool(support), -support["frame"] if support else 0,
            bool(passed), -passed["frame"] if passed else 0,
            bool(head), head["frame"] if head else 0,
            result["last_sample"]["frame"], -result["last_sample"]["x"])


def screen(samples, tiles):
    start = min(samples)
    cases, advances = {}, 0
    for first, hold in product(range(start+1, start+14), range(6, 33)):
        label = f"j{first}-a{hold}"
        result, path, updates = walk(samples, first, hold, tiles)
        advances += updates
        cases[label] = result, path
    best = max(cases, key=lambda label: rank(cases[label][0]))
    other = [label for label in cases if cases[label][0]["head"] and label != best]
    witness = max(other, key=lambda label: rank(cases[label][0]), default=None)
    report = dict(schedules=len(cases), advances=advances,
                  head_contacts=sum(bool(result["head"]) for result, _ in cases.values()),
                  middle_passes=sum(bool(result["middle_pass"]) for result, _ in cases.values()),
                  left_supports=sum(bool(result["left_support"]) for result, _ in cases.values()),
                  latches=dict((f, sum(bool(result["latch"] and result["latch"]["frame"] == f)
                                       for result, _ in cases.values())) for f in range(DEADLINE, END+1)),
                  leading={label: cases[label][0] for label in (best, witness) if label})
    return report, {label: cases[label] for label in report["leading"]}


def candidate_masks(path, result, samples):
    start = min(samples)
    pads = {f: path.get(f, LEFT) for f in range(start+1, END+1)}
    if result["latch"]:
        pads[result["latch"]["frame"]] = DOWN
    elif result["left_support"]:
        pads[END] = DOWN
    return tuple(mask(pad) for pad in pads.values())


def native(label, samples, choices, play, batch_name=None):
    start, movie, _ = PARENTS[label]
    named = [(case, candidate_masks(path, result, samples)) for case, (result, path) in choices.items()]
    job = carry.job_for(movie, start, END, named, ((start, END),))
    batch_name = batch_name or label
    rows, receipt = carry.batch(batch_name, movie, job, play)
    assert rows.pop("baseline") == samples
    original = carry.fm2.read_movie(movie)[3]
    observations = {}
    for case, poses in rows.items():
        result, _ = choices[case]
        candidate = OUT / batch_name / "candidates" / f"{case}.fm2"
        assert receipt["candidates"][candidate.name] == carry.digest(candidate)
        current = carry.fm2.read_movie(candidate)[3]
        assert current[:start] == original[:start] and current[END:] == original[END:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(current, original, strict=True))
        movement = stairs.pose(poses[start])
        entry = None
        checked = 0
        for f in range(start+1, END+1):
            raw = poses[f]
            if raw[0x0e] == 3:
                assert return_path.trim.world_eight(raw)
                entry = f
            if not same_room(raw) and entry is None:
                break
            if raw[0xce] > 192:
                break
            movement = stairs.wall.step(movement, raw[0x6fc])
            assert movement == stairs.pose(raw), (case, f, movement, stairs.pose(raw))
            checked += 1
            if entry is not None:
                break
        assert entry == (result["latch"]["frame"] if result["latch"] else None), (case, entry)
        observations[case] = dict(movie_sha256=carry.digest(candidate), matched_moves=checked,
                                  latch=entry, expected=result["latch"])
    return dict(advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                observations=observations), rows


def pin(chosen, rows, play, batch_name=None, end=END):
    parent, case = chosen
    start = PARENTS[parent][0]
    movie = OUT / (batch_name or parent) / "candidates" / f"{case}.fm2"
    suffix = f"-{batch_name}-{end}" if batch_name else ""
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux{suffix}-{platform}"
        if play and not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(start), "--end", str(end)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").exists():
            samples, digest = carry.pin_samples(movie, folder)
            assert all(samples[f] == raw for f, raw in rows.items())
            result = dict(parent=parent, case=case, movie_sha256=carry.digest(movie),
                          trace_sha256=digest, matched_samples=len(rows))
            if end == PLAYABLE_END:
                latch = next(f for f in samples if samples[f][0x0e] == 3)
                playable = next(f for f in range(latch+1, end+1)
                                if samples[f][0x0e] == 8 and return_path.trim.world_eight(samples[f]))
                retained = HERE / "candidates" / "direct-world-eight-7712.fm2"
                if play and not retained.exists():
                    retained.parent.mkdir(exist_ok=True)
                    shutil.copyfile(movie, retained)
                assert carry.digest(retained) == carry.digest(movie)
                result.update(trace_end=end, playable=playable, latch=latch,
                              retained=str(retained.relative_to(ROOT)))
            return result
    raise RuntimeError(f"Independent playback incomplete for {parent} {case}")


def follow_up(samples, tiles, play):
    schedules, total, leading = 0, 0, {}
    latches = {f: 0 for f in range(DEADLINE, 7714)}
    for first, hold in product((7670, 7671), range(16, 21)):
        for frame, pad in product(range(7660, first), (0, 1, 2, 3, 64, 65, 66, 67)):
            if pad == (samples[frame][0x6fc] if frame <= 7661 else LEFT):
                continue
            schedules += 1
            result, path, updates = walk(samples, first, hold, tiles, (frame, pad))
            total += updates
            if result["latch"]:
                f = result["latch"]["frame"]
                if f < 7714:
                    latches[f] += 1
                    old = leading.get(f)
                    if old is None or result["latch"]["x"] < old[1]["latch"]["x"]:
                        leading[f] = (f"j{first}-a{hold}-t{frame}-p{pad}", result, path)
    assert schedules <= 800 and total <= 50_000
    candidates = {case: (result, path) for f, (case, result, path) in sorted(leading.items())
                  if f <= 7712}
    selected = dict(list(candidates.items())[:2])
    control = walk(samples, 7670, 16, tiles)[0]
    assert control["latch"]["frame"] == 7713 and control["deadline"]["x"] == 818
    report = dict(schedules=schedules, advances=total, latches=latches,
                  same_launch_control=control,
                  leading={f: result for f, (_, result, _) in sorted(leading.items())})
    if selected:
        native_report, rows = native("fast", samples, selected, play, "trim")
        assert native_report["advances"] <= 8_000
        case = next(iter(selected))
        report.update(native=native_report, pinned=pin(("fast", case), rows[case], play, "trim", PLAYABLE_END))
    return report


def run(play):
    tiles, terrain = return_path.terrain()
    assert all(tiles(x, 64) == 0x61 for x in range(768, 960, 16))
    assert all(tuple(tiles(x+d, 160) for d in (0, 16)) == (0x10, 0x11) for x in (800, 864, 928))
    controls, reports, tapes, native_reports = {}, {}, {}, {}
    for label, parent in PARENTS.items():
        rows, controls[label] = authenticate(parent, tiles)
        reports[label], choices = screen(rows, tiles)
        native_reports[label], tapes[label] = native(label, rows, choices, play)
        if label == "fast":
            direct = reports[label]["leading"]["j7671-a18"]
            assert direct["down_7712"]["x"] == 813.0625
            follow = follow_up(rows, tiles, play)
    assert sum(result["advances"] for result in reports.values()) <= 120_000
    assert sum(result["advances"] for result in native_reports.values()) <= 25_000
    first, case = max(((p, c) for p in reports for c in reports[p]["leading"]),
                      key=lambda item: rank(reports[item[0]]["leading"][item[1]]))
    pinned = pin((first, case), tapes[first][case], play)
    return dict(terrain_sha256=terrain, parents=controls, modeled=reports, native=native_reports, pinned=pinned,
                ground_tap=follow)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
