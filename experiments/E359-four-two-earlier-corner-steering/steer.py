#!/usr/bin/env python3
"""Compare the six grounded updates preceding the first 4-2 corner jump."""

from dataclasses import replace
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E317-four-two-variable-corner-jump"))
import jump


phases, corner = jump.phases, jump.corner
PHASE_END = phases.OMISSIONS[-1][0]
START, PREPARED, LAUNCH, CONTACT = 6766, 6772, 6773, 6789
HOLD = 11
KNOWN_CONTACT, TARGET = 7579, 7580
MAX_CAMERA, MAX_ADVANCES = 362, 21_000_000


def floor_roots(archive, measured_roots):
    root, camera = corner.state(archive[START])
    assert (root.x16, root.state, root.speed, root.cache, root.force, root.timer, camera) == (
        6769, 0, 40, 40, 76, 0, 311,
    )
    assert (archive[START][0xCE], archive[START][0x9F], archive[START][0x785]) == (176, 0, 0)
    assert archive[START - 1][0x1D] != 0
    initial, initial_camera = corner.state(archive[PHASE_END])
    checks, roots = 0, {}
    for force, (count, final, _, _) in sorted(measured_roots.items()):
        bias = 28 * count
        pose = replace(initial, force=(initial.force + bias) % 256), initial_camera
        for frame in range(PHASE_END + 1, corner.ROOT_FRAME + 1):
            before, before_camera = pose
            ram = archive[frame]
            pad = ram[0x6FC]
            assert pad & 127 == 65
            if before.state == 0 and pad & ~archive[frame - 1][0x0D] & 128:
                before = replace(before, state=1)
            after, after_camera = corner.move((before, before_camera), pad, 0)
            stock, stock_camera = corner.state(ram)
            expected = replace(stock, force=(stock.force + bias) % 256)
            assert replace(after, state=stock.state) == expected and after_camera == stock_camera, frame
            pose = expected, stock_camera
            checks += 1
            if frame == START:
                assert pose not in roots
                roots[pose] = (force, ())
        assert pose == final
    assert len(roots) == 64
    return roots, checks


def prepare(roots, archive, allowed_launches):
    states, layers = roots, []
    for frame in range(START + 1, PREPARED + 1):
        tiles = corner.terrain(archive[frame - 1])
        upcoming = {}
        for before, (force, prep) in states.items():
            for mask in corner.GROUND_MASKS:
                after = corner.move(before, mask, 0)
                pose, camera = after
                x = pose.x16 // 16
                assert pose.state == 0 and pose.collision == 255 and pose.speed > 0
                assert corner.probes(tiles, pose.x16, 176, 0) == "foot"
                # The stale coin can be collected but does not impede movement.
                assert all(tiles[(x + offset) & ~15, 192] in (0, 0xC2) for offset in (2, 13))
                remaining = PREPARED - frame
                if camera > MAX_CAMERA or not any(p in allowed_launches for p in range(
                        pose.x16, pose.x16 + 40 * remaining + 1)):
                    continue
                if not remaining and min(pose.speed, pose.cache) < 25:
                    continue
                upcoming.setdefault(after, (force, (*prep, mask)))
        layers.append(dict(frame=frame, updates=len(corner.GROUND_MASKS) * len(states), states=len(upcoming)))
        if len(upcoming) > jump.LAYER_LIMIT or sum(layer["updates"] for layer in layers) > MAX_ADVANCES:
            return {}, layers, frame
        states = upcoming
    return states, layers, None


def compare():
    archive, phase3, tiles, vertical, controls = phases.archived_controls()
    measured, receipt = phases.observed_roots(archive, phases.root_config(archive))
    assert not receipt["rejected"]
    ground_control = phases.check_ground_recurrence(phase3, tiles)
    roots, verified_phase_steps = floor_roots(archive, measured)
    terrain = jump.checked_terrain(archive, tiles)
    arc = {f: pose for f, pose in jump.vertical_path(LAUNCH, HOLD).items() if f <= CONTACT}
    assert all((v[0], v[1] % 256) == vertical[f] for f, v in arc.items())
    jump.MIN_CONTACT = KNOWN_CONTACT
    corner.MAX_CAMERA = MAX_CAMERA
    jump.ADVANCE_LIMIT = MAX_ADVANCES
    x = corner.state(archive[START])[0].x16
    generous_launches = set(range(x, x + 40 * (PREPARED - START) + 1))
    relaxed, allowed = jump.relaxed(generous_launches, arc, terrain, tiles)
    launch_positions = {after - speed for after in allowed[LAUNCH] for speed in range(41)}
    launches, ground_layers, ground_stop = prepare(roots, archive, launch_positions)
    limits = dict(advances=sum(layer["updates"] for layer in ground_layers), peak_layer=0)
    report = dict(controls=controls, ground_control=ground_control, force_trace=receipt["trace_sha256"],
                  verified_floor_phases=len(roots), verified_phase_steps=verified_phase_steps,
                  ground_layers=ground_layers, ground_stop=ground_stop, prepared_states=len(launches),
                  relaxed_contact_x=relaxed[CONTACT] / 16)
    if ground_stop:
        return report | limits
    layers, contacts, best, passing, stop = jump.exact(launches, LAUNCH, HOLD, arc, terrain, tiles, limits, allowed)
    qualifying = [candidate for candidate in passing.values() if candidate["frame"] == CONTACT
                  and round(candidate["x"] * 16) >= TARGET]
    ranked = sorted(qualifying, key=lambda r: (r["camera"], -r["x"],
                    not 200 <= r["force"] <= 247, -r["force"], -r["speed"]))
    by_camera = {camera: sum(r["camera"] == camera for r in qualifying)
                 for camera in sorted({r["camera"] for r in qualifying})}
    return report | limits | dict(air_layers=layers, contacts_at_least_known=contacts,
                                  best={frame: entry[1] for frame, entry in best.items()}, stop=stop,
                                  qualifying_by_camera=by_camera, selected=ranked[:6])


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
