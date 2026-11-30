#!/usr/bin/env python3
"""Compare the stock NES horizontal inputs before E480's fresh A edge."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E482"
sys.path[:0] = [str(HERE.parent / name) for name in (
    "E214-four-two-held-camera-hop", "E320-four-two-fast-release-source")]
import carry
import hold


E480 = HERE.parent / "E480-four-two-stacked-release-jump"
MOVIE = E480 / "candidates/stacked-running-launch.fm2"
FIRST, LAST_HELD, LAUNCH, CAP, BRIDGE, SHORE = 6934, 6938, 6941, 6954, 6982, 7055
R, B, A = 1, 64, 128


def state(ram):
    return hold.contact.physics.extract(ram), carry.camera(ram), ram[0x785]


def step(before, pad):
    pose, camera, timer = before
    next_pose, _, _ = hold.advance(before, pad)
    timer = max(0, timer - 1)
    assert pose.x16 // 16 - camera >= 112
    if timer == 0:
        camera += max(0, next_pose.x16 // 16 - pose.x16 // 16)
    return next_pose, camera, timer


def verify_floor():
    path = OUT.parent / "E025/fresh-r000-001/columns.csv"
    sha = carry.digest(path)
    assert sha == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in hold.rows(path) if row["visit"] == "9"}
    for idx in (50, 51):
        assert columns[idx][3:8] == bytes((0xc0, 0, 0, 0, 0xc0))
    for idx in (49, 52):
        assert not any(columns[idx][3:8])
    return sha


def control():
    # E480's selected full-game replay starts at 6938. E461 supplies its
    # unchanged 6934–6937 prefix and the same complete state on 6938.
    old = HERE.parent / "E461-four-two-stacked-strip-release-phase"
    movie = old / "candidates/release-force.fm2"
    before, pre_sha = carry.pin_samples(movie, OUT.parent / "E461/carry-trial-0023")
    after, post_sha = carry.pin_samples(MOVIE, OUT.parent / "E480/fceux-a1-6941-prep2")
    old_proof = carry.load(old / "evidence.json")["release"]["pinned"]["trial-0023"]
    new_proof = carry.load(E480 / "evidence.json")["pin"]
    assert (pre_sha, carry.digest(movie)) == (old_proof["carry_trace_sha256"], old_proof["movie_sha256"])
    assert (post_sha, carry.digest(MOVIE)) == (new_proof["trace_sha256"], new_proof["movie_sha256"])
    assert before[LAST_HELD] == after[LAST_HELD]
    samples = before | after
    root = state(samples[FIRST])
    assert (root[0].x16, root[1], root[2], samples[FIRST][0xCE]) == (12918, 681, 5, 112)
    for f in range(FIRST + 1, CAP + 1):
        assert not any(samples[f][addr] for addr in (0x723, 0x704, 0x3A1))
        assert step(state(samples[f - 1]), samples[f][0x6FC]) == state(samples[f]), f
        if f < LAUNCH:
            assert samples[f][0xCE] == 112 and samples[f][0x1D] == 0
    return samples, dict(e461_trace=pre_sha, e480_trace=post_sha, checked_pairs=CAP - FIRST,
                         terrain_sha256=verify_floor())


def screen(samples):
    active = {state(samples[FIRST]): b""}
    layers = []
    updates = 0
    best_held = None
    for frame in range(FIRST + 1, LAUNCH):
        following = {}
        for before, history in active.items():
            for pad in hold.GROUND:
                after = step(before, pad)
                x = after[0].x16 // 16
                assert 800 <= x + 3 < 832 and 800 <= x + 12 < 832
                following.setdefault(after, history + bytes((pad,)))
                updates += 1
        active = following
        layers.append(dict(frame=frame, distinct=len(active), work=updates))
        if frame == LAST_HELD:
            best_held = max(pose.x16 for pose, _, _ in active)
    assert state(samples[LAUNCH - 1]) in active
    projections = {}
    running_launches = 0
    for before, history in active.items():
        if before[0].cache < 25:
            continue
        running_launches += 1
        after = before
        for f in range(LAUNCH, CAP + 1):
            after = step(after, R | B | (A if f == LAUNCH else 0))
            updates += 1
        pose, camera, _ = after
        if pose.speed != 40:
            continue
        gap = pose.x16 // 16 - camera
        projections.setdefault((pose.x16, gap, pose.force), history)
    assert updates <= 2_000_000 and best_held is not None
    benchmark = state(samples[CAP])
    x16 = benchmark[0].x16
    relevant = [key for key in projections if key[0] > x16 and key[1] >= x16 // 16 - benchmark[1]]
    relevant.sort(key=lambda key: (key[1], key[0], key[2]), reverse=True)
    chosen = {f"cap-lead-{i + 1}": projections[key] for i, key in enumerate(relevant[:6])}
    return chosen, dict(layers=layers, updates=updates, best_held_x16=best_held, last_held_gap_x16=best_held - 681 * 16,
                        running_launches=running_launches, proposed=len(relevant), best_projection=max(projections),
                        tied_forces=sorted(force for x, gap, force in projections if x == x16 and gap == x16 // 16 - benchmark[1]),
                        selected={label: list(path) for label, path in chosen.items()})


def replay(chosen, samples):
    if not chosen:
        return None
    carry.OUT = OUT
    edited = [(name, {f: hold.contact.fm2_pad(mask) for f, mask in enumerate(path, FIRST + 1)})
              for name, path in chosen.items()]
    job = carry.job_for(MOVIE, FIRST, SHORE, edited, ((FIRST, SHORE),))
    data, receipt = carry.batch("grounded-leads", MOVIE, job, True)
    assert receipt["advances"] <= 8_000 and data.pop("baseline") == samples
    observations = {name: [carry.pose(f, ram[f]) for f in (LAST_HELD, CAP, BRIDGE, SHORE)] for name, ram in data.items()}
    qualifying = [name for name, tape in data.items()
                  if carry.live(tape[SHORE]) and tape[SHORE][0x57] == 40 and
                  carry.x16(tape[SHORE]) > carry.x16(samples[SHORE])]
    receipt.pop("candidates")
    return dict(receipt=receipt, observations=observations, qualifying=qualifying)


def run():
    samples, checks = control()
    chosen, search = screen(samples)
    return dict(control=checks, search=search, native=replay(chosen, samples))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
