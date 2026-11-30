#!/usr/bin/env python3
"""Compare early stock NES 4-2 support from a measured zero-fraction fall."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E553"
E162 = EXP / "E162-four-two-roof-landing-phase"
MOVIE = E162 / "candidates/zero-fraction-roof.fm2"
CLEAR = E162 / "candidates/clear-drop.fm2"
START, END = 7617, 7659
DATES = {7627: (7656, 15224), 7628: (7657, 15105), 7630: (7659, 15004)}
SOURCES = {
    "e197": (7656, 951.5, -14, EXP / "E197-four-two-preactivation-roof-hop/candidates/prelock-pipe-support.fm2",
             LOCAL / "E197/fceux-prelock-pipe-support-001"),
    "e538": (7656, 948.6875, -24,
             EXP / "E538-four-two-earlier-clean-drop-positions/candidates/west-support-7628-from-7617.fm2",
             LOCAL / "E538/fceux-west-support-7628-from-7617-minimal"),
    "e131": (7657, 944.0625, -24, EXP / "E131-four-two-interleaved-roof-turn/candidates/earlier-clean-drop.fm2",
             LOCAL / "E131/fceux-early-001"),
    "e122": (7659, 937.75, -24, EXP / "E518-four-two-early-high-pipe-chain/candidates/third-high-pipe-repaired-suffix.fm2",
             LOCAL / "E518/fceux-repaired-minimal"),
}
spec = importlib.util.spec_from_file_location(
    "earlier_ground", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
earlier.OUT = OUT
carry, corner, turn, roof = earlier.carry, earlier.corner, earlier.turn, earlier.roof
carry.OUT = OUT


def validate_source():
    pinned, sha = carry.pin_samples(MOVIE, LOCAL / "E162/fceux-phase-001")
    clear, clear_sha = carry.pin_samples(CLEAR, LOCAL / "E162/fceux-drop-001")
    assert (carry.x16(pinned[START]), pinned[START][0xce], pinned[START][0x1d],
            pinned[START][0x57], pinned[START][0x705], pinned[START][0x416]) == (14953, 32, 0, 40, 232, 0)
    assert carry.fm2.read_movie(MOVIE)[3][:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    terrain = roof.terrain(pinned[START])
    for f in range(START+1, 7621):
        turn.check_ground(pinned[f-1], pinned[f])
    for f in range(7621, 7661):
        assert roof.terrain(clear[f]) == terrain
        assert carry.live(clear[f]) and carry.camera(clear[f]) == 770 and clear[f][0x6d6] == 6
        if f <= 7631:
            turn.check_ground(clear[f-1], clear[f])
        else:
            guess = corner.step(corner.pose(clear[f-1]), clear[f][0x6fc] & 3, terrain, 144)
            assert guess == corner.pose(clear[f])
    assert (carry.x16(clear[7659]), clear[7659][0xce], clear[7659][0x1d], clear[7659][0x57]) == (15004, 127, 2, 232)
    assert (carry.x16(clear[7660]), clear[7660][0xce], clear[7660][0x1d], clear[7660][0x57]) == (14980, 128, 0, 232)
    comparable = {}
    for label, (frame, x, speed, movie, folder) in SOURCES.items():
        observed, digest = carry.pin_samples(movie, folder)
        assert (carry.x16(observed[frame])/16, carry.signed(observed[frame][0x57]),
                observed[frame][0xce], observed[frame][0x1d]) == (x, speed, 128, 0)
        comparable[label] = dict(frame=frame, x=x, speed=speed, trace_sha256=digest)
    inputs = {f: raw for f, raw in pinned.items() if START <= f <= 7620}
    inputs.update({f: clear[f] for f in range(7621, END+1)})
    return inputs, terrain, dict(root=carry.pose(START, pinned[START]), root_movie_sha256=carry.digest(MOVIE),
                                 root_trace_sha256=sha, clear_trace_sha256=clear_sha,
                                 original_clear_release=carry.pose(7631, clear[7631]),
                                 original_clear_near_foot=carry.pose(7659, clear[7659]),
                                 original_clear_support=carry.pose(7660, clear[7660]),
                                 matched_clear_updates=40, comparison_supports=comparable)


def compare(release, samples, tiles, wider=None):
    end, ceiling = DATES[release]
    maximum = ceiling if wider is None else wider
    x, motion, state, *vertical, bits = corner.pose(samples[START])
    assert state == 0 and bits == 255
    speed = earlier.speed_grant()
    gates = earlier.reverse_ground(x, release, end, maximum, speed)
    granted = bool((gates[START].get(motion[0], 0) >> x) & 1)
    active = {(x, motion): b""} if granted else {}
    steps, width, cap = 0, {}, None
    for frame in range(START+1, end+1):
        if frame <= release:
            active, checked = earlier.grounded(active, frame, release, gates[frame], samples, speed, vertical)
        else:
            active, checked = earlier.falling(active, frame, end, maximum, samples, tiles)
        width[frame] = len(active)
        steps += checked
        if steps > earlier.MOVE_LIMIT or len(active) > earlier.WIDTH_LIMIT:
            cap = frame
            break
        if not active:
            break
    best = min(active, key=lambda s: (s[0], s[1][1], active[s]), default=None) if cap is None else None
    result = dict(release=release, target_support=end, comparison_max_x=maximum/16, root_passes_grant=granted,
                  checks=steps, widths=width, capped=cap, landing_count=len(active) if cap is None else None,
                  best_x=best[0]/16 if best else None,
                  force_phases=sorted({state[1][1] for state in active}) if cap is None else None)
    return result, (best, active[best]) if best else None


def verify(release, path, samples, tiles, play):
    target, history = path
    end = DATES[release][0]
    pads = tuple(earlier.mask(raw if f <= release else (samples[f][0x6fc] & ~3) | raw)
                 for raw, f in zip(history, range(START+1, end+1), strict=True))
    input_job = carry.job_for(MOVIE, START, END, [(f"release-{release}", pads)], ((START, END),))
    assert len(input_job["trials"]) == 1 and input_job["limits"]["max_emulated_frames"] <= 8000
    observations, receipt = carry.batch("zero", MOVIE, input_job, play)
    control, digest = earlier.original_start(MOVIE, "unchanged", START, END, play)
    assert control == observations["baseline"] and control[START] == samples[START]
    key = f"release-{release}"
    native = observations[key]
    candidate = OUT / "zero" / "candidates" / f"{key}.fm2"
    assert carry.digest(candidate) == receipt["candidates"][candidate.name]
    original, changed = (carry.fm2.read_movie(movie)[3] for movie in (MOVIE, candidate))
    assert original[:START] == changed[:START] and original[end:] == changed[end:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, changed, strict=True))
    assert corner.pose(native[end]) == target
    for f in range(START+1, end+1):
        assert carry.live(native[f]) and native[f][0x6d6] == 6 and carry.camera(native[f]) == 770
        if f <= release:
            turn.check_ground(native[f-1], native[f])
        else:
            guess = corner.step(corner.pose(native[f-1]), native[f][0x6fc] & 3, tiles, 144)
            assert guess == corner.pose(native[f])
    pin, trace = earlier.original_start(candidate, key, START, END, play)
    assert pin == native
    movie = HERE / "candidates" / f"zero-{end}-support.fm2"
    if play and not movie.exists():
        movie.parent.mkdir(exist_ok=True)
        shutil.copyfile(candidate, movie)
    assert carry.digest(movie) == carry.digest(candidate)
    allowance = sum(min(40, 24+2*age) for age in range(1, 7710-end+1))
    return dict(movie=movie.name, movie_sha256=carry.digest(movie), support=carry.pose(end, pin[end]),
                release=carry.pose(release, pin[release]), matched_samples=len(pin),
                trace_sha256=trace, control_trace_sha256=digest, native_trace_sha256=receipt["trace_sha256"],
                native_advances=receipt["advances"], favorable_7710_x=(target[0]-allowance)/16)


def run(play):
    samples, tiles, proof = validate_source()
    moves, leads = {}, {}
    for release in DATES:
        moves[release], winner = compare(release, samples, tiles)
        if winner and (release == 7627 or winner[0][0] < DATES[release][1]):
            leads[release] = winner
    wider = None
    if not leads:
        wider, winner = compare(7630, samples, tiles, 15019)
        if winner:
            leads[7630] = winner
    if leads:
        chosen = min(leads, key=lambda release: leads[release][0][0]+40*(DATES[release][0]-7656))
        actual = verify(chosen, leads[chosen], samples, tiles, play)
    else:
        actual = None
    return dict(controls=proof, comparisons=moves, wider_zero_comparison=wider, pinned=actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
