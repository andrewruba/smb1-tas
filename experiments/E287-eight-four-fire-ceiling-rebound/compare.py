#!/usr/bin/env python3
"""Check upright Fire Mario's raised-pipe jumps against pinned donor data."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E155-eight-four-wall-contact-model", "E240-eight-four-fire-mario-comparison")]
from catalog import capture, observe_long, room  # noqa: E402
from observe import OUT, checked, digest, load  # noqa: E402
import screen as wall  # noqa: E402


DONORS = {"3665M": ("3665M-001", 65208, 65454), "3728M": ("3728M-002", 65166, 65412)}
APPROACH = 8
HOLD_TIMES = range(7, 21)
MOUTH = range(2436, 2445)


def check_side_probes():
    for px in range(2368, 2467):
        for y in range(40, 104):
            for offset in (2, 13):
                assert not wall.solid(px + offset, y + 8) or wall.solid(px + offset, y + 24)


def fire_step(old, pad):
    after = wall.step(old, pad)
    px = after.x // 16
    assert 2368 <= px < 2467 and 40 <= after.y <= 103
    if after.y >= 78 and (old.vy < 0 or old.state == 0 and pad & 128):
        assert px < 2423  # The small head cannot touch the pipe, even before a side correction.
    if after.vy < 0 and after.y % 16 >= 4 and wall.solid(px + 8, after.y + 4):
        # At ceiling height there is no pipe or side contact to reorder.
        assert after.y + 4 <= 47
        return after._replace(vy=1)
    return after


def motion(frame, pose, before_landing=None):
    result = dict(frame=frame, x=pose.x / 16, y=pose.y, state=pose.state, vy=pose.vy,
                  y_force=pose.force, y_fraction=pose.fraction, raw=pose.motion[0],
                  x_force=pose.motion[1], cache=pose.motion[2], sides=pose.sides)
    if before_landing is not None:
        result["pre_foot_y"] = before_landing
    return result


def reference(name):
    folder_name, start, support = DONORS[name]
    movie = OUT / "source" / f"{name}.fm2"
    expected, pads = checked(name)
    assert movie.read_bytes() == expected
    observed_files = {} if name == "3665M" else dict(worker=observe_long.WORKER,
                                                     driver=Path(observe_long.__file__))
    receipt, trace = capture(OUT / folder_name, digest(movie), load(ROOT / "toolchain.json"), **observed_files)
    assert room(trace[start], 3, 1848) and support - start == 246
    assert trace[support + 21][0x0E] == 3 and room(trace[start + 437], 3, 3128)
    assert not trace[support + 20][0x0B] & 4
    frames = range(support - APPROACH, support + 21)
    poses = {frame: wall.observed(trace[frame]) for frame in frames}
    inputs = {frame: trace[frame][0x6FC] for frame in frames}
    for frame in frames:
        r = trace[frame]
        assert (r[0xE], r[0x754], r[0x756]) == (8, 0, 2)
        assert inputs[frame] == sum((value != 46) << index for index, value in enumerate(pads[frame - 1][2]))
        if frame > support:
            assert r[0x714] == 0
        if frame != frames.start:
            assert fire_step(poses[frame - 1], inputs[frame]) == poses[frame], (name, frame)
    root = poses[support]
    assert (root.y, root.state, root.previous_a, root.sides) == (96, 0, False, 2)
    return receipt, poses, inputs


def approaches(poses, inputs, support):
    base = support - APPROACH
    frontier = {poses[base]: b""}
    transitions = 0
    for frame in range(base + 1, support + 1):
        following = {}
        for pose, witness in frontier.items():
            for lr in range(4):
                pad = inputs[frame] & ~3 | lr
                following.setdefault(fire_step(pose, pad), witness + bytes((pad,)))
                transitions += 1
        frontier = following
    starts = {p: history for p, history in frontier.items()
              if p.state == 0 and p.y == 96 and not p.previous_a and p.motion[2] >= 25 and p.sides == 2}
    assert poses[support] in starts
    return starts, transitions


def jump_screen(roots, hold, support, updates=20):
    frontier = {pose: (history, b"") for pose, history in roots.items()}
    transitions = 0
    for age in range(1, updates + 1):
        following, deadline = {}, {}
        for pose, (approach, jump) in frontier.items():
            for lr in range(4) if age <= 6 else (1,):
                pad = lr | (128 if age <= hold else 0) | (68 if age == updates else 0)
                after = fire_step(pose, pad)
                history = (approach, jump + bytes((pad,)))
                following.setdefault(after, history)
                transitions += 1
                if age == updates:
                    assert pose.state != 0
                    pre_foot_y = pose.y + pose.vy + (pose.fraction + pose.force) // 256
                    deadline.setdefault((after, pre_foot_y), history)
        frontier = following
    landed = [(pose, y) for pose, y in deadline if (pose.state, pose.y) == (0, 64) and 64 <= y <= 68]
    ranked = sorted(landed or deadline, key=lambda row: row[0].x, reverse=True)
    if not ranked:
        return dict(hold=hold, transitions=transitions, airborne_down_states=0, landed_states=0)
    best, y = ranked[0]
    approach, jump = deadline[best, y]
    return dict(hold=hold, transitions=transitions, airborne_down_states=len(deadline), landed_states=len(landed),
                mouth_states=sum(p.x // 16 in MOUTH for p, _ in landed),
                best=motion(support + updates, best, y), approach_pads=approach.hex(" "), jump_pads=jump.hex(" "))


def compare(name):
    _, start, support = DONORS[name]
    receipt, poses, inputs = reference(name)
    approach, advances = approaches(poses, inputs, support)
    hold_results = [jump_screen(approach, hold, support) for hold in HOLD_TIMES]
    root = {poses[support]: b""}
    exact = [jump_screen(root, hold, support) for hold in (11, 12)]
    grant_update = jump_screen(root, 13, support - 1, updates=21)
    end = support + 20
    ceiling = [motion(f, poses[f]) for f in range(support + 2, end + 1)
               if poses[f - 1].vy < 0 and poses[f].vy == 1 and poses[f].y <= 43]
    stock_pipe_support = next((f for f in range(support + 1, end + 1)
                               if (poses[f].y, poses[f].state) == (64, 0)), end + 1)
    stock_a_hold = next(f for f in range(support + 1, end + 1) if not inputs[f] & 128) - support - 1
    assert [f["hold"] for f in hold_results if f["landed_states"]] == [11, 12]
    assert all(f.get("mouth_states", 0) == 0 for f in hold_results)
    assert all(f["best"]["x"] == 2435.4375 for f in exact)
    assert grant_update["best"]["x"] == 2436.9375 and grant_update["best"]["pre_foot_y"] == 66
    columns = ("modeled_updates", "airborne_down_states", "landed_states", "best_x", "pre_foot_y", "mouth_states")
    groups = {}
    for result in hold_results:
        values = (result["transitions"], result["airborne_down_states"], result["landed_states"],
                  result["best"]["x"], result["best"]["pre_foot_y"], result["mouth_states"])
        groups.setdefault(values, []).append(str(result["hold"]))
    compact = {", ".join(holds): dict(zip(columns, values, strict=True)) for values, holds in groups.items()}
    return dict(trace_sha256=receipt["trace_sha256"], movie_sha256=receipt["hashes"]["movie"],
                calibrated_updates=len(poses) - 1, room_start=start,
                stock_wall=motion(support, poses[support]), stock_a_hold=stock_a_hold, stock_ceiling=ceiling,
                stock_pipe_support=stock_pipe_support,
                stock_deadline=motion(end, poses[end]), stock_deadline_pad=inputs[end],
                stock_latch=end + 1, stock_fish=start + 437,
                approach_starts=len(approach), approach_transitions=advances,
                jump_transitions=sum(f["transitions"] for f in hold_results),
                previous_update_cap_x=(poses[support - APPROACH].x + 40 * (APPROACH - 1)) / 16,
                exact_root_attempts=exact, approach_scan=compact,
                hypothetical_one_update_earlier=dict(pose=grant_update["best"], hold=13,
                                                     jump_pads=grant_update["jump_pads"]))


if __name__ == "__main__":
    check_side_probes()
    print(json.dumps(dict(new_emulator_trials=0, donors={name: compare(name) for name in DONORS}), indent=2))
