#!/usr/bin/env python3
"""Bound a single ordinary jump from the final 8-3 lower-floor edge."""

from collections import defaultdict
import json

from drop import OUT, digest, load, rows
from recovery import SEEDS, START


PROFILES = {"slow": (-4, 32, 112), "walking": (-4, 30, 96), "fast": (-5, 40, 144)}
FIRST_FOOT = 3316 * 16
LEFT_SIDE = 3326 * 16


def flight(profile, hold):
    speed, rising, falling = PROFILES[profile]
    y, force, fraction = 192, 0, 0
    for age in range(1, 65):
        gravity = falling if age > hold or speed >= 0 else rising
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        yield y, speed, force, fraction, gravity
        if speed >= 0 and y >= 192:
            return
    raise AssertionError("jump did not descend to lower floor")


def signed(byte):
    return byte if byte < 128 else byte - 256


def verify(profile):
    directory = OUT / f"recovery-{profile}-001"
    report = load(directory / "run.json")
    local = directory / "trace.csv"
    assert report["status"] == "complete" and digest(local) == report["outputs_sha256"][local.name]
    groups = defaultdict(list)
    for row in rows(local):
        tag = row["episode_id"]
        if tag.startswith("a") and int(row["frame"]) > START:
            groups[tag].append(bytes.fromhex(row["ram_hex"]))
    assert len(groups) == 192 and profile in SEEDS
    comparisons = 0
    for tag, states in groups.items():
        hold = int(tag.split("-", 1)[0][1:])
        for guess, ram in zip(flight(profile, hold), states):
            assert ram[0x0E] == 8 and ram[0xB5] == 1
            if ram[0x1D] == 0:
                assert ram[0xCE] == 176
                break
            actual = ram[0xCE], signed(ram[0x9F]), ram[0x433], ram[0x416], ram[0x709]
            assert guess == actual, (profile, tag, guess, actual)
            comparisons += 1
        else:
            raise AssertionError((profile, tag, "missing ordinary landing"))
    return comparisons


def bound():
    profile_bounds = {}
    for profile in PROFILES:
        full = list(flight(profile, 44))
        assert next(age for age, state in enumerate(full, 1) if state[1] >= 0) < 44
        counts = []
        for hold in range(1, 45):
            arc = list(flight(profile, hold))
            assert min(state[0] for state in arc) < 176
            assert any(176 <= y <= 180 and speed >= 0 for y, speed, *_ in arc)
            assert 192 <= arc[-1][0] <= 196
            counts.append(sum(181 <= y <= 191 and speed >= 0 for y, speed, *_ in arc))
        last = FIRST_FOOT - 1 + max(counts) * 24 + 40
        profile_bounds[profile] = dict(max_mid_band_updates=max(counts), ceiling_ticks=last,
                                       ceiling_x=last / 16, margin_ticks=LEFT_SIDE - last)
    return profile_bounds


def main():
    checks = {name: verify(name) for name in SEEDS}
    print(json.dumps(dict(vertical_observations=checks, profiles=bound()), indent=2))


if __name__ == "__main__":
    main()
