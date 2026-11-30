#!/usr/bin/env python3
"""Earlier controller preparation for the measured stock 4-2 corner descent."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E534"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
SOURCE = EXP / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
REFERENCE = EXP / "E442-four-two-right-pipe-phase-restart/candidates/early-right-pipe-return.fm2"
E471 = EXP / "E471-four-two-conditional-world-eight-return"
RETURN = E471 / "candidates/earlier-supported-return.fm2"
START = 7617
CONTROL_END = 7658
COHORTS = {7629: (7657, 15105, 15048), 7630: (7658, 15061, 15008)}
MOVE_LIMIT, WIDTH_LIMIT = 8_000_000, 220_000

spec = importlib.util.spec_from_file_location(
    "earlier_turn_control", EXP / "E475-four-two-e278-corner-carry/corner_carry.py"
)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
carry, corner, roof, turn = prior.carry, prior.corner, prior.roof, prior.turn
EDGE, WALL, MOVIE = prior.EDGE, prior.WALL, prior.MOVIE
spec = importlib.util.spec_from_file_location("right_pipe_return", E471 / "return_path.py")
return_path = importlib.util.module_from_spec(spec)
spec.loader.exec_module(return_path)
stairs = return_path.stairs


def mask(pad):
    return "".join(letter if pad & 1 << bit else "." for bit, letter in enumerate("RLDUTSBA"))


def original_start(movie, label, first, last, play):
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-{label}-{platform}"
        if not folder.exists() and play:
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(first), "--end", str(last)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").is_file():
            return carry.pin_samples(movie, folder)
    raise RuntimeError(f"No complete replay for {movie.name}")


def check_controls(play):
    archive, tiles, proof = prior.sources()
    observed, digest = original_start(MOVIE, "control", START, CONTROL_END, play)
    assert observed == {f: archive[f] for f in range(START, CONTROL_END+1)}
    assert carry.fm2.read_movie(MOVIE)[3][:7161] == carry.fm2.read_movie(SOURCE)[3][:7161]
    body = archive[START]
    assert body[0x750:0x752] == bytes((47, 0)) and body[0x1d] == 0 and body[0x57] == 40
    assert all(carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
               and ram[0x70a] == 144 and ram[0x416] == body[0x416] for f, ram in observed.items()
               if f <= 7630)
    for frame in range(START+1, 7621):
        turn.check_ground(observed[frame-1], observed[frame])
    assert roof.terrain(body) == tiles
    other, other_digest = carry.pin_samples(
        REFERENCE, ROOT / "local/experiments/E442/fceux-early-carry-001")
    assert (carry.x16(other[7657]), other[7657][0xce], other[7657][0x57]) == (15105, 128, 232)
    return observed, tiles, proof | dict(fceux_control_trace=digest, pinned_samples=len(observed),
               earliest_control=carry.pose(START, body), earlier_reference_trace=other_digest)


def speed_grant():
    allowed = {}
    for raw in range(-40, 41):
        options = set(range(max(raw-2, -40), min(raw+2, 40)+1))
        if abs(raw) > 24:
            options.add(24 if raw > 0 else -24)
        if abs(raw) < 11:
            options.update(range(-2, 3))
        allowed[raw] = tuple(sorted(options))
    return allowed


def reverse_ground(start_x, release, support, maximum, speeds):
    seeds = {}
    for raw in range(1, 41):
        x_values = range(EDGE, EDGE+raw)
        seeds[raw] = sum(1 << x for x in x_values
                         if x + prior.favorable(raw, support-release, True) <= maximum)
    layers = {release: seeds}
    for f in range(release-1, START-1, -1):
        next_layer = layers[f+1]
        allowed = (1 << min(EDGE, start_x+40*(f-START)+1))-1
        preceding = {}
        for raw, new_speeds in speeds.items():
            group = 0
            for moved in new_speeds:
                following = next_layer.get(moved, 0)
                group |= following >> moved if moved >= 0 else following << -moved
            if group & allowed:
                preceding[raw] = group & allowed
        layers[f] = preceding
    return layers


def grounded(active, frame, stop, backwards, controls, speed_envelope, vertical):
    classes = turn.GROUND.copy()
    inherited = controls[frame][0x6fc]
    classes[roof.input_class(inherited, True, True)] = inherited
    following, attempted = {}, 0
    for (x, motion), history in active.items():
        # A given X/motion pair reached after changing the early prefix
        # is equivalent to the same pair reached by the inherited input.
        for args, pad in classes.items():
            candidate = roof.advance(motion, args)
            new_raw = candidate[0]
            assert new_raw in speed_envelope[motion[0]]
            new_x = x+new_raw
            attempted += 1
            if not (backwards.get(new_raw, 0) >> new_x) & 1:
                continue
            key = (new_x, candidate, 2, *vertical, 255) if frame == stop else (new_x, candidate)
            following.setdefault(key, history+bytes((pad,)))
    return following, attempted


def falling(active, frame, height, maximum, controls, tiles):
    inherited = controls[frame][0x6fc] & 3
    choices = (inherited, *(pad for pad in range(4) if pad != inherited))
    following, attempted = {}, 0
    for before, history in active.items():
        for pad in choices:
            attempted += 1
            x, motion = before[:2]
            provisional_x = x + corner.lateral(motion, pad, before[-1])[0]
            if provisional_x >= WALL:
                continue
            outcome = corner.step(before, pad, tiles, 144)
            if outcome is None:
                continue
            x, after, state, y, *_ = outcome
            if frame == height:
                if state or y != 128 or after[0] != -24 or x > maximum:
                    continue
            elif not state or x + prior.favorable(after[0], height-frame, x >= EDGE) > maximum:
                continue
            following.setdefault(outcome, history+bytes((pad,)))
    return following, attempted


def compare(release, controls, tiles):
    support, incumbent, required = COHORTS[release]
    x, motion, state, *vertical, bits = corner.pose(controls[START])
    assert state == 0 and bits == 255
    speeds = speed_grant()
    reverse = reverse_ground(x, release, support, incumbent, speeds)
    initial_ok = bool((reverse[START].get(motion[0], 0) >> x) & 1)
    active = {(x, motion): b""} if initial_ok else {}
    moves, widths, cap = 0, {}, None
    for f in range(START+1, support+1):
        if f <= release:
            active, count = grounded(active, f, release, reverse[f], controls, speeds, vertical)
        else:
            active, count = falling(active, f, support, incumbent, controls, tiles)
        moves += count
        widths[f] = len(active)
        if moves > MOVE_LIMIT or len(active) > WIDTH_LIMIT:
            cap = f
            break
        if release == 7630:
            observed = corner.pose(controls[f])
            assert (observed[:2] if f < release else observed) in active, f
        elif not active:
            break
    report = dict(release=release, support=support, prior_x=incumbent/16, needed_x=required/16,
                  start_passes_relaxation=initial_ok, peak=max(widths.values()), states=widths,
                  advances=moves, truncated=cap, terminal=0, best=None)
    if cap is not None or not active:
        return report, {}
    best = min(active, key=lambda state: (state[0], state[1][1], active[state]))
    report.update(terminal=len(active), landing_positions=sorted({s[0]/16 for s in active}),
                  landing_forces=sorted({s[1][1] for s in active}), best=dict(
                      x=best[0]/16, motion=best[1], vertical=best[2:-1], bits=best[-1]))
    phases = {}
    for state in sorted(active, key=lambda state: (state[0], active[state])):
        phases.setdefault(state[1][1], (state, active[state]))
    return report, phases


def replay(release, report, phases, controls, tiles, play):
    if not phases or report["best"]["x"] >= report["prior_x"]:
        return None
    _, pads = phases[report["best"]["motion"][1]]
    support = report["support"]
    _, lines, indices, original = carry.fm2.read_movie(MOVIE)
    buttons = {f: (pad if f <= release else (controls[f][0x6fc] & ~3) | pad)
               for f, pad in enumerate(pads, START+1)}
    edits = [dict(frame=f, length=1, buttons=mask(pad)) for f, pad in buttons.items()]
    movie = OUT / f"brake-{release}.fm2"
    materialized = carry.fm2.edited_movie(lines, indices, dict(edits=edits))
    if not movie.is_file() and play:
        movie.write_bytes(materialized)
    assert movie.read_bytes() == materialized
    changed = carry.fm2.read_movie(movie)[3]
    assert changed[:START] == original[:START] and changed[support:] == original[support:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(changed, original, strict=True))
    pinned, sha = original_start(movie, f"brake-{release}", START, support, play)
    assert pinned[START] == controls[START]
    for frame in range(START+1, support+1):
        current, previous = pinned[frame], pinned[frame-1]
        assert carry.live(current) and carry.camera(current) == 770 and current[0x6d6] == 6
        if frame <= release:
            turn.check_ground(previous, current)
        else:
            assert corner.step(corner.pose(previous), current[0x6fc] & 3, tiles, 144) == corner.pose(current)
    assert (carry.x16(pinned[support])/16, roof.ram_state(pinned[support])) == (
        report["best"]["x"], report["best"]["motion"])
    retained = HERE / "candidates" / f"earlier-brake-{release}.fm2"
    if play and not retained.exists():
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retained)
    assert carry.digest(retained) == carry.digest(movie)
    return dict(movie=retained.name, movie_sha256=carry.digest(movie), trace_sha256=sha,
                release=carry.pose(release, pinned[release]), landing=carry.pose(support, pinned[support]),
                matched_updates=support-START,
                changed_ground_rows={f: mask(buttons[f]) for f in range(START+1, release+1)
                                     if buttons[f] != controls[f][0x6fc]})


def fixed_suffix(phases, controls, terrain, play):
    stand = 7658
    base, base_trace = carry.pin_samples(RETURN, ROOT / "local/experiments/E471/pin-e278-coast-2")
    tile, _ = return_path.terrain()
    prior_forces = set(carry.load(prior.HERE / "evidence.json")["model"]["landing_forces"])
    outcomes, winners = {}, []
    reference = stairs.pose(base[stand])
    assert reference.motion[1] == 28
    for force, (state, _) in sorted(phases.items()):
        if force in prior_forces:
            continue
        assert (state[0], *state[1][:1], *state[1][2:]) == (
            reference.x, *reference.motion[:1], *reference.motion[2:])
        assert state[2:7] == (reference.state, reference.y, reference.vy, reference.force, reference.fraction)
        current = reference._replace(motion=state[1])
        for f in range(stand+1, 7713):
            current = stairs.wall.step(current, base[f][0x6fc])
            if f == 7710:
                at_gate = current.x/16
        actual_mouth = return_path.mouth(current, tile)
        outcomes[force] = dict(x_on_7710=at_gate, x_on_inherited_down=current.x/16,
                               y_on_inherited_down=current.y, accepts_7712=actual_mouth)
        if actual_mouth:
            winners.append((at_gate, force))
    assert 54*len(outcomes) <= 350
    if not winners:
        return dict(ref_trace_sha256=base_trace, outcomes=outcomes, pinned=None)

    at_gate, force = min(winners)
    landing, pads = phases[force]
    expected = outcomes[force]
    _, lines, indices, original = carry.fm2.read_movie(MOVIE)
    successor = carry.fm2.read_movie(RETURN)[3]
    assert len(original) == len(successor)
    assert all(row[0] == successor[i][0] and row[2] == successor[i][2] for i, row in enumerate(original))
    changed = {f: (pad if f <= 7630 else (controls[f][0x6fc] & ~3) | pad)
               for f, pad in enumerate(pads, START+1)}
    assert set(changed) == set(range(START+1, stand+1))
    edits = [dict(frame=f, length=1, buttons=mask(pad)) for f, pad in changed.items()]
    inherited_pads = stairs.movie_pads(RETURN)
    edits.extend(dict(frame=f, length=1, buttons=inherited_pads[f-1])
                 for f, row in enumerate(successor, 1) if f > stand and row[1] != original[f-1][1])
    movie = OUT / f"fixed-controller-suffix-force-{force}.fm2"
    generated = carry.fm2.edited_movie(lines, indices, dict(edits=edits))
    if play and not movie.exists():
        movie.write_bytes(generated)
    assert movie.read_bytes() == generated
    inputs = carry.fm2.read_movie(movie)[3]
    assert inputs[:START] == original[:START] and inputs[stand:] == successor[stand:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, inputs, strict=True))
    actual, digest = original_start(movie, f"return-force-{force}", START, 7940, play)
    assert actual[START] == controls[START]
    for f in range(START+1, stand+1):
        before, after = actual[f-1], actual[f]
        if f <= 7630:
            turn.check_ground(before, after)
        else:
            assert corner.step(corner.pose(before), after[0x6fc] & 3, terrain, 144) == corner.pose(after)
    assert corner.pose(actual[stand]) == landing
    for f in range(stand+1, 7713):
        after = actual[f]
        assert stairs.wall.step(stairs.pose(actual[f-1]), after[0x6fc]) == stairs.pose(after)
    assert (carry.x16(actual[7710])/16, carry.x16(actual[7712])/16) == (at_gate, expected["x_on_inherited_down"])
    assert (actual[7711][0x0e], actual[7712][0x0e]) == (8, 3)
    assert return_path.trim.world_eight(actual[7712])
    playable = next(f for f in range(7713, 7941) if
                    actual[f][0x0e] == 8 and return_path.trim.world_eight(actual[f]))
    baseline = carry.x16(base[7710])/16
    saved = HERE / "candidates" / f"new-right-pipe-force-{force}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    return dict(ref_trace_sha256=base_trace, ref_x_on_7710=baseline, outcomes=outcomes,
                pinned=dict(force=force, movie_sha256=carry.digest(movie), trace_sha256=digest,
                            release=carry.pose(7630, actual[7630]), landing=carry.pose(stand, actual[stand]),
                            preparation_rows={f: mask(changed[f]) for f in range(START+1, 7621)
                                              if changed[f] != controls[f][0x6fc]},
                            latch=7712, playable=playable,
                            x_on_7710=at_gate, west_gain_16=round(16*(baseline-at_gate)),
                            verified_movement_updates=7712-START, retained=saved.name))


def run(play):
    controls, tiles, proof = check_controls(play)
    result = {}
    for release in COHORTS:
        report, phases = compare(release, controls, tiles)
        pin = replay(release, report, phases, controls, tiles, play)
        result[release] = dict(model=report, pinned=pin)
    suffix = fixed_suffix(phases, controls, tiles, play)
    return dict(control=proof, releases=result, fixed_suffix=suffix)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
