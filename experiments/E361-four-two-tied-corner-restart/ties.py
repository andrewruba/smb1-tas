#!/usr/bin/env python3
"""Compare exact 4-2 corner ties and follow their recorded floor inputs."""

from dataclasses import asdict, replace
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E359 = ROOT / "experiments/E359-four-two-earlier-corner-steering"
sys.path.insert(0, str(E359))
import steer

def load_restart():
    # The archived models use different modules named scout and model.
    search_path = sys.path[:]
    saved = {name: sys.modules.pop(name, None) for name in ("scout", "model")}
    try:
        sys.path.insert(0, str(ROOT / "experiments/E333-four-two-coupled-low-force-restart"))
        import restart
        return restart
    finally:
        sys.path[:] = search_path
        for name, module in saved.items():
            sys.modules.pop(name, None)
            if module is not None:
                sys.modules[name] = module


restart = load_restart()
jump, corner, phases = steer.jump, steer.corner, steer.phases
TIE = steer.KNOWN_CONTACT
FLOOR = 6796
SEEDS = ("remake", "early")


def capture(launches, arc, terrain, tiles, allowed, advances):
    states = {state: (force, prep, b"") for state, (force, prep) in launches.items()}
    layers = []
    for frame, vertical in arc.items():
        advances += 4 * len(states)
        if advances > steer.MAX_ADVANCES:
            return {}, layers, advances, (frame, "updates")
        following, ties = {}, {}
        frame_tiles = terrain.get(frame, tiles)
        pad = 64 | (128 if frame < steer.LAUNCH + steer.HOLD else 0)
        for (pose, camera), (force, prep, air) in states.items():
            if frame == steer.LAUNCH:
                pose = replace(pose, state=1)
            for direction in range(4):
                after, new_camera = corner.move((pose, camera), pad | direction, 0)
                if after.speed <= 0 or new_camera > steer.MAX_CAMERA or after.x16 not in allowed[frame]:
                    continue
                hit = jump.contact_class(frame_tiles, after.x16, vertical)
                if hit in ("clear", "left"):
                    changed = replace(after, collision=253 if hit == "left" else 255)
                    following.setdefault((changed, new_camera), (force, prep, air + bytes((direction,))))
                elif hit == "deep" and frame == steer.CONTACT and after.x16 == TIE and new_camera == 361:
                    ties.setdefault(after, (force, prep, air + bytes((direction,))))
        layers.append(dict(frame=frame, live=len(following), ties=len(ties)))
        if len(following) + len(ties) > jump.LAYER_LIMIT:
            return {}, layers, advances, (frame, "states")
        states = following
    return ties, layers, advances, None


def fixed_preparations(roots, terrain):
    active = {state: (force, ()) for force, (_, state, _, _) in roots.items()}
    advances = 0
    for frame in range(corner.ROOT_FRAME + 1, steer.PREPARED + 1):
        following = {}
        for before, (force, prep) in active.items():
            for mask in corner.GROUND_MASKS:
                after = corner.move(before, mask, 0)
                advances += 1
                pose, _ = after
                assert pose.state == 0 and pose.collision == 255
                assert corner.probes(terrain[frame], pose.x16, 176, 0) == "foot"
                following.setdefault(after, (force, (*prep, mask)))
        active = following
    return {state: path for state, path in active.items() if min(state[0].speed, state[0].cache) >= 25}, advances


def corrected(contact, vertical):
    y, speed, force, fraction, gravity, fall, state = vertical
    assert contact.moving == 1 and contact.speed > 0 and state == 1
    motion = (0, contact.force, contact.cache, contact.facing, contact.moving, bool(contact.running), contact.timer)
    return restart.Pose(contact.x16 - 16, y, motion, state, speed, force, fraction, gravity, fall,
                        False, 2, 361, 16)


def floor_controls(contact_vertical):
    controls = {}
    for label in SEEDS:
        _, (rows, receipt) = restart.seed(label)
        baseline = restart.terrain(rows[steer.CONTACT])
        controls[label] = baseline, rows, receipt
        previous = restart.observed(rows[steer.CONTACT])
        pose, camera = corner.state(rows[steer.CONTACT])
        assert (camera, pose.speed) == (361, 0)
        assert corrected(replace(pose, x16=pose.x16 + 16, speed=pose.cache), contact_vertical) == previous
        for frame in range(steer.CONTACT + 1, FLOOR + 1):
            current = rows[frame]
            assert restart.terrain(current) == baseline
            previous = restart.move(baseline, previous, current[0x6FC])
            assert previous == restart.observed(current), (label, frame, previous, restart.observed(current))
    return controls


def follow(start, tiles, pads):
    states = [start]
    for pad in pads:
        states.append(restart.move(tiles, states[-1], pad))
    return states


def recipe(contact, path):
    phase, prep, air = path
    return dict(frame=steer.CONTACT, launch=steer.LAUNCH, held=steer.HOLD, x=contact.x16 / 16,
                camera=361, y=118, speed=contact.speed, cache=contact.cache, force=contact.force,
                starting_force=phase, prep=list(prep), air=list(air), prior=asdict(contact))


def rank(new, original, arc):
    start_v = arc[steer.CONTACT]
    old_states = {corrected(contact, start_v) for contact in original}
    controls = floor_controls(start_v)
    comparison = {
        label: (
            tiles, [rows[f][0x6FC] for f in range(steer.CONTACT + 1, FLOOR + 1)], receipt,
        )
        for label, (tiles, rows, receipt) in controls.items()
    }
    old_supports = {label: {follow(state, tiles, pads)[-1] for state in old_states}
                    for label, (tiles, pads, _) in comparison.items()}
    difference, leaders = [], {}
    for contact, path in new.items():
        start = corrected(contact, start_v)
        if start in old_states:
            continue
        desc = recipe(contact, path)
        restarts = {}
        for label, (tiles, pads, _) in comparison.items():
            trajectory = follow(start, tiles, pads)
            floor = trajectory[-1]
            different = floor not in old_supports[label]
            # Grant two raw speed units or a one-pixel eastward correction per update.
            allowance = sum(max(16, min(40, max(0, floor.motion[0]) + 2 * offset))
                            for offset in range(1, phases.CHECKPOINT - FLOOR + 1))
            available = floor.x + allowance >= 9026
            raises = sum(after.x - before.x >= 15 and after.timer == 16
                         for before, after in zip(trajectory, trajectory[1:]))
            restarts[label] = dict(floor=floor._asdict(), east_corrections=raises, novel=different,
                                   pace_bound=(floor.x + allowance) / 16)
            if different and available and floor.y == 128 and floor.state == 0:
                key = (label, floor)
                priority = (-raises, not floor.motion[1] <= 47, -floor.x, floor.camera, -floor.motion[2], floor.motion[1])
                if key not in leaders or priority < leaders[key][0]:
                    leaders[key] = priority, desc
        difference.append(desc | dict(corrected=start._asdict(), restarts=restarts))
    order = sorted(leaders.values(), key=lambda entry: entry[0])
    picks = []
    for _, candidate in order:
        if candidate not in picks:
            picks.append(candidate)
        if len(picks) == 6:
            break
    return dict(old_corrected=len(old_states), new_corrected=len({corrected(contact, start_v) for contact in new}),
                old_floor_states={label: len(states) for label, states in old_supports.items()},
                control_traces={label: details[2] for label, details in comparison.items()},
                surviving_differences=difference, selected=picks)


def compare():
    archive, phase3, tiles, vertical, controls = phases.archived_controls()
    roots, receipt = phases.observed_roots(archive, phases.root_config(archive))
    assert len(roots) == 64 and not receipt["rejected"]
    checked = phases.check_ground_recurrence(phase3, tiles)
    floor, checked_phases = steer.floor_roots(archive, roots)
    terrain = jump.checked_terrain(archive, tiles)
    arc = {frame: v for frame, v in jump.vertical_path(steer.LAUNCH, steer.HOLD).items() if frame <= steer.CONTACT}
    assert all((v[0], v[1] % 256) == vertical[frame] for frame, v in arc.items())
    jump.MIN_CONTACT = TIE
    left = corner.state(archive[steer.START])[0].x16
    reachable = range(left, left + 40 * (steer.PREPARED - steer.START) + 1)
    _, allowed = jump.relaxed(reachable, arc, terrain, tiles)
    launch_positions = {x - raw for x in allowed[steer.LAUNCH] for raw in range(41)}
    launch, ground_layers, ground_stop = steer.prepare(floor, archive, launch_positions)
    ground_advances = sum(layer["updates"] for layer in ground_layers)
    assert not ground_stop
    new, new_layers, advances, stop = capture(launch, arc, terrain, tiles, allowed, ground_advances)
    if stop:
        return dict(completed=False, advances=advances, stop=stop, arm="E359")
    e359 = corner.load(E359 / "evidence.json")
    assert len(new) == e359["contacts_at_least_known"] == 22 and advances == e359["advances"]
    assert [layer["live"] for layer in new_layers] == [layer["live"] for layer in e359["air_layers"]]
    old_launches, fixed_ground_advances = fixed_preparations(roots, terrain)
    old, old_layers, total, stop = capture(old_launches, arc, terrain, tiles, allowed, advances + fixed_ground_advances)
    if stop:
        return dict(completed=False, advances=total, stop=stop, arm="E314")
    original = corner.load(phases.HERE / "evidence.json")["search"]["screen"]["wider_position_ties"]
    assert len(old) == original["states"] == 14 and sorted({pose.force for pose in old}) == original["forces"]
    assert set(old) <= set(new)
    return dict(completed=True, controls=controls, checked_ground=checked, coast_steps=checked_phases,
                phase_trace=receipt["trace_sha256"], advances=total, earlier_advances=advances,
                fixed_ground_advances=fixed_ground_advances,
                earlier_layers=new_layers, fixed_layers=old_layers,
                earlier_ties=[recipe(pose, path) for pose, path in new.items()],
                fixed_ties=[recipe(pose, path) for pose, path in old.items()], **rank(new, old, arc))


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
