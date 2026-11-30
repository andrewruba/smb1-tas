#!/usr/bin/env python3
"""Measure controller-backed force phases at the stock NES 4-2 roof turn."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E587"
E400 = EXP / "E400-four-two-west-pipe-lip-jump"
E408 = EXP / "E408-four-two-earliest-left-248-roof"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
E579 = EXP / "E579-four-two-earlier-west-offset-turn"
SOURCE = E400 / "candidates/west-lip-248-roof.fm2"
PARENT = E408 / "candidates/earliest-left-248.fm2"
CONTROL = OUT / "right-run-transfer.fm2"
EDIT, LAND, FIRST, END = 7484, 7546, 7615, 7660
RIGHT_B = "R.....B."
DATES = {7631: (7659, 15004), 7632: (7660, 14969)}

spec = spec_from_file_location("e579_turn", E579 / "west_turn.py")
turn = module_from_spec(spec)
spec.loader.exec_module(turn)
carry, earlier, corner, roof, stairs = turn.carry, turn.earlier, turn.corner, turn.roof, turn.stairs
turn.HERE, turn.OUT, turn.DATES, earlier.OUT = HERE, OUT, DATES, OUT


def materialize(source, dest, masks, play):
    _, body, indices, before = carry.fm2.read_movie(source)
    changes = [dict(frame=f, length=1, buttons=pad) for f, pad in sorted(masks.items())]
    expected = carry.fm2.edited_movie(body, indices, dict(edits=changes))
    if play and not dest.exists():
        dest.write_bytes(expected)
    assert dest.read_bytes() == expected
    after = carry.fm2.read_movie(dest)[3]
    assert after[:min(masks)-1] == before[:min(masks)-1] and after[max(masks):] == before[max(masks):]
    assert all(a[::2] == b[::2] for a, b in zip(before, after, strict=True))


def controls(play):
    terrain_sha = stairs.setup_terrain()
    evidence = carry.load(E408 / "evidence.json")
    locked, before_sha = carry.pin_samples(PARENT, LOCAL / "E408/fceux-arrival-001")
    recorded = evidence["observation"]
    assert (carry.digest(PARENT), before_sha) == (recorded["movie_sha256"], recorded["trace_sha256"])
    assert carry.digest(SOURCE) == recorded["source_sha256"]
    assert set(map(int, evidence["paths"])) == set(range(0, 256, 4))
    donor = E564 / "candidates/early-low-pipe.fm2"
    retained, donor_sha = carry.pin_samples(donor, LOCAL / "E564/fceux-early-low-pipe-offscreen")
    old = E579 / "candidates/earlier-offset-support.fm2"
    west, west_sha = carry.pin_samples(old, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    assert carry.x16(west[7660]) == DATES[7632][1]
    donor_pads = stairs.movie_pads(donor)
    changes = {f: RIGHT_B if f <= FIRST else donor_pads[f-1].replace(" ", ".")
               for f in range(LAND + 1, END + 1)}
    materialize(PARENT, CONTROL, changes, play)
    pinned, sha = earlier.original_start(CONTROL, "right-run-transfer", 7160, END, play)
    assert all(locked[f] == pinned[f] for f in locked)
    assert pinned[7161][0x0e] == 3 and pinned[7161][0x6ff] == 0
    assert all(pinned[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    assert carry.live(pinned[7236]) and carry.x16(pinned[7236]) == 24*16
    for f in range(LAND + 1, FIRST + 1):
        before, after = pinned[f-1], pinned[f]
        assert carry.x16(after) - carry.x16(before) == 40 and after[0x57] == 40
        assert roof.advance(roof.ram_state(before), roof.input_class(65, True, True)) == roof.ram_state(after)
    assert carry.camera(pinned[FIRST]) == 770 and pinned[FIRST][0x6d6] == 6
    assert carry.x16(pinned[FIRST]) == carry.x16(retained[FIRST]) == 14873
    assert (carry.x16(retained[7659]), retained[7659][0x1d], retained[7659][0xce], retained[7659][0x57]) == (15004, 0, 128, 232)
    assert (carry.x16(pinned[7660]), pinned[7660][0x1d], pinned[7660][0xce]) == (15116, 0, 128)
    tiles = roof.terrain(pinned[FIRST])
    for f in range(FIRST + 1, END + 1):
        assert roof.terrain(pinned[f]) == tiles
        assert stairs.wall.step(stairs.pose(pinned[f-1]), pinned[f][0x6fc]) == stairs.pose(pinned[f])
    return pinned, tiles, evidence["paths"], retained, dict(terrain_sha256=terrain_sha, parent_trace_sha256=before_sha,
                   e564_trace_sha256=donor_sha, e579_trace_sha256=west_sha, transfer_trace_sha256=sha,
                   transfer_movie_sha256=carry.digest(CONTROL), transfer=carry.pose(FIRST, pinned[FIRST]),
                   transfer_support=carry.pose(7660, pinned[7660]))


def cap_phases(pinned, paths, play):
    source = stairs.movie_pads(SOURCE)
    plans = []
    turn_pad = ".L....B."
    for force, frames in sorted(paths.items(), key=lambda item: int(item[0])):
        coast = set(frames)
        pads = []
        for f in range(EDIT + 1, FIRST + 1):
            choice = source[f-1].replace(" ", ".")
            if f in coast:
                assert choice[0] == "R"
                choice = "." + choice[1:]
            if f == 7521:
                choice = turn_pad
            if f > LAND:
                choice = RIGHT_B
            pads.append(choice)
        plans.append((f"roof-{force}", tuple(pads)))
    carry.OUT = OUT
    job = carry.job_for(CONTROL, EDIT, FIRST, plans, ((LAND, LAND), (FIRST-1, FIRST)))
    assert len(job["trials"]) == 64 and job["limits"]["max_emulated_frames"] <= 17_000
    rows, receipt = carry.batch("position-matched-forces", CONTROL, job, play)
    assert all(pinned[f] == ram for f, ram in rows.pop("baseline").items())
    expected = stairs.pose(pinned[FIRST])
    roots, proof = {}, {}
    for label, obs in rows.items():
        assert obs[LAND][0x705] == int(label.removeprefix("roof-"))
        assert obs[LAND][0x416] == pinned[LAND][0x416] == 136
        f = obs[FIRST][0x705]
        pose = stairs.pose(obs[FIRST])
        horizontal = pose.motion
        assert pose._replace(motion=(horizontal[0], expected.motion[1], *horizontal[2:])) == expected
        assert (carry.camera(obs[FIRST]), obs[FIRST][0x6d6]) == (770, 6)
        assert stairs.wall.step(stairs.pose(obs[FIRST-1]), 65) == pose
        assert f not in roots
        movie = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        base, actual = (carry.fm2.read_movie(path)[3] for path in (CONTROL, movie))
        assert base[:EDIT] == actual[:EDIT] and base[FIRST:] == actual[FIRST:]
        assert all(a[::2] == b[::2] for a, b in zip(base, actual, strict=True))
        roots[f] = movie, obs[FIRST]
        proof[f] = dict(landing_force=obs[LAND][0x705], movie_sha256=carry.digest(movie))
    assert sorted(roots) == list(range(0, 256, 4))
    return roots, dict(advances=receipt["advances"], trace_sha256=receipt["trace_sha256"], phases=proof)


def measured_force_control(roots, rows, donor, tiles):
    force = donor[FIRST][0x705]
    pose = corner.pose(roots[force][1])
    expected = {}
    for f in range(FIRST+1, 7660):
        pad = rows[f][0x6fc]
        if f <= 7631:
            motion = roof.advance(pose[1], roof.input_class(pad, True, True))
            x = pose[0] + motion[0]
            pose = (x, motion, 2 if x >= earlier.EDGE else 0, *pose[3:])
        else:
            pose = corner.step(pose, pad & 3, tiles, 144)
        actual = corner.pose(donor[f])
        assert (pose[0], pose[1], pose[2], pose[-1]) == (actual[0], actual[1], actual[2], actual[-1])
        expected[f] = pose
    assert (expected[7659][0], expected[7659][3]) == (15004, 128)
    return expected


def grounded(roots, rows, release, support, target, expected):
    x, _, _, *vertical, _ = corner.pose(rows[FIRST])
    anchor = x - 40*(release-FIRST)
    speeds = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, release, support, target, speeds)
    layer = {corner.pose(obs)[1]: 1 << (x-anchor) for _, obs in roots.values()}
    history, widths = {FIRST: layer}, {}
    work, shifts = 0, 0
    for f in range(FIRST+1, release+1):
        choices = turn.previous.ground_input_classes(rows, f)
        masks = {speed: bits >> anchor for speed, bits in reverse[f].items()}
        following = {}
        for motion, locations in layer.items():
            work += locations.bit_count()*len(choices)
            for args in choices:
                step = roof.advance(motion, args)
                raw = step[0]
                assert raw in speeds[motion[0]]
                moved = locations << raw if raw >= 0 else locations >> -raw
                kept = moved & masks.get(raw, 0)
                shifts += 1
                if kept:
                    following[step] = following.get(step, 0) | kept
        widths[f] = sum(bits.bit_count() for bits in following.values())
        if expected:
            current_x, current_motion = expected[f][:2]
            assert following[current_motion] >> (current_x-anchor) & 1
        if work > 350_000_000 or widths[f] > 3_000_000:
            return [], history, anchor, dict(ground_moves=work, ground_shifts=shifts, ground_widths=widths, cutoff=f)
        history[f] = layer = following
    starts = [(anchor + pos, motion, 2, *vertical, 255)
              for motion, bits in layer.items() for pos in turn.previous.bit_positions(bits)]
    return starts, history, anchor, dict(ground_moves=work, ground_shifts=shifts, ground_widths=widths,
                                        release_states=len(starts), cutoff=None)


def recover(layers, anchor, release, landing, rows):
    x, motion = landing[:2]
    reversed_pads, checks = [], 0
    for f in range(release, FIRST, -1):
        preceding = x - motion[0]
        choices = turn.previous.ground_input_classes(rows, f)
        candidates = []
        for before, bits in layers[f-1].items():
            if not bits >> (preceding-anchor) & 1:
                continue
            for args, pad in choices.items():
                checks += 1
                if roof.advance(before, args) == motion:
                    candidates.append((pad, before))
        assert checks <= 2_000_000
        pad, motion = min(candidates)
        x = preceding
        reversed_pads.append(pad)
    assert x == carry.x16(rows[FIRST])
    return motion[1], bytes(reversed(reversed_pads)), checks


def compare(roots, rows, tiles, release, expected):
    support, target = DATES[release]
    starts, ground, anchor, summary = grounded(roots, rows, release, support, target, expected)
    active = {state: i.to_bytes(3, "big") for i, state in enumerate(starts)}
    work, widths = 0, {}
    for f in range(release+1, support+1):
        if not active:
            break
        active, moves = earlier.falling(active, f, support, target, rows, tiles)
        work += moves
        widths[f] = len(active)
        if expected:
            assert expected[f] in active
        if work > 24_000_000 or len(active) > 550_000:
            summary["cutoff"] = f
            break
    completed = active if summary["cutoff"] is None else {}
    best = min((state[0] for state in completed), default=None)
    proof = summary | dict(air_moves=work, air_widths=widths, target=target/16, support_frame=support,
                           supports=len(completed) if summary["cutoff"] is None else None,
                           best_x=best/16 if best is not None else None,
                           forces_at_best=sorted({pose[1][1] for pose in completed if pose[0] == best}),
                           other_motion_at_best=sorted({(pose[1][0], *pose[1][2:]) for pose in completed if pose[0] == best}))
    if best is None or best >= target:
        return proof, None
    winner = min((pose for pose in completed if pose[0] == best), key=lambda pose: (pose[1][1], completed[pose]))
    path = completed[winner]
    force, prepare, checks = recover(ground, anchor, release, starts[int.from_bytes(path[:3], "big")], rows)
    return proof | dict(predecessor_checks=checks), (force, winner, prepare + path[3:])


def run(play):
    observed, tiles, paths, donor, proof = controls(play)
    roots, physical = cap_phases(observed, paths, play)
    expected = measured_force_control(roots, observed, donor, tiles)
    reports, candidates = {}, []
    for release in DATES:
        comparison, leader = compare(roots, observed, tiles, release, expected if release == 7631 else None)
        reports[release] = comparison
        if leader:
            candidates.append((turn.projection(leader[1][0], DATES[release][0]), release, leader))
    pinned = None
    if candidates:
        _, release, (force, state, pads) = min(candidates)
        movie, anchor = roots[force]
        replay_rows = observed | {FIRST: anchor}
        pinned = turn.verify(f"cap-force-{force}", movie, replay_rows, release, (state, pads), play)
    return dict(controls=proof, physical=physical, comparisons=reports, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().play), indent=2))
