#!/usr/bin/env python3
"""Check the exact stock NES 4-2 earliest clean right-pipe support."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E538"
PARENT = EXP / "E131-four-two-interleaved-roof-turn/candidates/earlier-clean-drop.fm2"
PINNED = ROOT / "local/experiments/E131/fceux-early-001"
BRANCH, RELEASE, LAND = 7617, 7629, 7657
COMPARE = 15105
NEW_COHORTS = {7628: (7656, 15224), 7630: (7658, 15061)}
E197 = EXP / "E197-four-two-preactivation-roof-hop/candidates/prelock-pipe-support.fm2"
spec = importlib.util.spec_from_file_location(
    "roof_early", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
earlier.OUT = OUT
carry, roof, corner, turn = earlier.carry, earlier.roof, earlier.corner, earlier.turn


def check_controls(play):
    native, archive_hash = carry.pin_samples(PARENT, PINNED)
    pinned, new_hash = earlier.original_start(PARENT, "e131-control", BRANCH, LAND, play)
    assert all(pinned[f] == native[f] for f in range(7620, LAND+1))
    original = carry.fm2.read_movie(PARENT)[3]
    assert original[:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    assert all(carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
               and ram[0x750:0x752] == bytes((47, 0)) and ram[0x70a] == 144 for ram in pinned.values())
    assert (carry.x16(pinned[RELEASE]), pinned[RELEASE][0xce], pinned[RELEASE][0x1d],
            pinned[RELEASE][0x57]) == (15312, 32, 2, 16)
    assert (carry.x16(pinned[LAND]), pinned[LAND][0xce], pinned[LAND][0x1d],
            pinned[LAND][0x57]) == (COMPARE, 128, 0, 232)
    tile = roof.terrain(pinned[BRANCH])
    assert all(roof.terrain(ram) == tile for ram in pinned.values())
    past = carry.load(earlier.HERE / "evidence.json")["control"]["earliest_control"]
    assert pinned[BRANCH][0x416] == 248
    assert (carry.x16(pinned[BRANCH]), pinned[BRANCH][0x57], pinned[BRANCH][0x705]) != (
        round(16*past["x"]), past["speed"], past["force"])
    for frame in range(BRANCH+1, LAND+1):
        before, after = pinned[frame-1], pinned[frame]
        if frame <= RELEASE:
            turn.check_ground(before, after)
        else:
            assert corner.step(corner.pose(before), after[0x6fc] & 3, tile, 144) == corner.pose(after)
    pinned[7658] = native[7658]
    return pinned, tile, dict(movie_sha256=carry.digest(PARENT), original_archive=archive_hash,
               new_fceux_trace=new_hash, matching_ram_samples=LAND-7620+1,
               matched_movement_updates=LAND-BRANCH, initial=carry.pose(BRANCH, pinned[BRANCH]),
               release=carry.pose(RELEASE, pinned[RELEASE]), support=carry.pose(LAND, pinned[LAND]))


def fixed_release(controls, tile):
    fixed = {corner.pose(controls[RELEASE]): b""}
    checks, width = 0, 1
    for frame in range(RELEASE+1, LAND+1):
        fixed, moves = earlier.falling(fixed, frame, LAND, COMPARE, controls, tile)
        checks += moves
        width = max(width, len(fixed))
        assert corner.pose(controls[frame]) in fixed, frame
    assert checks <= 300_000
    report = dict(advances=checks, peak=width, first_supports=len(fixed),
                  positions=sorted({s[0]/16 for s in fixed}),
                  force_phases=sorted({s[1][1] for s in fixed}))
    return report, fixed


def pin(controls, tile, earliest, pads, play, release=RELEASE, landing=LAND):
    _, lines, indices, original = carry.fm2.read_movie(PARENT)
    pads = {f: pad if f <= release else controls[f][0x6fc] & ~3 | pad
            for f, pad in enumerate(pads, earliest+1)}
    assert list(pads)[-1] == landing
    edits = [dict(frame=f, length=1, buttons=earlier.mask(pad)) for f, pad in pads.items()]
    label = f"west-support-{release}-from-{earliest}"
    movie = OUT / f"{label}.fm2"
    generated = carry.fm2.edited_movie(lines, indices, dict(edits=edits))
    if play and not movie.exists():
        movie.write_bytes(generated)
    assert movie.read_bytes() == generated
    replay = carry.fm2.read_movie(movie)[3]
    assert replay[:earliest] == original[:earliest] and replay[landing:] == original[landing:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, replay, strict=True))
    pinned, digest = earlier.original_start(movie, label, earliest, landing, play)
    assert pinned[earliest] == controls[earliest]
    for frame in range(earliest+1, landing+1):
        before, now = pinned[frame-1], pinned[frame]
        assert carry.live(now) and carry.camera(now) == 770 and now[0x6d6] == 6
        if frame <= release:
            turn.check_ground(before, now)
        else:
            assert corner.step(corner.pose(before), now[0x6fc] & 3, tile, 144) == corner.pose(now)
    saved = HERE / "candidates" / f"{label}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    return dict(movie=saved.name, movie_sha256=carry.digest(movie), trace_sha256=digest,
                support=carry.pose(landing, pinned[landing]), release=carry.pose(release, pinned[release]),
                matched_updates=landing-earliest)


def adjacent(controls, tile, play):
    ref, sha = carry.pin_samples(E197, ROOT / "local/experiments/E197/fceux-prelock-pipe-support-001")
    assert (carry.x16(ref[7656]), ref[7656][0xce], ref[7656][0x1d], ref[7656][0x57]) == (
        15224, 128, 0, 242)
    x, motion, state, *vertical, sides = corner.pose(controls[BRANCH])
    assert state == 0 and sides == 255
    speeds = earlier.speed_grant()
    results = {}
    for release, (landing, maximum) in NEW_COHORTS.items():
        gates = earlier.reverse_ground(x, release, landing, maximum, speeds)
        grant = bool((gates[BRANCH].get(motion[0], 0) >> x) & 1)
        active = {(x, motion): b""} if grant else {}
        checks, widths, capped = 0, {}, None
        for f in range(BRANCH+1, landing+1):
            if f <= release:
                active, attempted = earlier.grounded(active, f, release, gates[f], controls, speeds, vertical)
            else:
                active, attempted = earlier.falling(active, f, landing, maximum, controls, tile)
            checks += attempted
            widths[f] = len(active)
            if checks > earlier.MOVE_LIMIT or len(active) > earlier.WIDTH_LIMIT:
                capped = f
                break
            if not active:
                break
        best = min(active, key=lambda state: (state[0], state[1][1]), default=None) if capped is None else None
        witness = None
        if best is not None and (release == 7628 or best[0] < maximum):
            witness = pin(controls, tile, BRANCH, active[best], play, release, landing)
            assert round(witness["support"]["x"]*16) == best[0] and witness["support"]["speed"] == -24
        west_x = best[0]/16 if best else None
        projection = west_x - cap_displacement(-24, 7710-landing) if best else None
        results[release] = dict(support_frame=landing, comparison_x=maximum/16, admitted_root=grant,
                                advances=checks, widths=widths, capped=capped,
                                terminal=len(active) if capped is None else None,
                                westmost_support=west_x, relaxed_x_on_7710=projection,
                                pinned=witness)
    return dict(e197_trace_sha256=sha, e197_relaxed_x_on_7710=951.5-cap_displacement(-14, 54),
                releases=results)


def cap_displacement(raw, updates):
    return sum(min(40, -raw+2*age) for age in range(1, updates+1))/16


def run(play):
    controls, tiles, proof = check_controls(play)
    fixed, fixed_paths = fixed_release(controls, tiles)
    fixed_best, fixed_history = min(fixed_paths.items(), key=lambda item: (item[0][0], item[0][1][1]))
    fixed_pin = pin(controls, tiles, RELEASE, fixed_history, play) if fixed_best[0] < COMPARE else None

    wider, phases = earlier.compare(RELEASE, controls, tiles)
    assert wider["truncated"] is not None or wider["terminal"] >= len(fixed_paths)
    banked = wider["best"] is not None and wider["best"]["x"] < fixed_best[0]/16
    wide_pin = None
    if banked:
        path = phases[wider["best"]["motion"][1]][1]
        wide_pin = pin(controls, tiles, BRANCH, path, play)
        assert round(wide_pin["support"]["x"]*16) == round(wider["best"]["x"]*16)
    return dict(control=proof, exact_release=fixed | dict(pinned=fixed_pin),
                earlier_preparation=wider | dict(pinned=wide_pin), adjacent=adjacent(controls, tiles, play))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
