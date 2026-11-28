#!/usr/bin/env python3
"""Complete the archived stock Y176 arm using equivalent grounded states."""

import argparse
from dataclasses import replace

from remaining import OUT, earlier, physics, starts, write_json


STEP = physics.step
VIABLE = earlier.viable
EMPTY_VERTICAL = dict(y_speed=0, y_force=0, y_fraction=0, gravity=0, fall_force=0, origin_y=176)


def on_floor(pose):
    return pose.movement.state == 0 and pose.y == 176


def canonical(pose):
    if not on_floor(pose):
        return pose
    assert 3080 * 16 <= pose.movement.x16 <= 3220 * 16
    assert pose.y_speed == 0 and pose.y_force == 0
    if (pose.y_fraction, pose.gravity, pose.fall_force, pose.origin_y) == (0, 0, 0, 176):
        return pose
    return replace(pose, **EMPTY_VERTICAL)


def update(pose, pad):
    after, engine = STEP(pose, pad)
    return canonical(after), engine


def viable(pose, remaining):
    if not on_floor(pose):
        return VIABLE(pose, remaining)
    # A start at Y176 needs two rising samples, even granting the fast jump.
    if remaining < 2 + pose.previous_a:
        return False
    speed = pose.movement.speed
    travel = sum(max(16, min(40, speed + 2 * step)) for step in range(1, remaining + 1))
    return pose.movement.x16 + travel >= 3158 * 16


def prepare():
    physics.motion = earlier.motion
    verified = earlier.validate_model()
    assert all(physics.tile(x, 208) == 0x54 for x in range(3080, 3233))
    assert all(physics.tile(x, 200) in (0, 0x61) for x in range(3080, 3234))
    originals = {pose: witness for pose, witness in starts("stock").items() if pose.y == 176}
    distinct = {}
    transitions = 0
    for pose, witness in originals.items():
        seed = canonical(pose)
        assert on_floor(seed)
        distinct.setdefault(seed, witness)
        for pad in physics.choices(True):
            assert update(pose, pad) == update(seed, pad), (witness, pad)
            transitions += 1
    assert len(originals) == 24 and len(distinct) == 17
    return distinct, dict(verified_older_updates=verified, original_roots=list(originals.values()),
                          verified_grounded_transitions=transitions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "model"))
    mode = parser.parse_args().mode
    distinct, checked = prepare()
    if mode == "check":
        print(dict(original_roots=len(checked["original_roots"]), equivalent_roots=len(distinct),
                   verified_transitions=checked["verified_grounded_transitions"], emulation=False))
        return
    physics.step = update
    earlier.viable = viable
    earlier.MAX_UPDATES = 36_000_000
    result = earlier.scan(distinct, vertical_bound=True)
    write_json(OUT / "ground-stock.json", {**checked, "arm": result})
    print(dict(complete=result["complete"], final_layer=result["layers"][-1],
               contact_classes=len(result["results"])), flush=True)


if __name__ == "__main__":
    main()
